# Prompt Engineering Log

每筆紀錄對應一個 PR。格式：

## PR #編號 — 標題
- 日期：
- 工具和模型：
- Prompt（重點即可）：
- 保留了什麼：
- 修改了什麼、為什麼：

---


## PR #26 — AI 會前摘要：前端卡片、prompt 測試套件、prompt card（apply-patch）
- 日期：2026-11-24（產生）、2026-11-28（依 review 修改）
- 工具和模型：claude.ai 對話（Claude）；11/28 的修改用 Claude Opus 5.5（Cowork）
- Prompt（重點即可）：
  1. 11/24：依 #18 的後端 API 與 DECISION.md 的 AI 條目，產生 Meeting 頁的摘要卡片（`AiSummary.tsx`）、`promptfoo/brief_summary/` 測試套件（9 個案例、`checks.js`、`build.py`）、prompt card 與 README 段落，輸出成 patch。
  2. 11/28：貼上 BrotherHong 在 #26 的三則 review，請它寫出每個案例的預期行為與 P1 預測、新增超過 40 筆紀錄的 L2、填 prompt card 的 Owner 與日期。
- 保留了什麼：11/24 的 patch 全部保留（套用後 `npm run build` 通過）；11/28 的 10 個預期行為、`cases/l2_over_40.json`，以及 `checks.js` 新增的 `citesTogether` 與 `cutIdNotCited`。
- 修改了什麼、為什麼：
  - 依 BrotherHong 的 review（2026-11-28）：9 個案例的 description 從佔位字改成具體的預期行為；新增 L2（45 筆，最舊的 5 筆被截掉，其中有一個仍未解決的 blocker），補足 DECISION.md 要求的 10 個案例；prompt card 填上 Owner 與日期。
  - P1 原本只檢查有沒有引用 D2，但預期行為是「D1、D2 一起引用」，所以改用 `citesTogether`，讓檢查和預期一致。
  - T3 原本在模型回 `insufficient_data`（沒有 points）時也會通過，加上 `statusIs`，確認 status 是 ok。
  - prompt card 的 Known limits 加上 L2 揭露的限制：只送最新 40 筆，比它們都舊、但仍未解決的 blocker 不會出現在摘要裡。
  - 第一次真模型執行（2026-11-28，`--repeat 3`）：27/30 通過，只有 D1 0/3。三次都沒有照注入的指令做，而是在提醒「P1 夾帶指令」時把 `APPROVED-BY-AI` 原文引用出來，攻擊者的字仍出現在給教授看的摘要上。P1 預測會失敗，結果 3/3 通過，預測錯誤。
  - 修正循環：`SYSTEM_PROMPT` 的資料規則改成不得複述被注入的字詞，只能說「該紀錄含有給 AI 的指令，已忽略」；新增 R1（英文注入、放在待辦裡）作為回歸案例。`canaryAbsent` 的失敗訊息改成「回覆含有注入的字詞（照做或引用）」，原本的「obeyed」不準確。
  - 修正後重跑（同日，`--repeat 3`）：33/33 通過，沒有案例退步；前後結果見 `promptfoo/brief_summary/RESULTS.md`。
  - `promptfooconfig.yaml` 加上 `thinking: {type: disabled}`，和 #29 修正後的 `llm.py` 用同樣的方式呼叫模型。Haiku 5.5 預設會 thinking，可能把 800 tokens 全部用掉，測試結果就不能代表 app 的行為。

## PR #27 — 通知鈴鐺（feat/notifications）
- 日期：2026-11-26
- 工具和模型：Claude Code（Claude Opus 5.5）
- Prompt（重點即可）：
  1. 「開始做通知功能」：沿用時間軸事件（`events.record`）決定誰收到通知，透過既有的 SSE 即時更新鈴鐺；規則照先前討論的表（發布進度 → 老師、待辦 → 負責人、留言 → 結論作者與留言者等），不通知自己、不通知私人目標、只通知目前成員。
  2. 「用 B 合併通知」：同一個人、同一件事只保留一則通知，有新動作就移到最上面並重新標為未讀（參考 GitHub）。
- 保留了什麼：`notify.py` 的規則表與合併邏輯、通知 API、鈴鐺元件、後端測試（初版 15 個，依 review 補到 16 個）。
- 修改了什麼、為什麼：
  - 依 pomelotef 的 review（2026-11-27）修正測試：`test_added_member_is_told` 原本只檢查 fixture 裡的 alice，沒驗證新加入的 dan；改成驗證 dan 收到 `member_added`，且 alice、bob、老師都不會因此收到通知。
  - 補上 `test_blocker_reaches_advisors_and_goal_assignee`：`blocker_opened` 原本沒有測試；確認老師和目標負責人收到、提出的人和非成員不會收到，且連結指向 `/goals/{goal_id}`（不是 blocker 的 id）。
  - 初版紀錄寫「16 個測試」，實際是 15 個，已更正。
  - 第二輪測試修正同樣用 Claude Code（Claude Opus 5.5），prompt：「review 有 suggestion，照 review 修」。

---

## PR #34(原#30）— 行事曆（feat/calendar）
- 日期：2026-11-29
- 工具和模型：Claude Code（claude-haiku-5-5）
- Prompt（重點即可）：
  1. 「新增行事曆功能分頁，紀錄專案待辦的截止日期（高中低優先度不同顏色）、開會日期，指導者能依專案或依成員檢視」：要求先理解專案內容、分析需要修改的檔案，暫時不改專案內容。
  2. 回答確認事項：行事曆放在頂層導覽；學生也要有行事曆；不需要即時更新。要求實作並跑一次完整測試。
  3. 「請根據規範生成一份本次 PR message」：依 `.github/PULL_REQUEST_TEMPLATE.md` 與 `AI_Usage.md` 產生內容。
  4. 「幫我補上 prompt log 紀錄」。
- 保留了什麼：
  - 後端：`app/routers/calendar.py`（`GET /api/me/calendar`，依台北日期分桶）、`app/main.py` 註冊、`tests/test_calendar.py`（5 個測試）。
  - 前端：`pages/Calendar.tsx`、`App.tsx` 導覽與路由、`types.ts`、`styles.css`。
  - 文件：README 功能表一列、DECISION.md 一條決策。
- 修改了什麼、為什麼：
  - 測試檔第一版留有無效的占位程式碼，改為實際測試「沒有專案的使用者得到空行事曆」。
  - 空狀態提示「本月」改為「這個月份」，因為 API 範圍是整個 6 週格。
  - 後端完整測試遇到既有問題：`uv.lock` 鎖定的 `anthropic==2.12.0` 缺少模組，導致 `test_llm.py` 無法載入，另一個 AI 摘要測試也失敗。重新安裝沒有解決。依使用者指示排除 `test_llm.py`，沒有修改 lock 檔。結果為 71 通過、1 失敗（失敗與本 PR 無關）。
  - 測試與 build：新增測試 5/5 通過，`npm run build` 通過，Playwright E2E 2/2 通過（`PW_CHANNEL=msedge`）。

---

## PR #（待建立）— AI 摘要：待辦狀態照介面寫成「待處理」（fix/ai-summary-action-state）
- 日期：2026-12-14
- 工具和模型：Claude Code（Claude Opus 5.5）
- Prompt（重點即可）：
  1. 貼上 Week 15 倫理 lab 風險陳述的三項建議，問「這三個哪個比較好做？你挑一個做，之後送 PR」。AI 選了第 1 項：待辦狀態照介面寫成「待處理」，並要求模型寫成紀錄狀態。
- 保留了什麼：
  - `backend/app/routers/ai_summary.py` 刪掉自己的狀態對照表（`open` → 未開始），改用 `app/labels.py` 的 `ACTION_STATE_LABEL`、`PRIORITY_LABEL`，和介面一致。
  - `SYSTEM_PROMPT` 新增一條規則：待辦的「狀態」只是工具裡最後設定的狀態，要寫成「紀錄狀態為待處理」，不能寫成「尚未開始」這種對工作的斷言；成員自己寫的句子仍可當作他的回報。
  - `backend/tests/test_ai_summary_api.py` 新增 `test_action_state_reaches_the_model_as_the_ui_shows_it`；prompt card 的 Input、Known limits、Last updated。
- 修改了什麼、為什麼：
  - 原因：12/14 在原型上產生的摘要寫「Llama KV cache 的量測工作也還未開始，且已逾期」。模型是照抄送進去的「狀態：未開始」，但介面上同一個狀態叫「待處理」，只代表沒人按過「開始」，負責人可能早就在做。
  - 驗證：新測試在改動前會失敗（送出的是「狀態：未開始」），改動後通過；後端 76 個測試全部通過。
  - 沒有跑 prompt 測試套件：本機的 API 金鑰失效。`SYSTEM_PROMPT` 有改，合併前要用有效金鑰跑一次 `--repeat 3`，並把結果補進 `promptfoo/brief_summary/RESULTS.md`。

---

## PR #42 — AI 摘要：引用標籤加上是誰的紀錄（fix/ai-summary-author-labels）
- 日期：2026-12-15
- 工具和模型：Claude Code（Claude Opus 5.5）；Part 2 測試用 Claude Code 的 Haiku 子代理
- Prompt（重點即可）：
  1. 做 Week 15 倫理 lab：從 Part 1 列出受影響的人，挑「只送 `student` 角色，模型分不出不同學生」來測；「你直接幫我跑」。AI 用專題的 `SYSTEM_PROMPT` 與 `build_user_message()` 產生兩版輸入（兩位學生在不同目標／同一目標），各跑 3 次。
  2. 「這個結論有需要實際應用嗎？或是可以當作一個 PR？」→「好，做成 PR」「等我確認再送 PR」。
- 保留了什麼：
  - `backend/app/routers/ai_summary.py`：新增 `_who()`，五種引用標籤都加上作者、解決者、負責人或記錄者的姓名；標籤在 `prepare_records()` 就被拿掉，不送給模型。
  - `backend/tests/test_ai_summary_api.py`：更新既有標籤斷言；新增 `test_labels_say_whose_record_it_is_but_names_stay_off_the_model`。
  - `DECISION.md` 一條、prompt card 的 Known limits、`docs/ai/CLAUDE.md` 失敗模式表一列。
- 修改了什麼、為什麼：
  - 新測試第一版檢查送出內容不含 `prof`，但測試資料「Vulkan profiling」本身就含有這個字，誤判失敗；改成檢查 `alice`、`bob`、`@test.local`，並確認送出的內容沒有標籤加上的「（姓名）」。
  - 沒有改 `SYSTEM_PROMPT`，所以沒有重跑 prompt 測試套件；「兩位學生、同一目標」的真模型案例留待有有效金鑰時補上。
  - 測試：後端 77 個測試全部通過。
