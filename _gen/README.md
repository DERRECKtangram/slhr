# slhrtw.com 網站產生器與每週文章流程

> 開始前也要讀根目錄的 `CLAUDE.md`（兩人分工與共用規範）和 `WORKLOG.md`（工作日誌），做完要在 WORKLOG.md 最上面記一筆。

網站是靜態 HTML，由 `_gen/` 裡的 Python 產生，推上 GitHub `main` 後由 Cloudflare Workers Builds 自動部署（約 1～3 分鐘）。`_gen/` 不會被部署（列在 `.assetsignore`）。

## 重建全站

```
python3 _gen/pages2.py
```

- `_gen/orig/` 是舊版頁面內容的來源，`pages2.py` 會先還原再重建。不要直接改根目錄的 HTML，改 `_gen/` 再重建。
- 文章頁、文章列表卡片、`sitemap.xml` 都由 `_gen/articles/*.json` 自動產生。

## 新增一篇文章

1. 從 `_gen/topics.json` 取第一個 `"status": "todo"` 的題目。
2. 在 `_gen/articles/<slug>.json` 新增一個檔案（格式見下）。
3. 執行 `python3 _gen/pages2.py`，確認輸出 `ok`。
4. 把 topics.json 該題改成 `"status": "done"`，填上 `"published"` 日期與 `"slug"`。
5. commit、push 到 `main`。

### 文章 JSON 格式

| 欄位 | 說明 |
|---|---|
| slug | 英文小寫與連字號，例如 `vietnam-vs-indonesia-workers` |
| date | 發布日期 `YYYY-MM-DD`（台灣時間） |
| title | `<title>`，主關鍵字放最前面，結尾 `｜上力國際`，約 30～45 字 |
| h1 | 文章主標題，含主關鍵字 |
| description | 120～160 字，含主關鍵字與「台中外籍移工仲介上力國際」 |
| og_title / og_description | 社群分享用，較短 |
| crumb | 麵包屑短名 |
| card_tag / card_color | 列表卡片標籤文字（2～3 字）與顏色 `blue` / `green` / `amber` |
| card_text | 列表卡片摘要，一句話 |
| body_html | 文章內文 HTML（不含 h1、日期、FAQ） |
| faq | `[[問題, 答案], ...]` 3～4 題，答案純文字 |
| order | 同一天多篇時的排序，可省略 |

### body_html 寫法（照現有文章）

- 第一段固定：`<div class="callout"><strong>重點整理：</strong>…</div>`
- 段落用 `<h2>`，必要時 `<h3>`、`<ul>`、`<ol>`、`<div class="table-wrap"><table>…</table></div>`
- 一律用「外籍移工」，不用「外勞」（Derreck 2026-12-07 指示，全站含標題與描述都已改）。國籍寫法如「越南外籍移工」；上下文清楚時可簡稱「移工」。
- 內文連到 2～3 個站內相關頁（`/cost`、`/process`、`/countries`、`/care`、`/news/...`）。
- 結尾依序：`<p class="meta">資料來源：…法規細節以勞動部最新公告為準。</p>`、CTA 區塊、延伸閱讀：

```html
<div class="cta-box">
  <h2>（與主題相關的一句問句）</h2>
  <p>（一句說明，提到台中在地或免費評估）</p>
  <div class="btn-row">
    <a class="btn btn-amber" href="/contact">免費諮詢</a>
    <a class="btn btn-ghost" href="https://line.me/ti/p/4NoEgf4THl" target="_blank" rel="noopener noreferrer">加 LINE 找顧問</a>
  </div>
</div>
<h2>延伸閱讀</h2>
<ul><li><a href="/news/...">…</a></li><li><a href="/news/">看全部文章</a></li></ul>
```

## 內容規則（一定要遵守）

- 金額、比率、期限、罰則、日期一律先查勞動部、外國人勞動權益網（fw.wda.gov.tw）、全國法規資料庫或主要媒體的最新資料，查不到就不寫數字。
- 不可捏造上力的客戶數、案例、評鑑等級、見證或任何統計。公司可用的事實只有：台中大肚在地經營 10 年以上、勞動部許可證號 3595、專屬窗口賴姮宇 0975-813-085、服務台中彰化南投苗栗、可安排到廠、依報備收費明細表收費並提供書面報價。
- 不貶低其他仲介，不保證結果（例如「保證核准」「最快幾天」）。
- 涉及修法或草案，寫清楚「審議中」「以最新公告為準」。

## 封面圖

每篇文章都要有封面圖（1200×630），同時用在文章頁頂端、分享預覽與 FB 貼文：

1. 在文章 JSON 加 `"cover": {"kicker": "2～8 字分類", "title": "主標題，可用 <br> 分兩行，每行 ≤ 13 字", "points": ["2～4 個重點，每個 ≤ 12 字"]}`。
2. `python3 _gen/cover.py <slug>` 產生 `img/news/<slug>.png`，再執行 `python3 _gen/pages2.py`。
3. 用 Read 打開圖檔確認文字沒有超出、沒有錯字。

### 封面背景照片（Google Drive「上力人力」資料夾）

封面背景改用使用者提供的照片，**盡量不要重複**：

- 資料夾：https://drive.google.com/drive/folders/1V4F63zxFgTYOFhyNsCt5jOpAfa_75isU （folder id `1V4F63zxFgTYOFhyNsCt5jOpAfa_75isU`）
- 用過的照片記在 `_gen/bg/used.json`：`[{"id": "<Drive 檔案 id>", "title": "<檔名>", "slug": "<文章 slug>", "date": "YYYY-MM-DD"}, ...]`

每篇的做法：
1. 用 Google Drive 工具 `search_files`（query：`parentId = '1V4F63zxFgTYOFhyNsCt5jOpAfa_75isU'`）列出資料夾內的圖片（mimeType 為 image/*；有子資料夾就用 `'<id>' in ancestors`）。
2. 選一張 **id 不在 used.json** 的照片，優先挑和文章主題相關、畫面不要太亮太雜（左側會蓋深藍漸層與白字）的。全部都用過時，選 used.json 裡最久以前用的那張，並在回報中提醒補照片。資料夾是空的或讀不到時，不設 bg（用預設 hero 圖），並在回報中說明。
3. 用 `download_file_content` 下載，把 base64 解碼存成暫存檔，再執行 `python3 _gen/bg/prep.py <暫存檔> <Drive 檔案 id>`（縮成長邊 1600px 的 JPG，存到 `_gen/bg/<id>.jpg`）。
4. 在文章 JSON 的 `cover` 加 `"bg": "_gen/bg/<id>.jpg"`，再跑 `cover.py`，用 Read 看圖：人物或重點不要被白字蓋住、字要清楚。不合適就換一張。
5. 在 `_gen/bg/used.json` 加一筆紀錄，和文章一起 commit。

## FB 貼文（粉專：上力國際人力資源｜台中外勞仲介）

- 粉專網址：https://www.facebook.com/profile.php?id=61596877546088
- 貼文格式：第一行吸睛問句 → 空行 → 3～5 行重點（每行開頭用 ✅ 或 📌）→ 空行 → 「完整說明👉」+ 文章網址 → 空行 → 「台中在地 10 年以上｜專人窗口找得到人」「📞 0975-813-085（賴姮宇）」「LINE：https://line.me/ti/p/4NoEgf4THl」→ 3～5 個 hashtag（#台中外籍移工仲介 #外籍移工 #移工 …）。
- 圖片：該篇封面圖 `https://slhrtw.com/img/news/<slug>.png`（已開放跨站讀取）。
- 上傳方式（內建瀏覽器）：在粉專以粉專身分開啟「建立貼文」→ 點「相片/影片」→ 在頁面用 JS 以 `crossOrigin='anonymous'` 載入封面圖 → canvas → `File` → `DataTransfer` 指定給對話框內的 `input[type=file]` 並觸發 `change` → 換行用 `shift+Return` → 點「發佈」→ 回粉專確認只出現一篇。
