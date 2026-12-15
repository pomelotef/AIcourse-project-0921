"""Meeting Brief AI summary endpoint: permissions, what is (and is not) sent to the model,
and the fallbacks. The model is always a fake here: no API key, no cost."""

import inspect
import json
from types import SimpleNamespace

from app.ai import llm
from app.main import app
from app.routers.ai_summary import get_summary_client

from .conftest import days, iso, now


class FakeClient:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []

    def complete(self, system, user):
        self.calls.append((system, user))
        return self.replies.pop(0)


def use_model(*replies):
    fake = FakeClient(*replies)
    app.dependency_overrides[get_summary_client] = lambda: fake
    return fake


def _meeting_with_records(lab):
    prof, alice, pid = lab["prof"], lab["alice"], lab["pid"]
    goal = prof.post(f"/api/projects/{pid}/goals", {"title": "Vulkan", "assignee_id": lab["ids"]["alice"]}, status=201)
    upd = alice.post(f"/api/goals/{goal['id']}/updates",
                     {"completed": "模型比較完成", "findings": "Gemma 較省記憶體",
                      "new_blockers": [{"title": "Vulkan 編譯失敗"}], "publish": True}, status=201)
    alice.post(f"/api/goals/{goal['id']}/updates", {"completed": "SECRET-DRAFT 還沒想清楚"}, status=201)
    alice.post(f"/api/projects/{pid}/notes", {"body": "SECRET-NOTE 只給自己看", "goal_id": goal["id"]}, status=201)
    alice.post(f"/api/projects/{pid}/goals", {"title": "SECRET-PRIVATE-GOAL", "visibility": "private"}, status=201)
    meeting = prof.post(f"/api/projects/{pid}/meetings", {"title": "M1", "occurred_at": iso(now() + days(1))}, status=201)
    return meeting, upd


def _reply(*points, status="ok", summary="模型比較完成，但 Vulkan 編譯卡住。"):
    return json.dumps({"status": status, "summary": summary,
                       "points": [{"kind": k, "text": t, "record_ids": ids} for k, t, ids in points]},
                      ensure_ascii=False)


def test_disabled_without_an_api_key(lab):
    meeting, _ = _meeting_with_records(lab)
    app.dependency_overrides[get_summary_client] = lambda: None
    r = lab["prof"].post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=200)
    assert r["status"] == "disabled"


def test_summary_cites_brief_records_and_returns_their_labels(lab):
    meeting, upd = _meeting_with_records(lab)
    pid, bid = f"P{upd['id']}", f"B{upd['blockers'][0]['id']}"
    fake = use_model(_reply(("blocker", "Vulkan 編譯失敗，需要討論。", [bid]), ("progress", "完成模型比較。", [pid])))
    r = lab["alice"].post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=200)
    assert r["status"] == "ok"
    assert r["records"] == {bid: "Blocker：Vulkan 編譯失敗（alice）", pid: "進度更新 · Vulkan（alice）"}
    sent = fake.calls[0][1]
    assert f"[{pid}] progress" in sent and "模型比較完成" in sent
    assert f"[{bid}] blocker" in sent


def test_action_state_reaches_the_model_as_the_ui_shows_it(lab):
    # "open" means nobody pressed 開始 yet. Sent as "未開始" it came back as "仍未開始" about the
    # assignee, who may well have started; so it goes out as the UI label, and the prompt says
    # to report it as the recorded status.
    prof, pid = lab["prof"], lab["pid"]
    action = prof.post(f"/api/projects/{pid}/actions",
                       {"title": "量測 KV cache", "assignee_id": lab["ids"]["bob"],
                        "due_date": (now() - days(2)).date().isoformat()}, status=201)
    meeting = prof.post(f"/api/projects/{pid}/meetings", {"title": "M1", "occurred_at": iso(now() + days(1))}, status=201)
    aid = f"A{action['id']}"
    fake = use_model(_reply(("follow_up", "量測 KV cache 的紀錄狀態為待處理，已逾期。", [aid])))
    r = prof.post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=200)
    assert r["status"] == "ok"
    system, sent = fake.calls[0]
    line = next(row for row in sent.splitlines() if row.startswith(f"[{aid}]"))
    assert "狀態：待處理" in line and "已逾期" in line
    assert "未開始" not in sent
    assert "紀錄狀態為待處理" in system


def test_labels_say_whose_record_it_is_but_names_stay_off_the_model(lab):
    # The model sees both students as "student" and cannot tell them apart (Week 15 ethics review),
    # so the page names the person in each cited record's label instead. Names never reach the model.
    prof, alice, bob, pid = lab["prof"], lab["alice"], lab["bob"], lab["pid"]
    goal = prof.post(f"/api/projects/{pid}/goals", {"title": "記憶體優化"}, status=201)
    pa = alice.post(f"/api/goals/{goal['id']}/updates", {"completed": "Vulkan profiling 完成", "publish": True}, status=201)
    pb = bob.post(f"/api/goals/{goal['id']}/updates", {"completed": "KV cache 多 18%", "publish": True}, status=201)
    action = prof.post(f"/api/projects/{pid}/actions",
                       {"title": "比較 int8 與 fp16", "assignee_id": lab["ids"]["bob"]}, status=201)
    meeting = prof.post(f"/api/projects/{pid}/meetings", {"title": "M1", "occurred_at": iso(now() + days(1))}, status=201)
    ids = {"alice": f"P{pa['id']}", "bob": f"P{pb['id']}", "action": f"A{action['id']}"}
    fake = use_model(_reply(("progress", "profiling 完成，KV cache 多 18%。", [ids["alice"], ids["bob"]]),
                            ("follow_up", "int8 與 fp16 比較的紀錄狀態為待處理。", [ids["action"]])))
    r = prof.post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=200)
    assert r["records"] == {ids["alice"]: "進度更新 · 記憶體優化（alice）",
                            ids["bob"]: "進度更新 · 記憶體優化（bob）",
                            ids["action"]: "待辦：比較 int8 與 fp16（負責：bob）"}
    sent = fake.calls[0][1]
    for name in ("alice", "bob", "@test.local"):
        assert name not in sent, name
    assert "| student |" in sent and "（" not in sent   # role only, no name suffix from the labels


def test_drafts_private_records_and_names_never_reach_the_model(lab):
    meeting, upd = _meeting_with_records(lab)
    fake = use_model(_reply(("progress", "完成模型比較。", [f"P{upd['id']}"])))
    lab["alice"].post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=200)
    sent = fake.calls[0][1]
    for secret in ("SECRET-DRAFT", "SECRET-NOTE", "SECRET-PRIVATE-GOAL", "alice", "prof", "@test.local"):
        assert secret not in sent, secret
    assert "| student |" in sent          # only the author's role is sent


def test_outsider_gets_404_and_the_model_is_never_called(lab):
    meeting, _ = _meeting_with_records(lab)
    fake = use_model()
    lab["eve"].post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=404)
    assert fake.calls == []


def test_invented_citation_falls_back_to_the_plain_brief(lab):
    meeting, _ = _meeting_with_records(lab)
    invented = _reply(("progress", "完成。", ["P999"]))
    fake = use_model(invented, invented)
    r = lab["prof"].post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=200)
    assert r["status"] == "unavailable" and r["points"] == [] and r["records"] == {}
    assert len(fake.calls) == 2


def test_meeting_with_nothing_to_summarize_does_not_call_the_model(lab):
    meeting = lab["prof"].post(f"/api/projects/{lab['pid']}/meetings",
                               {"title": "Empty", "occurred_at": iso(now() + days(1))}, status=201)
    fake = use_model()
    r = lab["prof"].post(f"/api/meetings/{meeting['id']}/brief/ai-summary", status=200)
    assert r["status"] == "insufficient_data"
    assert fake.calls == []


def test_real_client_is_off_without_a_key_and_reads_text_blocks(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert llm.get_client() is None
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")
    client = llm.get_client()
    params = inspect.signature(client._client.messages.create).parameters
    assert {"model", "max_tokens", "system", "messages"} <= set(params)
    seen = {}

    def fake_create(**kwargs):
        seen.update(kwargs)
        return SimpleNamespace(content=[SimpleNamespace(type="text", text='{"status": "ok"}')])

    client._client.messages.create = fake_create
    assert client.complete("SYS", "USER") == '{"status": "ok"}'
    assert seen["system"] == "SYS" and seen["messages"] == [{"role": "user", "content": "USER"}]
