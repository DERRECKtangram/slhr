# 工作日誌（兩邊 AI 共用）

規則見 `CLAUDE.md`。每次修改網站都在「紀錄」**最上面**加一筆，最新的在前面。開工前先讀最上面 10 筆。

格式：

```
### YYYY-MM-DD｜誰（賴姮宇 / Derreck 定期任務 / Derreck）
- 做了什麼：一兩句，含文章網址或頁面
- 待確認：需要人工再確認的數字或法規（沒有就寫「無」）
- 交代：要另一邊知道或接手的事（沒有就寫「無」）
```

## 待辦與共同決定

（長期有效的決定或待辦放這裡，完成或失效就刪掉）

- 2026-12-07 決定：全站用「外籍移工」取代「外勞」（Derreck 指示）。
- 2026-12-07 決定：每週一 10:17 由 Derreck 帳號的 Claude 定期任務寫文章並發 FB；賴姮宇為網站主要管理者，Derreck 為技術支援。
- 待辦：Google Drive「上力人力」資料夾目前讀不到照片，補照片後每週封面會自動使用，用過的記在 `_gen/bg/used.json`。
- 待辦：FB 粉專名稱仍是「台中外勞仲介」，要在 FB 粉專設定手動改。
- 待辦：FB 粉專的營業時間、成立日期待補。
- 待辦：越南與印尼那篇文章的 2 個數字要人工確認：移工零付費修法是否已通過（文中寫推動中），2027 齋戒月日期為預估。

## 紀錄

### 2026-12-17｜Derreck（Claude Code 雲端）
- 做了什麼：新增 `.github/workflows/claude.yml`（Claude GitHub Action）。客服小幫手工單按「交給 Claude」會在本倉庫開 Issue，Claude 修改後開 PR；網站內容沒動。
- 待確認：倉庫要有 `CLAUDE_CODE_OAUTH_TOKEN` Actions secret 才會動作
- 交代：無

### 2026-12-14｜Derreck 定期任務
- 做了什麼：新增文章 https://slhrtw.com/news/mid-level-technical-workers （中階技術人力是什麼？2026 改名外國技術人力，資格與薪資門檻），封面 https://slhrtw.com/img/news/mid-level-technical-workers.png ；就業安定費文章的延伸閱讀加上新文章連結。Drive「上力人力」資料夾仍讀不到照片，封面用預設背景。
- 待確認：轉任「滿 6 年」的連續／累計細節與中途出國規定，文中寫概括並請雇主核對；薪資門檻依勞動部問答集（2026-04-29 版）與聯合報，以最新公告為準。
- 交代：下週題目「2027 外籍移工薪水怎麼算？基本工資、加班費與可扣項目」（需查 2027 基本工資公告）。
- FB：未發佈。粉專已登入、以粉專身分開啟建立貼文，但封面圖上傳連續 3 次被 FB 回「無法上傳相片」（暫時性錯誤 1366043），為避免發出沒有圖的貼文先不發。請手動發文：文案在本次定期任務回報裡，圖片用 https://slhrtw.com/img/news/mid-level-technical-workers.png 。若之後仍上傳失敗，要調整 README 的上傳方法（FB 已改成全頁「建立貼文」頁面）。

### 2026-12-12｜Derreck
- 做了什麼：補齊 FB 粉專資料：服務區域（臺中市、彰化市、南投市、苗栗市）、5 項服務（名額評估、申請引進、遞補與承接、外國技術人力留用、在台管理）、憑證（勞動部許可證號 3595，連到勞動力發展署查詢系統）。「傳送訊息」按鈕原本就有。
- 待確認：營業時間、成立日期還沒填，需提供正確資料。
- 交代：無

### 2026-12-09｜Derreck（Claude Code 雲端）
- 做了什麼：後台 admin.slhrtw.com 加手機主畫面圖示（`img/admin-touch-icon.png`，藍底長條圖＋「上力」），`admin/worker.js` 只在頁首加圖示連結；官網前台內容沒動。
- 待確認：無
- 交代：無

### 2026-12-08｜Derreck（Claude Code 雲端）
- 做了什麼：合併 PR #1（後台問題回報），讓倉庫的 `admin/worker.js` 和線上 slhr-admin 一致；網站前台沒動。
- 待確認：非 main 分支的 Cloudflare 預覽建置會失敗（`wrangler preview` 要求 `wrangler.jsonc` 加 `previews` 區塊），與內容無關，正式部署正常。
- 交代：無

### 2026-12-08｜Derreck
- 做了什麼：後台 admin.slhrtw.com 右上角加「問題回報」連結（匯準客服工單系統，support.huz-tech.com），可描述問題、截圖標示後送出；後台 CSP 放行 support.huz-tech.com 與 cdn.jsdelivr.net，style-src 加 'unsafe-inline'（回報視窗需要）。只改 `admin/worker.js`，官網前台沒動。
- 待確認：無
- 交代：後台若有問題，按右上角「問題回報」就會送到 Derreck 的工單系統。

### 2026-12-07｜Derreck
- 做了什麼：建立這份工作日誌與 `CLAUDE.md` 共用規範；賴姮宇的 GitHub 帳號為 ivy833，由 Derreck 在倉庫設定頁邀請加入。
- 待確認：無
- 交代：賴姮宇的 AI 開工前請先讀 `CLAUDE.md`、本檔、`_gen/README.md`。

### 2026-12-07｜Derreck
- 做了什麼：全站「外勞」改為「外籍移工」，含標題、描述、4 篇文章、封面圖與題目清單。
- 待確認：一兩個月後在 Google Search Console 看搜尋流量是否下滑。
- 交代：FB 粉專名稱與 12/07 那則 FB 貼文仍是舊用詞，需手動處理。

### 2026-12-07｜Derreck
- 做了什麼：封面圖可用 Drive「上力人力」資料夾照片當背景（`cover.bg`），用過的照片記在 `_gen/bg/used.json`。
- 待確認：無
- 交代：無

### 2026-12-07｜Derreck 定期任務
- 做了什麼：新增文章 https://slhrtw.com/news/vietnam-vs-indonesia-workers ，FB 已發佈。
- 待確認：移工零付費修法狀態；2027 齋戒月日期（預估）。
- 交代：下週題目「中階技術人力是什麼？2026 改名外國技術人力」。

### 2026-12-05 以前
- 網站改版、新增產業別、來源國、費用與法規頁；文章產生器、封面圖產生器、題目清單；瀏覽紀錄與後台；FB 粉專連結；3 篇雇主指南。詳見 `git log`。
