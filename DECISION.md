# Decisions Log

## 2026-09-21 — Initial code steward
**What:** SamTsai0316 is the initial code steward for the team.
**Why:** Volunteered

## 2026-11-20 — MVP 技術選型：FastAPI + React/TypeScript + SQLite
**What:** 後端 FastAPI + SQLAlchemy + Alembic（uv 管理），前端 React + TypeScript + Vite，資料庫先用 SQLite，E2E 用 Playwright，CI 用 GitHub Actions。
**Why:** repo 原本沒有程式碼；這組合 API 清楚、好測試，四人都能在本機一鍵啟動。SQLite 免安裝，之後要多人部署時改 `LABPULSE_DATABASE_URL` 即可換 PostgreSQL。
**Alternative rejected:** 一開始就上 PostgreSQL + Docker（增加每位組員的啟動成本）。

## 2026-11-20 — 不做 Workspace 層，用「專案成員 + 角色」控管權限
**What:** 權限只看 ProjectMember；角色（advisor / student）是每個專案的屬性，同一人可以在 A 專案當指導者、B 專案當學生。
**Why:** CP1 的結構是「計畫 → 研究目標 → 進度／阻礙／下一步／meeting 決定」，MVP 不需要再多一層 workspace；少一層就少一組權限規則要測。
**Alternative rejected:** 交接文件建議的 Workspace → Project 兩層。

## 2026-11-20 — 可見範圍只有「專案共享」和「作者私人」兩種
**What:** 目標可設為私人；私人目標不能有子目標、進度、blocker、待辦或 meeting 結論，也不能指派給別人。已有共享紀錄的目標不能改回私人；改為私人時，它過去的時間軸事件也一併改為私人。私人筆記獨立成一張表、不產生時間軸事件。未發布的進度草稿只有作者看得到。
**Why:** 交接文件要求教授的私人規劃不能透過關聯、列表、統計或 API 洩漏。直接禁止私人目標被關聯，比在每個查詢都過濾更不容易出錯。所有檢查都在後端，看不到的資料一律回 404，避免用 ID 探測。
**Alternative rejected:** 「指定參與者可見」第三種範圍（等有實際需求再加）。

## 2026-11-20 — Meeting 結論：教授與學生都能記錄，學生記錄需教授確認
**What:** 指導者記錄的結論直接是「已確認」；學生記錄的標示「待指導者確認」，教授確認前作者可以修改。已確認的結論不能直接改，補充或修正用留言。
**Why:** CP1 寫的是「由教授記錄結論」，但受訪者也提到教授不一定會使用系統；標示確認狀態可以避免把單方筆記當成雙方共識，同時保留決策歷史。

## 2026-11-20 — Meeting 分類與 Brief 的比較範圍
**What:** Meeting 有固定分類：Lab Meeting、產學 Meeting、個別 Meeting、其他。Brief 只跟「同專案、同分類」的上一次 meeting 比較，範圍是（上次 meeting 時間, 本次 meeting 時間]。
**Why:** 受訪者 Student1 每週有兩次 Lab Meeting 和一次產學 Meeting，希望兩種紀錄不要混在一起，也要能分辨教授與產學合作方的建議。固定分類比自訂分類簡單，之後有需要再開放自訂。

## 2026-11-20 — 待辦加入優先度，取消或改期必須填原因
**What:** 待辦有優先度（高／中／低）與可選期限，列表依「未完成 → 優先度 → 期限」排序。取消、移動既有期限都必須填原因並寫入時間軸。進度更新裡的「下一步」不會自動變成待辦，要使用者按「轉成待辦」。
**Why:** Student1 希望「將 Meeting 中交代的工作轉成待辦事項，標記優先順序、期限及完成狀態」。保留取消與改期原因，避免把「沒做」和「做完」混在一起。

## 2026-11-20 — 教授多專案總覽納入 MVP，規則明示且不排名
**What:** 總覽只列使用者擔任指導者的專案，可依專案或依成員檢視。「需要關注」的規則都寫在畫面上：超過更新週期（預設 14 天，可選 7／14／21／30）沒有新進度、blocker 開啟超過 7 天、待辦超過期限、學生記錄的結論待確認。
**Why:** CP1 承諾「教授能快速了解各計畫近況」。顯示的是「資訊可能過期」，不是「學生沒進度」，也不做學生排名，避免變成監控工具。

## 2026-11-20 — 實驗版本比較延後
**What:** MVP 不做實驗版本比較；進度更新與目標可以附「實驗紀錄」類型的外部連結。
**Why:** 先驗證集中記錄研究脈絡是否有效（CP1 評估重點），版本比較的資料結構等有使用者回饋再設計。

## 2026-11-20 — Windows 上改用 SQLAlchemy 純 Python 實作
**What:** `app/__init__.py` 預設設定 `DISABLE_SQLALCHEMY_CEXT_RUNTIME=1`；所有指令透過 `uv run python manage.py …` 與 `uv run python -m pytest` 執行。
**Why:** 組員電腦上的 Windows 智慧型應用程式控制會擋下 SQLAlchemy 未簽章的 C 擴充與 `.venv` 裡的 exe。MVP 的資料量下效能差異可以忽略。

## 2026-11-20 — code steward
**What:** SamTsai0316 is the code steward for this PR#13.
**Why:** Volunteered

## 2026-11-22 — 加入選用的 AI 會前摘要
**What:** Meeting 頁面新增「AI 會前摘要」：把該場 Meeting Brief 的紀錄交給模型，產生 1–3 句摘要與最多 6 個討論重點（阻礙、需要決定、待追蹤、進度），每一點都標出依據的紀錄。AI 只負責整理與引用，所有決策仍由教授在 meeting 中做；`Draft_Evaluation_Plan.md` 的 Human-AI boundary 同步改為「AI 只做摘要與引用，決策由人做」。
**Why:** 對應評估計畫的成功定義「會前準備時間減少 10%」，也補上 CP2 的 AI 元件。

## 2026-11-22 — AI 只讀 Brief 已公開的紀錄，只送角色不送姓名
**What:** `POST /api/meetings/{id}/brief/ai-summary` 直接呼叫 `meeting_brief()` 取得紀錄（已發布的進度、共享目標的 blocker、待辦、上次的決策），轉成 P／B／A／D 編號後才送出；草稿、私人筆記、私人目標一律不送；作者只送角色（student／advisor），不送姓名與 email；只送最近 40 筆，每筆截到 400 字。
**Why:** 摘要會顯示給整個專案，必須和 Brief 用同一套權限。不採用「另外查資料庫」，因為要再寫一套過濾，容易漏掉草稿與私人資料。姓名對摘要沒有幫助，卻會把個資送到外部 API；筆數與字數上限用來控制成本。

## 2026-11-22 — AI 功能預設關閉，金鑰只放環境變數
**What:** 後端有 `ANTHROPIC_API_KEY` 才啟用，否則 endpoint 回 `disabled`；模型預設 `claude-haiku-5-5`，可用 `LABPULSE_AI_MODEL` 更換；`anthropic` 透過 `uv add` 加入，同時更新 `uv.lock`。
**Why:** CI 與沒有金鑰的組員都要能正常執行；CI 使用 `uv sync --locked`，lock 檔沒一起更新就會失敗；金鑰只放在 shell，不進 repo。

## 2026-11-22 — 程式檢查 AI 回覆，失敗就退回原本的 Brief
**What:** 模型必須回固定格式的 JSON；`validate()` 檢查欄位、允許值、長度，以及「每個引用的紀錄 ID 都存在於輸入中」。不合格就附上問題清單重試一次，仍失敗回 `unavailable`，頁面只顯示原本的 Brief；Brief 沒有任何紀錄時不呼叫模型。
**Why:** 格式錯誤通常重試一次就能修好；引用不存在的紀錄代表模型編造出處，必須擋下。不採用無限重試或第二個模型審查，因為成本高，也不保證更正確；AI 失敗時 meeting 頁面不能跟著壞掉。

## 2026-11-22 — 摘要按下按鈕才產生，不存進資料庫
**What:** 摘要卡片只在按下「產生 AI 摘要」時呼叫模型，結果標示為 AI 產生並列出依據的紀錄；切換「只看某位成員」時清空重來；摘要不寫入資料庫。
**Why:** 每次產生都是付費的模型呼叫，而大多數人打開頁面只是要看 Brief。列出依據讓使用者能回頭對照原始紀錄。不存資料庫，可以避免紀錄更新後看到過期的摘要，MVP 先保持簡單。

## 2026-11-22 — AI 摘要的兩層測試
**What:** 第 1 層：`test_brief_summary.py` 與 `test_ai_summary_api.py` 用假模型，隨 CI 執行，不需要金鑰。第 2 層：`promptfoo/brief_summary/` 用真模型手動執行，至少 10 個案例、`--repeat 3`、一次修正循環；每個案例的預期行為由全組在第一次執行前寫好。
**Why:** 權限、驗證、退回這些程式行為必須每次都一樣，所以用假模型測。模型的回覆有隨機性，要重複執行才算證據。這也對應 CP2 的 prompt 測試套件要求。

## 2026-11-22 — code steward
**What:** AlanCheng1000 is the code steward for this PR (Commit 3bf4669).
**Why:** Volunteered

## 2026-11-22 — code steward
**What:** SamTsai0316 was the code steward for PR #13 (BrotherHong, LabPulse MVP: goals, updates, Meeting Brief, advisor overview). Requested changes twice on 2026-11-20: links on a shared goal were hidden when the goal became private, and a student could reassign a goal the advisor had assigned. Approved and merged into main on 2026-11-22 (merge commit 7455fee) after both were fixed.
**Why:** Volunteered.

## 2026-11-22 — 頁面即時更新改用 Server-Sent Events（PR #19）
**What:** 後端新增 `/api/live` SSE 串流。資料庫有新增或修改時，ORM hook 找出受影響的專案，只通知看得到這筆資料的人：私人目標和未發布的草稿只通知作者，掛在私人目標上的連結也一樣。前端收到通知後，在背景重新載入目前頁面。如果資料已經被刪除或失去權限（404／403），就清空畫面上的舊內容。
**Why:** 原本要手動重新整理才看得到別人的修改，meeting 中兩人同時編輯時容易看到過期的資料。通知只帶「哪個專案有變」，不帶內容；前端重新呼叫 API 時，仍然走原本的權限檢查，所以不會因為即時更新而洩漏私人資料。
**Alternative rejected:** WebSocket（我們只需要伺服器單向通知，SSE 較簡單、不需額外套件）；前端每隔幾秒輪詢（浪費請求，更新也比較慢）。

## 2026-11-23 — code steward
**What:** SamTsai0316 was the code steward for PR #18 (pomelotef, AI summary for the Meeting Brief, backend). Approved and merged into main on 2026-11-23 (merge commit e40d367).
**Why:** Volunteered.

## 2026-11-26 — 通知鈴鐺：沿用時間軸事件，同一件事只留一則通知（PR #27）
**What:** 右上角新增通知鈴鐺。通知在 `events.record()` 寫入時間軸事件時一起產生，誰收到通知由 `notify.py` 的規則表決定：進度發布、學生記錄的結論通知指導者；blocker 通知指導者和目標負責人；待辦通知負責人；結論被確認通知作者；留言通知作者和之前留言的人；加入專案通知被加入的人。做這件事的人不會收到自己的通知；私人事件不產生通知；已離開專案的人看不到該專案的通知。同一個人對同一件事只保留一則通知，有新動作時更新內容、改回未讀並移到最上面；自己對那件事採取動作時，自己的通知自動標為已讀。
**Why:** 使用者不用逐頁翻找誰更新了什麼。直接沿用時間軸事件，就不必另外寫一套觸發點，事件和通知也不會不一致。合併成一則（類似 GitHub 的 thread），避免同一個待辦改幾次就洗版，完整歷史仍然在時間軸上。
**Alternative rejected:** 每次修改都產生一則新通知（容易洗版）；Email 通知（這次不做，之後可以沿用同一份規則）。

## 2026-11-24 — code steward
**What:** pomelotef is the code steward for this PR (Commit 534a9ac).
**Why:** Volunteered

## 2026-11-27 — code steward
**What:** pomelotef is the code steward for this PR (Commit 5ea3827).
**Why:** Volunteered

## 2026-11-28 — AI 摘要呼叫模型時關閉 thinking
**What:** `AnthropicClient.complete()` 送出時加上 `thinking={"type": "disabled"}`，`max_tokens` 維持 800。
**Why:** `claude-haiku-5-5` 預設會先 thinking，用 demo 資料實測時 800 tokens 全部用在 thinking，沒有任何文字回覆，所以每次摘要都是 `unavailable`。摘要只是把紀錄整理成固定格式的 JSON，不需要推理；關閉後實測輸出約 600 tokens，並通過 `validate()`。
**Alternative rejected:** 調高 `max_tokens`（thinking 長度沒有上限，仍可能用光，成本與等待時間也會增加）；調低 effort（模型仍會 thinking，不保證留下足夠的空間給回覆）。Haiku 5.5 只有在 effort 為 high 以下時才能關閉 thinking，目前使用預設的 medium。

## 2026-11-28 — code steward
**What:** BrotherHong is the code steward from 2026-11-28 until merge day. During this period only the steward approves PRs and merges them into main. Open PRs at handoff: #26 (pomelotef, AI summary frontend and promptfoo suite, review required) and #27 (SamTsai0316, notification bell, changes requested, waiting for the author).
**Why:** Each member must serve as steward at least twice; BrotherHong has not served yet.

## 2026-11-29 — 行事曆：頂層分頁，成員與學生看到相同範圍
**What:** 新增頂層「行事曆」頁（`GET /api/me/calendar?start=&end=`）。顯示使用者所屬所有專案的待辦期限與 meeting；指導者與學生看到的內容相同，可依專案或依成員篩選。待辦以優先度分色，逾期標示；會議以台北日期分桶。<br>格子的日期用的是瀏覽器所在地的日期，但後端用台北時間判斷 meeting 落在哪一天（day 欄位）。使用者在台灣時兩邊一致；如果不在台灣（例如出國開會），月曆的範圍和 meeting 的日期可能會差一天。<br><br>
**Why:** 專案頁本來就讓所有成員看到全部待辦與 meeting，行事曆只是另一種排列，因此不新增權限規則。頂層分頁才能跨專案依成員檢視。沒有新增資料表欄位，`due_date` 與 `occurred_at` 已足夠。<br><br>
**Alternative rejected:** 只放在專案頁分頁（無法跨專案依成員檢視）；引入月曆套件（增加依賴與 lock 檔變更，目前的需求用手刻格子即可）。<br>

## 2026-11-29 — Merge day：事前沒有合併計畫，結果事後記錄
**What:** CP2 截止前沒有召開四人的 merge day 會議，steward（BrotherHong）也沒有在事前寫合併計畫。11/28–29 由 steward 逐一 review 開著的 PR，再由不同成員合併。<br>
**Outcome (2026-11-29):** 合併了 #27、#28、#29、#26、#32、#33、#34；#30 由作者關閉，同一分支改開 #34。落後 main 的分支（#26、#29、#34）都以合併 main 的方式更新，沒有手動解衝突的紀錄。每次合併後 main 上的 CI（含兩帳號 E2E）都通過。Fresh-clone 測試由 BrotherHong 執行，照 README 安裝、75 個測試、後端啟動、前端 build 全部成功。留到 CP2 之後：#31、重複的 PR template 檔。詳細見 `docs/merge_day.md`。<br>
**Why:** 如實記錄這次沒有照流程做。下次 steward 要在合併前先把合併計畫寫進這份文件。<br>
**Led by:** BrotherHong<br>

## 2026-11-29 — code steward
**What:** AlanCheng1000 is the code steward for PR #28 and #29.<br>
**Why:** Volunteered<br>

## 2026-11-30 — AI 四項決策一 何時停
**What:** AI 會前摘要只在已登入的專案成員按下按鈕時執行。沒有 `ANTHROPIC_API_KEY` 時回 `disabled`；Brief 沒有可摘要紀錄時回 `insufficient_data`，不呼叫模型。回覆通過格式、長度與引用 ID 驗證後立即停止；模型判定資料不足時也停止，不自行補資料。格式或引用不合格時附上問題清單重試一次，第二次仍不合格就回 `unavailable`。網路、逾時、限流等例外在 SDK 重試用盡後直接停止，不再進入下一輪內容修正。<br>
**Limits:** 輸入只取最新 40 筆，本文每筆截到 400 字後可附截斷標記；輸出上限 800 tokens、摘要 300 字、最多 6 點且每點 200 字。應用層最多呼叫 `complete()` 兩次，但 SDK 每次另有 `max_retries=1`，因此不能把它描述成「最多兩個 HTTP 請求」。`timeout=30.0` 是 SDK 的逾時設定，並非整個流程保證 30 秒內結束。目前沒有全流程硬截止時間、取消按鈕或跨請求費用上限。<br>
**Why:** 限制無效重試與輸入輸出量；資料不足時保留空白，避免猜測研究進度。超出 40 筆時仍要查看原始 Brief，因為較舊但未解決的 blocker 可能被截掉。<br>
**Evidence:** `backend/app/ai/brief_summary.py`、`backend/app/ai/llm.py`、`backend/app/routers/ai_summary.py`。<br>

## 2026-11-30 — AI 四項決策二 誰核准
**What:** 分開處理「啟動摘要」「採用內容」「修改功能」三種責任。專案成員（指導者或學生）可手動啟動摘要；沒有逐次由教授批准生成的程式關卡。摘要僅供參考，採用前由閱讀者對照來源；研究方向、正式 meeting 結論與工作指派由有權限的人決定。學生記錄的 meeting 結論仍須指導者確認，指導者記錄的結論直接為已確認；AI 不會自行建立或確認結論、建立待辦、修改期限或關閉 blocker。<br>
**Ownership:** AI 元件負責人沿用 prompt card 的陳宥丞（GitHub `pomelotef`）。部署管理者保管金鑰並控制是否啟用；模型、prompt、資料範圍或重試規則的修改，依 `AI_Usage.md` 由非作者人工 review，通過相應測試後由當期 code steward 按團隊流程處理。這是本次填寫的責任分工，不表示已取得新的團隊簽核。<br>
**Why:** 「程式驗證通過」不等於教授核准，也不保證語意正確。人工採用與正式紀錄確認必須維持清楚邊界。<br>
**Evidence:** `backend/app/routers/ai_summary.py`、`backend/app/routers/meetings.py`、`docs/ai/brief_summary_prompt_card.md`、`AI_Usage.md`。<br>

## 2026-11-30 — AI 四項決策三 能碰什麼與有沒有金鑰
**What:** 模型只接收 `meeting_brief()` 已做權限篩選的資料：已發布進度、共享目標的未解決與期間已解決 blocker、上次承諾與延續待辦、上次同分類 meeting 的結論；可沿用成員篩選。只送角色、目標名稱、日期、文字與 P／B／A／D 引用 ID，不另外提供作者姓名或 email 欄位。草稿、私人筆記、私人目標與其他專案資料不送。模型沒有資料庫寫入、檔案、shell、任意網址瀏覽或其他工具呼叫能力；摘要只回到前端，不存入資料庫。<br>
**Keys:** 此功能透過 Anthropic API，啟用時需要後端環境變數 `ANTHROPIC_API_KEY`；`LABPULSE_AI_MODEL` 可指定模型，程式預設值為 `claude-haiku-5-5`。金鑰只供後端 SDK 驗證使用，不放在前端、prompt、報告或 Git；沒有金鑰時核心功能與原始 Brief 仍可用。<br>
**Boundary:** 不傳姓名欄位不等於已完整匿名化。使用者若把姓名、email、未公開研究內容或金鑰直接寫進共享文字或目標標題，目前程式沒有自動遮罩，仍可能傳到外部模型服務。操作規範是送出前由資料提供者確認內容可外送；敏感資料應留在私人區域，或由管理者停用 AI。外部服務的資料保留政策需由部署管理者另外確認，不能由「本機不存摘要」推定外部也不保留。<br>
**Why:** 以最小必要資料完成整理，避免 AI 取得超出目前任務的資料與操作能力。<br>
**Evidence:** `backend/app/routers/ai_summary.py`、`backend/app/ai/brief_summary.py`、`backend/app/ai/llm.py`、`.env.example`。<br>

## 2026-11-30 — AI 四項決策四 失敗時使用者看到什麼
**What:** AI 失敗時保留原始 Meeting Brief，不展示未通過驗證的模型回覆，也不自動將內容寫成正式決策。介面依狀態顯示以下現有文案：

| 狀態 | 使用者看到的內容 |
|---|---|
| `disabled` | 伺服器沒有設定 AI 金鑰，AI 摘要目前沒有啟用。 |
| `insufficient_data` | 這段期間的紀錄太少，無法產生摘要。 |
| `unavailable` | AI 這次沒有產生可信的摘要，請直接參考下方的 Meeting Brief。 |
| 前端無法連線 | 無法連線到伺服器，請確認後端已啟動 |<br>

**Recovery:** 使用者可以繼續閱讀 Brief、補齊紀錄後手動重新產生。請求進行中顯示「產生中…」並停用按鈕。未登入或非成員仍依 API 的 401／404 權限處理，不改成空白成功。成功時標示「由 AI 依下方 Meeting Brief 的紀錄產生，只供會前參考」，每點列出來源標籤。<br>
**Known gap:** 若曾經成功產生摘要，後續重新產生發生 HTTP／連線錯誤，現有元件會顯示錯誤，但可能仍保留上一次成功結果；同一頁的原始資料更新也不會自動使摘要失效。後續應補上「舊摘要／資料已更新」提示或清空結果。`unavailable` 文案中的「可信」只代表程式檢查未通過，不是對成功摘要的事實保證。<br>
**Why:** 摘要是可選的輔助閱讀功能；失敗不應中斷會議準備，也不能讓舊摘要被誤認為最新資料。<br>
**Evidence:** `frontend/src/components/AiSummary.tsx`、`frontend/src/api.ts`、`frontend/src/pages/MeetingPage.tsx`。<br>

## 2026-12-14 — AI 摘要的待辦狀態照介面寫成「待處理」，模型只能寫成紀錄狀態
**What:** AI 摘要送給模型的待辦狀態，改用介面同一份標籤（`app/labels.py`）：`open` 從「未開始」改成「待處理」。`SYSTEM_PROMPT` 新增一條規則：待辦的「狀態」只是工具裡最後設定的狀態，要寫成「紀錄狀態為待處理」，不能寫成「尚未開始」「還沒做」；成員自己寫在紀錄裡的句子仍可當作他的回報。新增測試確認送出的是「待處理」，且 prompt 帶有這條規則。<br>
**Why:** Week 15 倫理檢查時，在原型上產生的摘要寫「Llama KV cache 的量測工作也還未開始，且已逾期」。模型只是照抄我們送的「未開始」，但這個狀態只代表沒人按過「開始」，負責人可能早就在做，而且他不一定有出席那次 meeting。摘要放在首屏、語氣肯定，教授可能據此誤判他落後。<br>
**Alternative rejected:** 只改送出的文字、不改 prompt（模型看到「待處理」大概不會寫「未開始」，但不能保證）；把「未開始」留著、在介面加警語（問題出在送給模型的資料，不在介面）。<br>
**Pending:** `SYSTEM_PROMPT` 有改，合併前要用有效金鑰重跑 prompt 測試套件（`--repeat 3`），結果補進 `promptfoo/brief_summary/RESULTS.md`。同一次檢查找到的另外兩項還沒處理：總結段落沒有附來源、摘要產生後不會隨紀錄更新。<br>
**Evidence:** `backend/app/routers/ai_summary.py`、`backend/app/ai/brief_summary.py`、`backend/tests/test_ai_summary_api.py`、`docs/prompt-log.md`。<br>
**Led by:** pomelotef<br>

## 2026-12-14 — AI 摘要失敗時不顯示「由 AI 產生」的說明（PR #39）
**What:** AI 會前摘要卡片的灰字說明「由 AI 依下方 Meeting Brief 的紀錄產生，只供會前參考……」只在兩種情況顯示：還沒按下按鈕時（介紹這個功能），以及摘要成功時。狀態是 `disabled`、`insufficient_data` 或 `unavailable` 時隱藏，只顯示對應的失敗提示。<br>
**Why:** 團隊內部試跑時用無效的 API 金鑰測試，摘要失敗，但卡片仍寫著「由 AI……產生」，畫面上卻沒有任何 AI 內容，容易讓人把下方的失敗提示誤認為 AI 的摘要。說明文字應該只描述畫面上真的存在的內容。這是 Phase 3 根據試跑結果做的修改；試跑者是組員，不是外部使用者。<br>
**Alternative rejected:** 失敗時把說明換成另一段文字（下方的失敗提示已經說明了狀況，再加一行會重複）；維持不變（會讓使用者誤以為有摘要）。<br>
**Led by:** SamTsai0316<br>

## 2026-12-14 — code steward
**What:** SamTsai0316 and pomelotef are the code steward for 12/14.<br>
**Why:** Volunteered<br>

## 2026-12-15 — AI 摘要的引用標籤加上是誰的紀錄，姓名仍不送給模型
**What:** AI 會前摘要每個重點下方的「依據」標籤，加上紀錄是誰的：進度與 blocker 寫作者（例如「進度更新 · 記憶體優化（alice）」），已解決的 blocker 寫「解決：」、待辦寫「負責：」、上次決策寫「記錄：」。標籤只在後端組好後回給前端；`prepare_records()` 送給模型前就把標籤拿掉，模型仍然只看到 `student`／`advisor`。新增測試確認兩位學生的標籤分得出來，且姓名與 email 都不在送給模型的內容裡。<br>
**Why:** 補記 2026-11-22「只送角色不送姓名」的代價：那時寫「姓名對摘要沒有幫助」，但沒有姓名，模型分不出同一場 meeting 的不同學生。Week 15 倫理檢查用兩位學生的虛構紀錄測了 6 次（Haiku 子代理，不是 app 的呼叫路徑，屬近似證據）：6/6 的摘要都沒讓讀者分得出是兩個人；兩人在同一個目標下時，3 次有 2 次混在一起，一次用同一句話寫兩人的成果，一次把乙「待處理」的待辦寫成「仍在進行中」。紀錄少的學生，功勞容易被算到紀錄多的同學身上。能打開摘要的成員本來就在 Brief 看得到這些姓名，所以不會多揭露任何資料。<br>
**Alternative rejected:** 把姓名送給模型（違反 2026-11-22 的隱私決定，姓名會到外部 API）；送匿名代號如「學生 1」（模型可以分開寫，但教授還是要自己對照是誰，而且模型仍可能寫錯對應）。<br>
**Not done:** 摘要的句子本身仍可能把兩人寫在一起，標籤只讓讀者能回頭對照。prompt 測試套件還沒有「兩位學生、同一目標」的案例，要用有效金鑰跑時再補（測試輸入可沿用這次的 B 版紀錄）。這次沒有改 `SYSTEM_PROMPT`，所以不需要重跑套件。<br>
**Led by:** BrotherHong<br>

## 2026-12-19 — code steward
**What:** AlanCheng1000 is the code steward for 12/19. He reviews the above PR.<br>
**Why:** Volunteered<br>

## 2026-12-20 — 測試環境錯誤解決
**What:** 在README.md提供測試環境錯誤解決。No AI use。<br>
**Why:** 本來在運行backend測試時，會出現```ModuleNotFoundError: No module named 'anthropic.types.beta.beta_managed_agents_session_resource_not_found_deployment_paused_reason_error_object'```錯誤，本修改提供解決方案。<br>
**Alternative rejected:** none<br>
**Led by:** AlanCheng1000<br>

## 2026-12-21 — code steward
**What:** BrotherHong is the code steward for 12/19. He reviews the above PR.<br>
**Why:** Volunteered<br>
