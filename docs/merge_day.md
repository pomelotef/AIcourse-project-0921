# Merge Day: Team Worksheet

**Team:** team02 · LabPulse

> **如實說明：** 我們沒有照學習單的設計，四人同時在場開一次 merge day 會議，steward 也**沒有**在事前把 merge plan 寫進 DECISION.md。CP2 截止前（2026-11-28～29），開著的 PR 是由當時的 code steward BrotherHong 逐一 review，再由不同成員合併。這份學習單依 GitHub 的 PR、review、merge 與 CI 紀錄整理，查不到的寫「無紀錄」。Part 3 的 fresh-clone 測試是在 2026-11-29 整理時實際做的。
>
> 整理日期：2026-11-29。整理者：BrotherHong（用 Claude Code 從 GitHub 紀錄彙整）。時間都是台灣時間。

---

## Part 0 ★ | The steward's merge plan (before the session, ~15 min, the current code steward)

**事前沒有寫合併計畫。** DECISION.md 2026-11-28 的 steward 條目只寫了交接當時開著的 PR：

> BrotherHong is the code steward from 2026-11-28 until merge day. During this period only the steward approves PRs and merges them into main. Open PRs at handoff: #26 (pomelotef, AI summary frontend and promptfoo suite, review required) and #27 (SamTsai0316, notification bell, changes requested, waiting for the author).

**List every open branch and pull request:**（依紀錄整理這段期間所有開著的 PR，「Ready?」欄填的是最後的結果）

| # | Branch / PR | What it does (one line) | Author | Ready? (yes / needs work / close it) | Touches the same files as… |
|---|---|---|---|---|---|
| 1 | #27 `feat/notifications` | 通知鈴鐺 | SamTsai0316 | 已合併 | DECISION.md、styles.css（和多數 PR 重疊） |
| 2 | #28 `docs/steward-brotherhong` | 記錄 BrotherHong 為 steward | BrotherHong | 已合併 | DECISION.md |
| 3 | #29 `fix/ai-summary-thinking` | AI 摘要呼叫模型時關閉 thinking | BrotherHong | 已合併 | DECISION.md |
| 4 | #26 `apply-patch` | AI 摘要前端、prompt 測試套件、prompt card | pomelotef | 已合併 | README.md、styles.css、prompt-log.md |
| 5 | #32 `pomelotef-patch-2` | DECISION.md 補 PR 紀錄 | pomelotef | 已合併 | DECISION.md |
| 6 | #33 `SamTsai0316-patch-5` | DECISION.md 補 steward 紀錄 | SamTsai0316 | 已合併 | DECISION.md |
| 7 | #30 → #34 `alan-cheng-test` | 行事曆 | AlanCheng1000 | #30 關閉，同一分支改開 #34 後合併 | DECISION.md、README.md、styles.css、prompt-log.md |
| 8 | #31 `AlanCheng1000-patch-8` | 新增 PR review log | AlanCheng1000 | 仍開著（尚未 review） | — |

**Merge order** (and why this order: for example "small and independent first", "the shared data model before the features that use it"):

> 事前沒有排定。實際順序見 Part 2，大致是誰先通過 review 就先合併。

**Conflicts we expect** (which files, between which PRs):

> 事前沒有寫。從上表看，幾乎每個 PR 都會在 DECISION.md 的檔尾新增條目，這是最容易發生衝突的地方。

**What "done" means today** (one sentence: what must run end to end?):

> 事前沒有寫。

**PRs we will close without merging, and why:**

> 事前沒有寫。#30 後來由作者自行關閉，同一分支改開 #34。

---

## Part 1 | Agree the plan (5 min)

沒有一起確認計畫的紀錄。下表是實際合併（Driver）與 approve（Reviewer）的人：

| Merge # | Driver | Reviewer on screen |
|---|---|---|
| 1（#27） | pomelotef | pomelotef |
| 2（#28） | AlanCheng1000 | AlanCheng1000 |
| 3（#29） | AlanCheng1000 | AlanCheng1000 |
| 4（#26） | BrotherHong | BrotherHong |
| 5（#32） | BrotherHong | BrotherHong |
| 6（#33） | BrotherHong | pomelotef |
| 7（#34） | BrotherHong | BrotherHong |

四人都有操作合併，但 review 都在 GitHub 上非同步進行，不是在共用螢幕上。#27、#28、#29 的合併者不是當時的 steward；#28、#29 的作者是 steward 本人，依規定不能自己 approve，所以由其他組員 approve 並合併。

---

## Part 2 ★ | Merge one at a time (about 35 min)

每次合併進 main 後，GitHub Actions 都會在 main 上自動跑一次 CI：後端測試、前端 build，以及 E2E。E2E 會啟動前後端，用兩個帳號跑完主要流程。

| # | PR | Conflicts? (where) | How we resolved them | Tests after merge (pass / fail) | App runs on `main`? |
|---|---|---|---|---|---|
| 1 | #27（11-28 16:19） | 紀錄中沒有衝突（分支沒有另外合併 main 的 commit，直接合併） | — | pass（main CI `509188e`） | E2E 通過 |
| 2 | #28（11-29 17:19） | 紀錄中沒有衝突 | — | pass（main CI `82c107f`） | E2E 通過 |
| 3 | #29（11-29 17:51） | 分支落後 main（#27、#28 先合併，三者都改到 DECISION.md） | AlanCheng1000 在 17:22 把 main 併進 #29 分支（`d19074d`），merge commit 中沒有手動解衝突的內容 | pass（main CI `aa32f07`） | E2E 通過 |
| 4 | #26（11-29 19:36） | 分支落後 main（PR 開了 5 天） | 作者在 11-28 把 main 併進分支（`8535610`） | pass（main CI `2300a7c`） | E2E 通過 |
| 5 | #32（11-29 22:20） | 紀錄中沒有衝突（在 GitHub 網頁上直接編輯 DECISION.md） | — | pass（main CI `da450d8`） | E2E 通過 |
| 6 | #33（11-29 22:22） | 紀錄中沒有衝突（在 GitHub 網頁上直接編輯 DECISION.md） | — | pass（main CI `c4ae6e0`） | E2E 通過 |
| 7 | #34（11-29 22:46） | 分支落後 main | 作者把 main 併進分支（`e13dffd`、`b1a5cd7`） | pass（main CI `bcde4bf`） | E2E 通過；合併前 reviewer 也在本機用 demo 資料檢查過行事曆頁 |

合併後是否有人在自己的電腦上、在 main 上手動開 app 確認：無紀錄。

**Review 的內容（有實質留言的部分）：**
- #26：BrotherHong 先 Request changes，提了 3 則行內留言：預期行為還是範本、案例不足 10 個、prompt card 有佔位符。作者修改並補上執行結果後，BrotherHong approve。
- #27：pomelotef 先 Request changes：prompt-log 有佔位符、新增成員的通知測試沒有測到新成員。作者補上測試後，pomelotef approve。
- #30 → #34：BrotherHong 先 Request changes：缺少 AI assistance 段落與 prompt-log 紀錄、DECISION.md 有一句與實際行為不符。作者修改後改開 #34，BrotherHong approve。
- #28、#29：AlanCheng1000 approve，各留一句說明。
- #32：BrotherHong approve，沒有留言。#33：pomelotef approve，留言「ok」。

---

## Part 3 ★ | The fresh-clone test (10 min)

2026-11-29 23:00 左右，把 repo clone 到一個新資料夾（main 最新為 `bcde4bf`，即 #34 合併後），只照 README「本機啟動」與「測試」兩節執行：

| 步驟（照 README） | 結果 |
|---|---|
| `uv sync` | 成功 |
| `uv run python manage.py seed --reset` | 成功，載入示範資料與四個示範帳號 |
| `uv run python -m pytest -q` | 75 passed |
| `uv run python manage.py serve` | 啟動成功，`/api/health` 回 200 |
| `npm install` | 成功 |
| `npm run build` | 成功 |

| | |
|---|---|
| Who did it | BrotherHong（用 Claude Code 執行）。依學習單應由不是 steward 的人來做，這次是 steward 自己做的 |
| Did the README work without help? (yes / partly / no) | yes，所有步驟照 README 執行都成功 |
| What was missing from the README? | 沒有缺少必要步驟。clone 時 Windows 會警告 `.github/PULL_REQUEST_TEMPLATE.md` 與 `.github/pull_request_template.md` 只差大小寫，兩個 template 檔應該刪掉一個 |
| Did the main task work end to end? | 這次只驗證到安裝、測試、後端啟動與前端 build，沒有開瀏覽器實際走一次主要流程。main 上 CI 的兩帳號 Playwright E2E 有通過 |
| Any API key or setup step that only one person knows? | 核心功能不需要金鑰。AI 會前摘要需要 `ANTHROPIC_API_KEY`，README 有說明它是選用的 |

---

## Part 4 ★ | Record the outcome (5 min)

**Add the outcome under the steward's merge plan in `DECISIONS.md`:**

> **Outcome (2026-11-29):** 合併了 #27、#28、#29、#26、#32、#33、#34；#30 由作者自行關閉，同一分支改開 #34。落後 main 的分支（#26、#29、#34）都以合併 main 的方式更新，紀錄中沒有手動解衝突。Fresh-clone 測試由 BrotherHong 執行：安裝、75 個測試、後端啟動與前端 build 全部成功。每次合併後 main 上的 CI（含兩帳號 E2E）都是綠燈，最新的 main 是 `bcde4bf`。留到 CP2 之後處理：#31（PR review log，尚未 review）、重複的 PR template 檔。

**Team check** (honestly, in a line each):

1. What made merging harder than it needed to be? (for example: long-lived branches, big PRs, two people editing the same file)

   > - 沒有事先讀學習單、照流程做：沒有事前的合併計畫，也沒有四人一起合併，所以合併順序是誰先通過 review 誰先合併，紀錄也是事後才補。
   > - 幾乎每個 PR 都在 DECISION.md 檔尾新增條目，分支常落後 main，要先合併 main 才能更新。
   > - 有些 PR 開很久：#26 開了 5 天，期間 main 有很多變動。
   > - 很多合併擠在截止當天：11-29 一天合併了 6 個 PR，其中 4 個在 22:20 之後。
   > - steward 規定沒有完全照做：#27、#28、#29 的合併者不是當時的 steward。

2. One habit we will change for Phase 3:

   > 先閱讀並遵照規定的流程作業。具體來說：steward 在合併前先把合併計畫寫進 DECISION.md；PR 保持小，開了就盡快 review，不要拖到截止前；只有 steward 合併。（「先閱讀並遵照規定的流程作業」是 2026-11-29 整理 CP2 時團隊提出的，後面的具體做法依本學習單的發現整理）

3. Could each of us run the prototype and do the main task without help? If not, who will practise with whom before CP2?

   > 無紀錄（沒有逐一確認）。目前只有 BrotherHong 在 2026-11-29 做過 fresh-clone 測試（見 Part 3）。
