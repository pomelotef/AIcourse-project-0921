# Walking Skeleton: Team Worksheet

**Team:** team02 · LabPulse

> **如實說明：** 我們沒有照學習單的設計，四人同時在場開一次 75 分鐘的會議。我們的做法對應學習單的 **Route 2**：先由 #13 建立能從頭跑到尾的 MVP 骨架，再由其他三人各做一個接在骨架上的「下一個薄切片」，各自開 PR，由非作者在 GitHub 上非同步 review 後合併。這份學習單是事後依 repo 的 PR、review、commit 與 DECISION.md 紀錄整理的。查不到的寫「無紀錄」，不補寫。
>
> 整理日期：2026-11-29。整理者：BrotherHong（用 Claude Code 從 GitHub 紀錄彙整）。

**骨架 PR：** [#13 LabPulse MVP：研究目標、進度、Meeting Brief、教授總覽](https://github.com/pomelotef/AIcourse-project-0921/pull/13)（2026-11-22 合併）
**接在骨架上的切片 PR：** [#18](https://github.com/pomelotef/AIcourse-project-0921/pull/18)、[#19](https://github.com/pomelotef/AIcourse-project-0921/pull/19)、[#26](https://github.com/pomelotef/AIcourse-project-0921/pull/26)、[#27](https://github.com/pomelotef/AIcourse-project-0921/pull/27)、[#29](https://github.com/pomelotef/AIcourse-project-0921/pull/29)、[#34](https://github.com/pomelotef/AIcourse-project-0921/pull/34)

---

## Part 1 ★ | Say what the tool does in one sentence (10 min)

> Our tool helps **[who]** to **[do what]** by **[how, in plain words]**.

四人各自寫下的句子（2026-11-29 23:08–23:09，整理 CP2 時在團隊聊天室各自寫的，不是在骨架開發期間寫的）：

| | Sentence |
|---|---|
| Person A（pomelotef） | 統整會議製作摘要 |
| Person B（AlanCheng1000） | 協助教授學生管理專案進度 |
| Person C（BrotherHong） | 方便教授與學生同步研究進度 |
| Person D（SamTsai0316） | 幫助學生管理研究進度 |
| **Agreed sentence** | 我們的工具幫助**教授與學生**，**同步並管理研究進度**，方法是**把進度、阻礙、待辦與 meeting 決策放在同一份共享紀錄裡，並在開會前整理成摘要**。 |

**Did all four sentences match?** ☐ Yes ☑ Mostly ☐ No

If they did not match, that is a useful finding. Write down the difference you had to settle:

> - 三人寫的是「管理／同步研究進度」，pomelotef 寫的是「統整會議製作摘要」。這反映各自負責的部分：pomelotef 做的是 AI 會前摘要。共識句把「會前摘要」放在方法的最後，因為它建立在共享紀錄之上；核心流程不使用 AI 也能運作。
> - 使用者範圍不同：SamTsai0316 只寫「學生」，其他人寫「教授與學生」。共識句採用「教授與學生」，因為 CP2 要求原型能讓兩個人一起使用，主要流程是學生記錄、教授在 meeting 前查看。

---

## Part 2 ★ | Draw the path and split the work (10 min)

**1. Draw the path (3 min).**

```
[學生發布進度／blocker／待辦] -> [後端 API 檢查權限並寫入 SQLite] -> [Meeting Brief 整理上次會議以來的紀錄] -> [教授在 Meeting 頁看到 Brief、記錄結論與待辦]
```

**2. Check where you are.** *Can we do our main task from start to finish today, on one machine, without faking anything?*

☐ **No (Route 1).**

☑ **Yes (Route 2).** #13 合併後，骨架已經能從頭跑到尾：學生記錄進度，教授在 Meeting Brief 看到並記錄結論與待辦。#13 的 CI 含兩帳號 Playwright E2E，驗證這個流程，沒有假造的步驟。

**Trace it：** 沒有在會議中逐塊口頭解釋的紀錄。最接近的紀錄是 steward SamTsai0316 對 #13 的 review：他讀了目標與權限的程式（`goals.py`），找出兩個只有讀懂程式才看得出的權限漏洞，附上重現步驟與修改建議（見 Part 4）。

**Our goal for today** (one example, going in as ____, coming out as ____; or, Route 2: the slice we chose):

> 依學習單建議的三種切片，對照我們實際選擇的：
>
> | 學習單建議的切片 | 我們的對應 | 負責 |
> |---|---|---|
> | 1. 路徑上還是假造或寫死的部分 | 示範資料是虛構的，這是刻意的設計（畫面標示「【示範資料】」），沒有列為切片 | — |
> | 2. **第二個人**：讓兩個人能一起使用 | 骨架原本要重新整理頁面才看得到對方的修改。**即時同步**讓教授與學生同時開著頁面時，能直接看到對方的更新；**通知鈴鐺**讓對方知道有需要處理的事 | SamTsai0316 |
> | 3. **AI 呼叫的失敗處理**，附假模型測試 | **AI 會前摘要**：模型回覆不合格時附上問題清單重試一次，仍失敗就退回原本的 Brief，並用假模型測試這些行為；之後加上真模型的 prompt 測試套件 | pomelotef（BrotherHong 修正模型呼叫） |
> | 延伸 | **行事曆**：用骨架既有的待辦期限與 meeting 時間，跨專案排成月曆 | AlanCheng1000 |

**3. Split the building (with the hand-offs agreed).**

介面是每個切片和骨架之間實際接起來的地方，依程式碼確認。

| Person or pair | Building task | Receives | Returns | Branch name |
|---|---|---|---|---|
| BrotherHong | 骨架本身（#13）；AI 摘要的模型呼叫修正（#29） | 使用者在畫面上的輸入 | REST API 與頁面；`meeting_brief()` 的紀錄、`events.record()` 的時間軸事件 | `feat/mvp-core`（#13）、`fix/ai-summary-thinking`（#29） |
| pomelotef | AI 會前摘要：prompt、validator、重試與退回（`backend/app/ai/`），前端摘要卡片（`AiSummary.tsx`），prompt 測試套件與 prompt card | `meeting_brief()` 已公開的紀錄（轉成 P／B／A／D 編號，只送角色不送姓名） | `{status, summary, points[]}`，每個重點都附依據的紀錄 ID；失敗時回 `unavailable` | `feature/ai-summary-backend`（#18）、`apply-patch`（#26） |
| SamTsai0316 | 即時同步（`live.py`、`live.tsx`）、通知鈴鐺與通知規則（`notify.py`、`NotificationBell.tsx`） | ORM 的寫入事件與 `events.record()` 的時間軸事件 | 「專案 N 有變動」的 SSE 訊息（前端據此重新抓資料）；依規則產生給相關成員的通知 | `feat/live-sync`（#19）、`feat/notifications`（#27） |
| AlanCheng1000 | 行事曆：`GET /api/me/calendar`（`routers/calendar.py`）與月曆頁（`Calendar.tsx`） | 待辦的 `due_date`、meeting 的 `occurred_at`、使用者所屬的專案 | 指定日期範圍內的待辦與 meeting（meeting 依台北日期分組） | `alan-cheng-test`（#30 → #34） |

**Route 2 only: boxes only their author could explain** (these become a pairing or review task after today):

> 骨架約 1 萬行，全部由 BrotherHong 一人提交。除了 steward review 過的權限部分（`goals.py`），其他區塊沒有由非作者解釋的紀錄。

**Things we are leaving out on purpose today:**

> 依 DECISION.md：實驗版本比較延後；不做 Workspace 層；可見範圍只有「專案共享」與「作者私人」兩種；AI 摘要不存進資料庫、按下按鈕才產生；通知不寄 Email。

---

## Part 3 ★ | Build your piece, then connect them together (30 min)

**3a. Build (20 min, separately).** 每人在自己的分支實作切片（分支見 Part 2 的表格）。

**3b. Connect (10 min, together, one shared screen).** 沒有在共用螢幕上逐塊接起來的紀錄。每個切片都是開 PR、由非作者在 GitHub 上 review 後合併進 main。下表 Explained by 填的是 review 該 PR 的非作者，最後一欄填的是紀錄中 review 指出、合併前修正的問題。

| Piece | Built by | Explained by | Connected? (yes / with a fix / not yet) | What we had to fix at the connection |
|---|---|---|---|---|
| 骨架（#13） | BrotherHong | SamTsai0316 | with a fix（2026-11-22） | 共享目標改私人時會隱藏他人的連結；學生可以搶走別人的目標。兩次 Request changes 後修正並補測試 |
| AI 摘要後端（#18） | pomelotef | SamTsai0316（approve，沒有留言） | yes（2026-11-23） | 無紀錄 |
| 即時同步（#19） | SamTsai0316 | pomelotef | with a fix（2026-11-24） | 即時更新時私人連結與草稿要維持私人；資料被刪除或變私人（404）時丟掉舊資料（commit `534a9ac`） |
| 通知鈴鐺（#27） | SamTsai0316 | pomelotef | with a fix（2026-11-28） | 新增成員的通知測試沒有測到新成員；補上 blocker_opened 的測試 |
| AI 摘要前端與測試套件（#26） | pomelotef | BrotherHong | with a fix（2026-11-29） | 測試案例的預期行為還是範本、案例不足 10 個、prompt card 有佔位符；修正後實際執行並完成一次修正循環（27/30 → 33/33） |
| AI 摘要模型呼叫修正（#29） | BrotherHong | AlanCheng1000 | yes（2026-11-29） | 接上真模型後才發現：模型預設 thinking 會用光 tokens，摘要永遠失敗；改為關閉 thinking 並補測試 |
| 行事曆（#34） | AlanCheng1000 | BrotherHong | with a fix（2026-11-29） | 缺少 AI assistance 段落與 prompt log 紀錄；DECISION.md 有一句與實際行為不符 |

**Where did it first run end to end?** (a time, or "not yet")

> 骨架：#13 於 2026-11-20 開 PR 時，PR 描述記錄本機 pytest 25 passed、前端 build 成功，CI 含兩帳號 E2E。全部切片接上後：2026-11-29 #34 合併後，main 上 CI 的後端測試、前端 build、兩帳號 E2E 都通過；同日從新資料夾重新 clone，只照 README 執行，75 個後端測試全部通過、前端 build 成功。

**What did we fake or stub?** (it is fine to fake things; write them down so you do not forget)

> - 示範資料全部虛構（`manage.py seed --reset`），畫面與 README 都有標示。
> - CI 與自動測試裡的 AI 摘要用假模型，不需要金鑰。真模型只在 prompt 測試套件中手動執行。
> - 沒有金鑰時 AI 摘要預設關閉，其他功能照常運作。

---

## Part 4 ★ | Open the pull request together (15 min)

| | |
|---|---|
| Link to the merged PR | https://github.com/pomelotef/AIcourse-project-0921/pull/13 （骨架，2026-11-20 開，2026-11-22 合併）。各切片 PR 見 Part 3 的表格 |
| Steward who reviewed | SamTsai0316（DECISION.md：「SamTsai0316 is the code steward for this PR#13」） |
| Steward's comment (copy it here) | 第一次 review（Request changes，2026-11-20）：「共享目標改成私人時，其他成員加在目標上的連結會一起被隱藏：他們之後打不開目標，也刪不掉自己的連結。」附重現步驟與 4 則 suggestion。第二次 review（Request changes）：「學生只要是目標建立者，就能把教授指派給其他學生的目標改成『未指派』或改回自己。」 |
| How the author answered | 作者修改 `goals.py` 並補上權限測試（例如 `test_student_cannot_take_goal_from_another_student`），steward 於 2026-11-22 approve，並由 SamTsai0316 合併。 |

這些 review 都是在 GitHub 上非同步進行，不是四人一起在螢幕上看。

**Add one line to `DECISIONS.md`** about the biggest choice you made today (for example, what you cut, what you faked, or a hand-off format you agreed):

> 對應的 DECISION.md 條目：
> - 骨架：2026-11-20 的「MVP 技術選型」、「不做 Workspace 層」、「可見範圍只有兩種」、「實驗版本比較延後」，以及 #13 的 steward 紀錄。
> - AI 摘要：2026-11-22 的五條 AI 決策（只讀 Brief 已公開的紀錄、預設關閉、程式檢查回覆並退回、按下按鈕才產生、兩層測試），以及 2026-11-28「呼叫模型時關閉 thinking」。
> - 通知：2026-11-26「通知鈴鐺：沿用時間軸事件，同一件事只留一則通知」。
> - 行事曆：2026-11-29「行事曆：頂層分頁，成員與學生看到相同範圍」。

---

## Part 5 | Team check (5 min)

1. **What worked well in how we worked together today?**

   > 骨架先合併，之後每個切片都只需要接上骨架既有的介面（`meeting_brief()`、`events.record()`、待辦與 meeting 的欄位），所以三個切片可以平行開發。review 大多很具體：附重現步驟、指出沒測到的情況，幾個權限與隱私問題都在合併前修掉。

2. **What was hard or awkward?** (for example: one person doing most of the typing, long silences, disagreeing about direction, tool problems)

   > 骨架約 1 萬行由一人完成，其他成員一開始對核心程式不熟。沒有開四人會議，review 都是非同步的，有些 PR 等很久才合併（#26 開了 5 天）。AI 摘要的真模型問題，要到實際接上模型才發現（#29）。

3. **Who had the least chance to contribute, and what would help next time?** (Route 2: was there a box only one person could explain? What will we do about it?)

   > 骨架階段 pomelotef 與 AlanCheng1000 沒有參與實作；AlanCheng1000 的程式切片（行事曆）也到 CP2 截止當天才合併。骨架只有作者能完整解釋。下次在骨架完成後，就先安排每個人讀一塊骨架程式並向其他人說明，切片也要更早開始。

4. **What is the one thing we will do differently in the next team session** (merge day)?

   > 先閱讀並遵照規定的流程作業。這次沒有照學習單開四人會議，merge day 也沒有在事前寫合併計畫，很多紀錄都是事後補的。（2026-11-29 整理 CP2 時由團隊提出）

5. **Blockers we found** (technical or otherwise) and who will follow up:

   > Windows 智慧型應用程式控制會擋下 SQLAlchemy 的 C 擴充，改用純 Python 實作（DECISION.md 2026-11-20）；Haiku 5.5 預設 thinking 讓 AI 摘要失敗，由 BrotherHong 修正（#29）。
