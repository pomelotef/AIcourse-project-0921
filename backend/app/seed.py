"""Demo data (robust draft). EVERYTHING HERE IS FICTIONAL - it is not interview evidence or real research.

Same four accounts as seed.py (password for all: demo1234):
  advisor@demo.labpulse   王老師（示範）  advisor of every project
  alice@demo.labpulse     Alice（示範）   student: P1 and P3
  bob@demo.labpulse       Bob（示範）     student: P1 and P4 (archived)
  carol@demo.labpulse     Carol（示範）   student: P2 and P3

Projects:
  P1 On-device LLM Memory        advisor, Alice, Bob  - the full feature set: nested goals in every state,
                                                        meetings of every category, pending and confirmed
                                                        outcomes, open and resolved blockers, a draft update,
                                                        a private goal, overdue and canceled actions.
  P2 RAG Optimization            advisor, Carol       - smaller; one answered goal and one blocker.
  P3 Edge Deployment Benchmarks  advisor, Alice, Carol - cross-project membership (tests permissions).
  P4 課程專案範本（已封存）       advisor, Bob         - archived project (tests the archive filter).

Dates are relative to "now" so that the meeting brief always shows a meaningful window.
"""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from . import events
from .db import Base, SessionLocal, engine
from .models import (
    ActionItem,
    Blocker,
    ExternalLink,
    Goal,
    Meeting,
    MeetingOutcome,
    MeetingParticipant,
    OutcomeComment,
    PrivateNote,
    ProgressUpdate,
    Project,
    ProjectMember,
    UpdateBlocker,
    User,
    utcnow,
)
from .security import hash_password

DEMO_PASSWORD = "demo1234"
DEMO_TAG = "【示範資料】"

MEETING_LABEL = {"lab": "Lab Meeting", "industry": "產學 Meeting", "one_on_one": "個別 Meeting", "other": "其他 Meeting"}
ACTION_LABEL = {"open": "待處理", "in_progress": "進行中", "done": "已完成", "canceled": "已取消"}


def _ago(days: float, hours: float = 0):
    """Timestamp `days` before now. A negative value is in the future."""
    return utcnow() - timedelta(days=days, hours=hours)


def seed(db: Session) -> None:
    if db.query(User).filter(User.email == "advisor@demo.labpulse").first():
        print("Demo data already present; use --reset to rebuild.")
        return

    pw = hash_password(DEMO_PASSWORD)
    prof = User(email="advisor@demo.labpulse", name="王老師（示範）", password_hash=pw)
    alice = User(email="alice@demo.labpulse", name="Alice（示範）", password_hash=pw)
    bob = User(email="bob@demo.labpulse", name="Bob（示範）", password_hash=pw)
    carol = User(email="carol@demo.labpulse", name="Carol（示範）", password_hash=pw)
    db.add_all([prof, alice, bob, carol])
    db.flush()
    today = date.today()

    # ---------- helpers (all writes go through events.record, as in the app) ----------

    def event(p, actor, event_type, entity_type, entity_id, summary, at, goal=None, cat=None, subject=None):
        return events.record(db, project_id=p.id, actor_id=actor.id, event_type=event_type,
                             entity_type=entity_type, entity_id=entity_id, summary=summary, goal=goal,
                             meeting_category=cat, subject_user_id=subject, at=at)

    def project(title, desc, days, members, state="active"):
        p = Project(title=title, description=f"{DEMO_TAG}{desc}", created_by=prof.id,
                    created_at=_ago(days), state=state)
        db.add(p)
        db.flush()
        for user, role in members:
            db.add(ProjectMember(project_id=p.id, user_id=user.id, role=role, created_at=_ago(days)))
        db.flush()
        event(p, prof, "project_created", "project", p.id, f"建立專案「{p.title}」", at=_ago(days))
        return p

    def goal(p, title, question, assignee, state, parent=None, by=prof, visibility="shared", days=28):
        g = Goal(project_id=p.id, parent_id=parent.id if parent else None, title=title,
                 research_question=question, assignee_id=assignee.id if assignee else None,
                 research_state=state, visibility=visibility, created_by=by.id,
                 created_at=_ago(days), updated_at=_ago(days))
        db.add(g)
        db.flush()
        who = f"，負責人：{assignee.name}" if assignee else ""
        event(p, by, "goal_created", "goal", g.id, f"新增研究目標「{g.title}」{who}", at=_ago(days), goal=g)
        return g

    def meeting(p, title, category, occurred_days, agenda, creator, people, created_days):
        m = Meeting(project_id=p.id, title=title, category=category, occurred_at=_ago(occurred_days),
                    agenda=agenda, created_by=creator.id, created_at=_ago(created_days))
        db.add(m)
        db.flush()
        for u in people:
            db.add(MeetingParticipant(meeting_id=m.id, user_id=u.id))
        event(p, creator, "meeting_created", "meeting", m.id,
              f"建立 {MEETING_LABEL[category]}「{title}」", at=_ago(created_days), cat=category)
        return m

    def outcome(p, m, g, decision, rationale, feedback, author, at, state="pending", confirmer=None):
        o = MeetingOutcome(meeting_id=m.id, goal_id=g.id if g else None, decision=decision,
                           rationale=rationale, feedback=feedback, author_id=author.id,
                           confirmation_state=state, confirmed_by=confirmer.id if confirmer else None,
                           confirmed_at=at if confirmer else None, created_at=at, updated_at=at)
        db.add(o)
        db.flush()
        suffix = "" if state == "confirmed" else "（待指導者確認）"
        event(p, author, "outcome_recorded", "outcome", o.id,
              f"【{m.title}】決策：{decision}{suffix}", at=at, goal=g, cat=m.category)
        return o

    def comment(p, o, author, body, at, g=None, cat=None):
        c = OutcomeComment(outcome_id=o.id, author_id=author.id, body=body, created_at=at)
        db.add(c)
        db.flush()
        event(p, author, "outcome_commented", "outcome", o.id, f"留言：{body}", at=at, goal=g, cat=cat)
        return c

    def action(p, title, assignee, g, m, priority, due, state="open", days=14, note="", update=None):
        closed = state in ("done", "canceled")
        a = ActionItem(project_id=p.id, goal_id=g.id if g else None, source_meeting_id=m.id if m else None,
                       source_update_id=update.id if update else None, title=title,
                       assignee_id=assignee.id, priority=priority, due_date=due, state=state, note=note,
                       created_by=prof.id, created_at=_ago(days), updated_at=_ago(2) if state != "open" else _ago(days),
                       closed_at=_ago(2) if closed else None)
        db.add(a)
        db.flush()
        event(p, prof, "action_created", "action", a.id, f"新增待辦「{title}」→ {assignee.name}",
              at=_ago(days), goal=g, cat=m.category if m else None)
        if state != "open":
            event(p, assignee, "action_updated", "action", a.id,
                  f"待辦「{title}」狀態：待處理 → {ACTION_LABEL[state]}", at=_ago(2), goal=g,
                  cat=m.category if m else None)
        return a

    def progress(p, g, author, completed, findings, next_steps, days, no_blocker=False, state="published",
                 cites=(), link=None):
        u = ProgressUpdate(project_id=p.id, goal_id=g.id, author_id=author.id, completed=completed,
                           findings=findings, next_steps=next_steps, no_blocker=no_blocker,
                           publication_state=state, created_at=_ago(days), updated_at=_ago(days),
                           published_at=_ago(days) if state == "published" else None)
        db.add(u)
        db.flush()
        for b in cites:
            db.add(UpdateBlocker(update_id=u.id, blocker_id=b.id))
        if link:
            url, label, link_type = link
            db.add(ExternalLink(project_id=p.id, target_type="update", target_id=u.id, url=url,
                                label=label, link_type=link_type, created_by=author.id))
        # Drafts are visible only to their author and do not appear on the timeline.
        if state == "published":
            event(p, author, "update_published", "update", u.id, "進度更新：" + completed, at=_ago(days), goal=g)
        return u

    def blocker(p, g, reporter, title, desc, days, resolved=None):
        b = Blocker(project_id=p.id, goal_id=g.id, reported_by=reporter.id, title=title,
                    description=desc, state="open", opened_at=_ago(days))
        db.add(b)
        db.flush()
        event(p, reporter, "blocker_opened", "blocker", b.id, f"提出 blocker：{title}", at=_ago(days), goal=g)
        if resolved:
            resolver, resolved_days, resolution = resolved
            b.state = "resolved"
            b.resolved_at = _ago(resolved_days)
            b.resolved_by = resolver.id
            b.resolution = resolution
            event(p, resolver, "blocker_resolved", "blocker", b.id, f"blocker 已解決：{title}",
                  at=_ago(resolved_days), goal=g)
        return b

    # ==================== P1: On-device LLM Memory (advisor, Alice, Bob) ====================
    p1 = project("On-device LLM Memory", "研究地端 LLM 推論時的記憶體行為與加速器影響。", 45,
                 [(prof, "advisor"), (alice, "student"), (bob, "student")])

    g_mem = goal(p1, "Memory Characterization", "不同模型在地端推論時的記憶體使用特徵為何？",
                 None, "investigating", days=45)
    g_gemma = goal(p1, "Gemma / Llama 記憶體比較", "Gemma 與 Llama 在相同量化設定下的峰值記憶體差異？",
                   alice, "partially_answered", parent=g_mem, days=30)
    g_llama = goal(p1, "Llama KV cache 行為", "KV cache 大小隨 context length 的成長是否線性？",
                   bob, "investigating", parent=g_mem, days=28)
    g_kvq = goal(p1, "KV cache 量化對峰值記憶體的影響", "8-bit KV cache 能省下多少峰值記憶體？",
                 bob, "planned", parent=g_llama, days=12)
    g_prompt = goal(p1, "Prompt-length sweep（舊版）", "不同 prompt 長度下的峰值記憶體？",
                    bob, "needs_revisit", parent=g_mem, days=35)
    g_acc = goal(p1, "Accelerator Analysis", "加速器如何影響地端 LLM 推論的記憶體行為？",
                 None, "investigating", days=40)
    g_cpu = goal(p1, "CPU baseline 可重現性", "同一組設定在兩台機器上的 CPU baseline 是否一致？",
                 alice, "answered", parent=g_acc, days=38)
    g_vulkan = goal(p1, "Vulkan backend profiling", "使用 Vulkan backend 時記憶體配置與 CPU backend 有何不同？",
                    alice, "investigating", parent=g_acc, days=24)
    goal(p1, "Memory Optimization", "有哪些可行的記憶體最佳化策略？", None, "planned", days=20)
    goal(p1, "早期 tokenizer 比較（已封存）", "不同 tokenizer 對 prompt 長度的影響。",
         None, "archived", days=50)
    g_private = goal(p1, "下學期計畫申請方向（私人）", "只有老師自己看得到的長期規劃。", prof, "planned",
                     visibility="private", days=10)
    db.add(PrivateNote(project_id=p1.id, goal_id=g_private.id, author_id=prof.id,
                       body=f"{DEMO_TAG}考慮把 Vulkan 結果整理成計畫書的初步成果。（私人筆記）"))

    # Meetings and outcomes
    m1 = meeting(p1, "Lab Meeting #1", "lab", 14, "確認研究問題與分工", prof, [prof, alice, bob], 14)
    o1 = outcome(p1, m1, g_acc, "先比較 Gemma / Llama，再做 Vulkan profiling",
                 "需要先有 CPU baseline 才能解讀加速器結果", "記得固定量化設定", prof, _ago(14),
                 state="confirmed", confirmer=prof)

    m_1on1 = meeting(p1, "Alice 個別會議（示範）", "one_on_one", 6, "CPU baseline 結果與 Vulkan 時程",
                     prof, [prof, alice], 6)
    o_1on1 = outcome(p1, m_1on1, g_cpu, "CPU baseline 通過後再進入 Vulkan profiling",
                     "兩台機器差異 < 2%，可以當作比較基準", "下次帶上 perf 記錄", prof, _ago(6),
                     state="confirmed", confirmer=prof)

    m3 = meeting(p1, "產學 Meeting：合作廠商進度同步", "industry", 7, "廠商希望看到記憶體比較初步結果",
                 alice, [prof, alice], 7)
    o3 = outcome(p1, m3, g_gemma, "下次產學會議提供 Gemma / Llama 比較表", "廠商只需要量化後的數據", "",
                 alice, _ago(7))
    comment(p1, o3, alice, "比較表草稿已放在實驗紀錄（示範）", _ago(5), g=g_gemma, cat="industry")
    comment(p1, o3, prof, "請加上 context 長度 2k / 8k 的欄位", _ago(4), g=g_gemma, cat="industry")

    meeting(p1, "論文讀書會（示範）", "other", 21, "Memory offloading 相關論文", prof, [prof, bob], 21)

    m2 = meeting(p1, "Lab Meeting #2", "lab", -1, "是否延續 Vulkan 路線？", prof, [prof, alice, bob], 1)

    # Actions (covering every state, overdue and no-due-date cases)
    action(p1, "比較 Gemma / Llama 峰值記憶體", alice, g_gemma, m1, "high", today - timedelta(days=5),
           state="done", days=14, note="結果已整理在實驗紀錄")
    action(p1, "執行 Vulkan profiling", alice, g_vulkan, m1, "high", today + timedelta(days=2),
           state="in_progress", days=14)
    action(p1, "量測 KV cache 隨 context 成長", bob, g_llama, m1, "medium", today - timedelta(days=1),
           days=14)
    action(p1, "改用 8-bit KV cache 重跑量測", bob, g_kvq, m_1on1, "low", None, days=5)
    action(p1, "整理 perf 記錄並附上機器規格", alice, g_cpu, m_1on1, "medium", today + timedelta(days=5),
           days=6)
    action(p1, "補上產學會議要求的 2k / 8k 欄位", alice, g_gemma, m3, "medium", today - timedelta(days=2),
           state="done", days=7)
    action(p1, "測試舊版 prompt sweep 腳本", bob, g_prompt, None, "low", None, state="canceled", days=30)
    action(p1, "整理相關論文列表", bob, None, None, "low", None, days=20)

    # Blockers
    b_driver = blocker(p1, g_vulkan, alice, "Vulkan backend 編譯失敗",
                       "shader 編譯階段出錯，疑似驅動版本不相容（示範）", 9,
                       resolved=(prof, 2, "升級驅動版本後編譯通過（示範）"))
    b_counter = blocker(p1, g_vulkan, alice, "無法取得 GPU 計數器",
                        "目前驅動未開放 performance counter，profiling 只能看到時間（示範）", 1)
    b_license = blocker(p1, g_llama, bob, "資料集授權未確認", "尚未確認 benchmark 資料集可否在論文中使用（示範）", 5)

    # Progress updates
    u1 = progress(p1, g_gemma, alice,
                  "完成 Gemma 2B 與 Llama 3 8B 在 4-bit 量化下的峰值記憶體量測",
                  "Gemma 峰值記憶體約低 18%，但 context 拉長後差距縮小（示範數據）",
                  "把量測腳本參數化，準備 Vulkan 比較", 6, no_blocker=True,
                  link=("https://example.com/demo-experiment-log", "實驗紀錄（示範連結）", "experiment"))
    progress(p1, g_cpu, alice, "在兩台機器上重跑 CPU baseline", "差異 < 2%（示範數據）",
             "整理成 baseline 表格", 9, no_blocker=True)
    progress(p1, g_vulkan, alice, "嘗試建置 llama.cpp Vulkan backend",
             "CPU backend 正常，Vulkan backend 在目前驅動版本下編譯失敗",
             "修正 Vulkan build；必要時換驅動版本後重新 profiling", 4, cites=[b_driver])
    progress(p1, g_vulkan, alice, "Vulkan build 通過，開始 profiling",
             "時間可量測，但 GPU 計數器取不到（示範）", "向廠商詢問驅動支援", 1, cites=[b_counter])
    progress(p1, g_llama, bob, "完成 Llama KV cache 成長量測（1k–16k context）",
             "context > 4k 後接近線性（示範數據）", "等資料集授權確認後再發布結果", 3, cites=[b_license])
    progress(p1, g_kvq, bob, "初步想法：8-bit KV cache 的可能收益", "（尚未量測）", "", 0, state="draft")

    # ==================== P2: RAG Optimization (advisor, Carol) ====================
    p2 = project("RAG Optimization", "檢索增強生成的檢索品質與延遲取捨。", 25,
                 [(prof, "advisor"), (carol, "student")])
    g_rag = goal(p2, "Reranker 對延遲的影響", "加入 reranker 後延遲增加多少？",
                 carol, "investigating", days=25)
    g_chunk = goal(p2, "Chunk size 與 recall 的關係", "哪個 chunk size 的 recall@10 最高？",
                   carol, "answered", days=22)
    goal(p2, "建立評測資料集", "需要多少標註問題才足以比較兩種設定？", None, "planned", days=15)

    m_rag = meeting(p2, "Lab Meeting #1（RAG）", "lab", 12, "檢查 baseline 與 chunk 實驗", prof, [prof, carol], 12)
    o_rag = outcome(p2, m_rag, g_chunk, "以 512 tokens 作為後續實驗的預設 chunk size",
                    "512 在 recall 與延遲之間最平衡", "", prof, _ago(12), state="confirmed", confirmer=prof)
    action(p2, "加入 reranker 比較", carol, g_rag, m_rag, "high", today + timedelta(days=7), days=12)

    b_gpu = blocker(p2, g_rag, carol, "reranker GPU 配額不足", "實驗排隊時間過長（示範）", 5)
    progress(p2, g_rag, carol, "建立 baseline 檢索流程", "baseline recall@10 = 0.62（示範數據）",
             "加入 reranker 比較", 20, no_blocker=True)
    progress(p2, g_chunk, carol, "比較 256 / 512 / 1024 tokens 的 chunk size",
             "512 tokens recall@10 最高（示範數據）", "", 15, no_blocker=True)
    progress(p2, g_rag, carol, "reranker 實驗排隊中", "尚無結果", "改用較小的 reranker", 2, cites=[b_gpu])

    # ==================== P3: Edge Deployment Benchmarks (advisor, Alice, Carol) ====================
    p3 = project("Edge Deployment Benchmarks", "在不同邊緣裝置上比較模型部署的延遲與功耗。", 18,
                 [(prof, "advisor"), (alice, "student"), (carol, "student")])
    g_bench = goal(p3, "跨裝置基準測試", "同一模型在三種邊緣裝置上的延遲差異？",
                   alice, "investigating", days=18)
    g_power = goal(p3, "功耗量測流程", "如何在不影響延遲的情況下量測功耗？", carol, "planned", days=16)

    m_edge = meeting(p3, "Lab Meeting #1（Edge）", "lab", 4, "確認裝置清單與量測流程", prof,
                     [prof, alice, carol], 4)
    outcome(p3, m_edge, g_bench, "先用兩種裝置做預跑", "時間有限，三種裝置全部跑完太久", "", prof, _ago(4),
            state="confirmed", confirmer=prof)
    action(p3, "確認電源量測儀校正", carol, g_power, m_edge, "high", today + timedelta(days=3), days=4)
    progress(p3, g_bench, alice, "完成兩種裝置的預跑", "延遲差異約 2 倍（示範數據）",
             "補上第三種裝置", 2, no_blocker=True)

    # ==================== P4: 課程專案範本（已封存）(advisor, Bob) ====================
    p4 = project("課程專案範本（已封存）", "上學期的課程範本，保留作為歷史紀錄。", 90,
                 [(prof, "advisor"), (bob, "student")], state="archived")
    goal(p4, "範本目標", "（已封存）", bob, "archived", days=88)

    db.commit()
    print("Demo data loaded (robust draft). Accounts: advisor/alice/bob/carol@demo.labpulse, password: demo1234")


def run(reset: bool = False) -> None:
    if reset:
        from sqlalchemy import text

        Base.metadata.drop_all(engine)
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
    _migrate()
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


def _migrate() -> None:
    import os

    from alembic import command
    from alembic.config import Config

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = Config(os.path.join(root, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(root, "migrations"))
    command.upgrade(cfg, "head")
