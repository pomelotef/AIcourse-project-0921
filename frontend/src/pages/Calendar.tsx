import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { Card, Empty, ErrorBox, Loading } from '../components/ui'
import { CATEGORY, PRIORITY } from '../labels'
import type { CalendarAction, CalendarData, CalendarMeeting } from '../types'
import { useAsync } from '../util'

const WEEKDAYS = ['日', '一', '二', '三', '四', '五', '六']
const PRIORITY_RANK = { high: 0, medium: 1, low: 2 } as const
const STATE_RANK = { in_progress: 0, open: 1, done: 2, canceled: 3 } as const

type Item = { kind: 'action'; a: CalendarAction } | { kind: 'meeting'; m: CalendarMeeting }

/** Local calendar date as YYYY-MM-DD (used only for grid cells and the request range). */
function ymd(d: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

/** Meetings are shown in Taipei time, the same zone the server buckets days in. */
function taipeiTime(iso: string): string {
  return new Date(iso).toLocaleTimeString('zh-TW', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Taipei' })
}

export default function Calendar() {
  const today = new Date()
  const todayKey = ymd(today)
  const [cursor, setCursor] = useState({ y: today.getFullYear(), m: today.getMonth() })
  const [view, setView] = useState<'project' | 'member'>('project')
  const [projectId, setProjectId] = useState<number | ''>('')
  const [memberId, setMemberId] = useState<number | ''>('')
  const [showDone, setShowDone] = useState(true)
  const [showCanceled, setShowCanceled] = useState(false)

  // Six full weeks starting on the Sunday on or before the 1st, so every cell has a date.
  const days = useMemo(() => {
    const first = new Date(cursor.y, cursor.m, 1)
    return Array.from({ length: 42 }, (_, i) => new Date(cursor.y, cursor.m, 1 - first.getDay() + i))
  }, [cursor])
  const startKey = ymd(days[0])
  const endKey = ymd(days[41])
  const { data, error, loading, reload } = useAsync(
    () => api.get<CalendarData>(`/api/me/calendar?start=${startKey}&end=${endKey}`), [startKey, endKey])

  const byDay = useMemo(() => {
    const map = new Map<string, Item[]>()
    if (!data) return map
    const push = (key: string, item: Item) => {
      const list = map.get(key) ?? []
      list.push(item)
      map.set(key, list)
    }
    for (const a of data.actions) {
      if (view === 'project' && projectId !== '' && a.project_id !== projectId) continue
      if (view === 'member' && memberId !== '' && a.assignee.id !== memberId) continue
      if (a.state === 'done' && !showDone) continue
      if (a.state === 'canceled' && !showCanceled) continue
      if (a.due_date) push(a.due_date, { kind: 'action', a })
    }
    for (const m of data.meetings) {
      if (view === 'project' && projectId !== '' && m.project_id !== projectId) continue
      if (view === 'member' && memberId !== '' && !m.participants.some((p) => p.id === memberId)) continue
      push(m.day, { kind: 'meeting', m })
    }
    for (const list of map.values()) {
      list.sort((x, y) => {
        if (x.kind !== y.kind) return x.kind === 'meeting' ? -1 : 1
        if (x.kind === 'meeting' && y.kind === 'meeting') return x.m.occurred_at.localeCompare(y.m.occurred_at)
        if (x.kind === 'action' && y.kind === 'action') {
          return STATE_RANK[x.a.state] - STATE_RANK[y.a.state]
            || PRIORITY_RANK[x.a.priority] - PRIORITY_RANK[y.a.priority]
            || x.a.id - y.a.id
        }
        return 0
      })
    }
    return map
  }, [data, view, projectId, memberId, showDone, showCanceled])

  const shift = (delta: number) => setCursor((c) => {
    const d = new Date(c.y, c.m + delta, 1)
    return { y: d.getFullYear(), m: d.getMonth() }
  })

  if (loading && !data) return <Loading />
  if (!data) return <ErrorBox error={error} onRetry={reload} />
  if (data.projects.length === 0) {
    return (
      <div className="stack">
        <h1>行事曆</h1>
        <Card><Empty>你還沒有加入任何專案。加入專案後，待辦期限與 meeting 會顯示在這裡。</Empty></Card>
      </div>
    )
  }

  return (
    <div className="stack">
      <div className="page-head">
        <h1>行事曆</h1>
        <div className="segmented" role="tablist">
          <button role="tab" aria-selected={view === 'project'} className={view === 'project' ? 'active' : ''} onClick={() => setView('project')}>依專案</button>
          <button role="tab" aria-selected={view === 'member'} className={view === 'member' ? 'active' : ''} onClick={() => setView('member')}>依成員</button>
        </div>
      </div>
      <ErrorBox error={error} onRetry={reload} />

      <Card>
        <div className="cal-toolbar">
          <div className="cal-nav">
            <button className="ghost small" onClick={() => shift(-1)} aria-label="上個月">‹</button>
            <strong className="cal-month">{cursor.y} 年 {cursor.m + 1} 月</strong>
            <button className="ghost small" onClick={() => shift(1)} aria-label="下個月">›</button>
            <button className="ghost small" onClick={() => setCursor({ y: today.getFullYear(), m: today.getMonth() })}>今天</button>
          </div>
          <div className="filters">
            {view === 'project' ? (
              <select value={projectId} onChange={(e) => setProjectId(e.target.value ? Number(e.target.value) : '')} aria-label="專案">
                <option value="">全部專案</option>
                {data.projects.map((p) => <option key={p.id} value={p.id}>{p.title}</option>)}
              </select>
            ) : (
              <select value={memberId} onChange={(e) => setMemberId(e.target.value ? Number(e.target.value) : '')} aria-label="成員">
                <option value="">全部成員</option>
                {data.members.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
              </select>
            )}
            <label className="check-label"><input type="checkbox" checked={showDone} onChange={(e) => setShowDone(e.target.checked)} />顯示已完成</label>
            <label className="check-label"><input type="checkbox" checked={showCanceled} onChange={(e) => setShowCanceled(e.target.checked)} />顯示已取消</label>
          </div>
        </div>

        <div className="cal-legend small muted" aria-label="圖例">
          <span className="cal-chip cal-prio-high">高</span>
          <span className="cal-chip cal-prio-medium">中</span>
          <span className="cal-chip cal-prio-low">低</span>
          <span className="cal-chip cal-meeting">會議</span>
          <span>待辦期限（顏色為優先度）· 逾期以紅色粗體標示</span>
        </div>

        <div className="cal-grid" role="grid" aria-label={`${cursor.y} 年 ${cursor.m + 1} 月行事曆`}>
          {WEEKDAYS.map((w) => <div key={w} className="cal-weekday" role="columnheader">{w}</div>)}
          {days.map((d) => {
            const key = ymd(d)
            const items = byDay.get(key) ?? []
            const inMonth = d.getMonth() === cursor.m
            return (
              <div key={key} role="gridcell" className={`cal-day${inMonth ? '' : ' out'}${key === todayKey ? ' today' : ''}`}>
                <div className="cal-date">{d.getDate()}</div>
                {items.map((item) => item.kind === 'meeting' ? (
                  <Link key={`m${item.m.id}`} to={`/meetings/${item.m.id}`}
                    className="cal-chip cal-meeting" title={`${item.m.project_title}｜${CATEGORY[item.m.category]}｜${item.m.title}`}>
                    <span className="cal-chip-text">{taipeiTime(item.m.occurred_at)} {item.m.title}</span>
                  </Link>
                ) : (
                  <Link key={`a${item.a.id}`} to={`/projects/${item.a.project_id}?tab=actions`}
                    className={`cal-chip cal-prio-${item.a.priority}${item.a.state === 'done' ? ' is-done' : ''}${item.a.state === 'canceled' ? ' is-canceled' : ''}${item.a.overdue ? ' overdue' : ''}`}
                    title={`${item.a.project_title}｜${item.a.assignee.name}｜優先度${PRIORITY[item.a.priority]}｜${item.a.title}`}>
                    <span className="cal-chip-text">{item.a.title}</span>
                    <span className="cal-chip-sub">{view === 'project' ? item.a.assignee.name : item.a.project_title}</span>
                  </Link>
                ))}
              </div>
            )
          })}
        </div>
        {data.actions.length === 0 && data.meetings.length === 0 && (
          <p className="muted small">這個月份還沒有待辦期限或 meeting。</p>
        )}
      </Card>
    </div>
  )
}
