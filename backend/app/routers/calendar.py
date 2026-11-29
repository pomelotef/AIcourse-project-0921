"""Calendar: action due dates and meetings across every project the caller belongs to.

Visibility matches the project pages: any member can already see all actions and meetings
of their project, so the calendar adds no new access. Days are bucketed in Taipei time
(UTC+8) like the rest of the app; due dates are plain calendar dates.
"""

from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ActionItem, Meeting, Project, ProjectMember, User
from ..security import current_user
from ..serialize import Ser

router = APIRouter(prefix="/api/me", tags=["calendar"])

TAIPEI = timezone(timedelta(hours=8))
MAX_RANGE_DAYS = 93


@router.get("/calendar")
def calendar(
    start: date = Query(description="First day (inclusive), Taipei date"),
    end: date = Query(description="Last day (inclusive), Taipei date"),
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    if end < start:
        raise HTTPException(400, "結束日期不能早於開始日期")
    if (end - start).days > MAX_RANGE_DAYS:
        raise HTTPException(400, f"日期範圍最多 {MAX_RANGE_DAYS} 天")

    memberships = (
        db.query(Project, ProjectMember.role)
        .join(ProjectMember, ProjectMember.project_id == Project.id)
        .filter(ProjectMember.user_id == user.id)
        .order_by(Project.created_at)
        .all()
    )
    projects = [{"id": p.id, "title": p.title, "my_role": r} for p, r in memberships]
    pids = [p.id for p, _ in memberships]
    titles = {p.id: p.title for p, _ in memberships}
    ser = Ser(db)

    actions = (
        db.query(ActionItem)
        .filter(ActionItem.project_id.in_(pids), ActionItem.due_date >= start, ActionItem.due_date <= end)
        .order_by(ActionItem.due_date, ActionItem.id)
        .all()
        if pids else []
    )

    # Taipei-local day boundaries converted to UTC for the meeting query.
    lo = datetime.combine(start, time.min, tzinfo=TAIPEI).astimezone(timezone.utc)
    hi = datetime.combine(end + timedelta(days=1), time.min, tzinfo=TAIPEI).astimezone(timezone.utc)
    meetings = (
        db.query(Meeting)
        .filter(Meeting.project_id.in_(pids), Meeting.occurred_at >= lo, Meeting.occurred_at < hi)
        .order_by(Meeting.occurred_at, Meeting.id)
        .all()
        if pids else []
    )

    members: dict[int, dict] = {}
    for m_row in (
        db.query(ProjectMember, User)
        .join(User, User.id == ProjectMember.user_id)
        .filter(ProjectMember.project_id.in_(pids))
        .all()
        if pids else []
    ):
        pm, u = m_row
        row = members.setdefault(u.id, {"id": u.id, "name": u.name, "project_ids": []})
        row["project_ids"].append(pm.project_id)

    return {
        "projects": projects,
        "members": sorted(members.values(), key=lambda r: r["name"]),
        "actions": [
            {**ser.action(a), "project_title": titles[a.project_id]} for a in actions
        ],
        "meetings": [
            {
                **ser.meeting(m),
                "project_title": titles[m.project_id],
                "day": m.occurred_at.astimezone(TAIPEI).date().isoformat(),
            }
            for m in meetings
        ],
    }
