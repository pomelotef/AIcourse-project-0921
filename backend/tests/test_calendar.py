"""Calendar endpoint: visibility, date-range edges and Taipei day bucketing."""

from datetime import datetime, timezone

from .conftest import iso

START, END = "2030-03-10", "2030-03-16"


def _cal(api, start=START, end=END, status=200):
    return api.get(f"/api/me/calendar?start={start}&end={end}", status=status)


def test_calendar_lists_actions_and_meetings_in_range(lab):
    prof, alice, bob, pid = lab["prof"], lab["alice"], lab["bob"], lab["pid"]
    aid, bid = lab["ids"]["alice"], lab["ids"]["bob"]

    high = prof.post(f"/api/projects/{pid}/actions",
                     {"title": "high-on-start", "assignee_id": aid, "priority": "high", "due_date": START}, status=201)
    prof.post(f"/api/projects/{pid}/actions",
              {"title": "bob-end", "assignee_id": bid, "priority": "low", "due_date": END}, status=201)
    prof.post(f"/api/projects/{pid}/actions",
              {"title": "out-of-range", "assignee_id": bid, "due_date": "2030-03-17"}, status=201)
    prof.post(f"/api/projects/{pid}/actions", {"title": "no-date", "assignee_id": aid}, status=201)
    canceled = prof.post(f"/api/projects/{pid}/actions",
                         {"title": "dropped", "assignee_id": aid, "due_date": "2030-03-12"}, status=201)
    prof.patch(f"/api/actions/{canceled['id']}", {"state": "canceled", "reason": "方向改變"})

    # 16:30 UTC on the 10th is 00:30 on the 11th in Taipei: it belongs to the 11th.
    prof.post(f"/api/projects/{pid}/meetings",
              {"title": "Lab 3/11", "category": "lab", "occurred_at": iso(_utc(2030, 3, 10, 16, 30)),
               "participant_ids": [aid, bid]}, status=201)
    # 15:59 UTC on the 9th is 23:59 on the 9th in Taipei: outside the range.
    prof.post(f"/api/projects/{pid}/meetings",
              {"title": "before range", "category": "other", "occurred_at": iso(_utc(2030, 3, 9, 15, 59))},
              status=201)

    cal = _cal(prof)
    titles = {a["title"] for a in cal["actions"]}
    assert titles == {"high-on-start", "bob-end", "dropped"}
    by_title = {a["title"]: a for a in cal["actions"]}
    assert by_title["high-on-start"]["priority"] == "high"
    assert by_title["high-on-start"]["due_date"] == START
    assert by_title["high-on-start"]["assignee"]["id"] == aid
    assert by_title["high-on-start"]["project_title"] == "P1"
    # canceled items are returned too; the frontend decides whether to show them
    assert by_title["dropped"]["state"] == "canceled"
    assert high["id"] == by_title["high-on-start"]["id"]

    assert [m["title"] for m in cal["meetings"]] == ["Lab 3/11"]
    assert cal["meetings"][0]["day"] == "2030-03-11"
    assert {m["name"] for m in cal["members"]} == {"prof", "alice", "bob"}
    assert cal["projects"] == [{"id": pid, "title": "P1", "my_role": "advisor"}]


def test_students_see_the_same_project_calendar(lab):
    prof, alice, pid = lab["prof"], lab["alice"], lab["pid"]
    prof.post(f"/api/projects/{pid}/actions",
              {"title": "for-bob", "assignee_id": lab["ids"]["bob"], "due_date": START}, status=201)
    cal = _cal(alice)
    assert [a["title"] for a in cal["actions"]] == ["for-bob"]
    assert cal["projects"][0]["my_role"] == "student"


def test_outsiders_get_no_items_from_other_projects(lab):
    prof, eve, pid = lab["prof"], lab["eve"], lab["pid"]
    prof.post(f"/api/projects/{pid}/actions",
              {"title": "private-to-P1", "assignee_id": lab["ids"]["alice"], "due_date": START}, status=201)
    prof.post(f"/api/projects/{pid}/meetings",
              {"title": "P1 meeting", "category": "lab", "occurred_at": iso(_utc(2030, 3, 12, 2, 0))}, status=201)
    cal = _cal(eve)
    assert [p["id"] for p in cal["projects"]] == [lab["other_pid"]]
    assert cal["actions"] == [] and cal["meetings"] == []
    assert cal["members"] == [{"id": lab["ids"]["eve"], "name": "eve", "project_ids": [lab["other_pid"]]}]


def test_range_is_validated(lab):
    prof = lab["prof"]
    _cal(prof, start="2030-03-16", end="2030-03-10", status=400)
    _cal(prof, start="2030-01-01", end="2030-12-31", status=400)
    _cal(prof, start="not-a-date", end=END, status=422)


def test_user_without_projects_gets_empty_calendar(lab, make_user):
    loner, _ = make_user("loner")
    cal = _cal(loner)
    assert cal == {"projects": [], "members": [], "actions": [], "meetings": []}


def _utc(y, mo, d, h, mi):
    return datetime(y, mo, d, h, mi, tzinfo=timezone.utc)
