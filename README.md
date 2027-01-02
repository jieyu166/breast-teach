# breast-teach

乳房醫學教學網的產生器。讀取課程資料夾裡 lecture2notes 產生的 JSON，建出靜態網站：首頁（依系列與年份列課程、可搜尋題綱）、課程頁、各堂課的頁面（教學版、速讀、練題、課程題綱），時間碼連回原始課程的播放頁。另有教科書書架，每一章是一頁教學版。

這個 repo 只放產生器與課程清單。課程內容在建置時才從課程資料夾讀取並寫到輸出資料夾，不會進版本庫。

## 建置

需要 Python 3.9 以上，不需安裝其他套件。

從 NAS 資料夾建到 NAS 上的網站路徑：

```bash
python build.py --source "\\jieyu-nas\web\courses\Breast" --out "\\jieyu-nas\web\BreastTeach"
```

也可以從網址讀（各堂課清單取自該資料夾的 lecture2notes 總覽頁）：

```bash
python build.py --source https://jieyu166.synology.me/courses/Breast --out dist
```

## 新增課程

先讓產生器列出課程根目錄下所有含 lecture2notes JSON 的資料夾（需用資料夾路徑，網址無法瀏覽）：

```bash
python build.py --source "\\jieyu-nas\web\courses\Breast" --list
```

較早版本的 lecture2notes 筆記（標題欄位是 `video_title`、沒有 `duration_sec`）也讀得到：標題取 `video_title`，長度取最後一段的結束時間。這類筆記沒有每段自測題，課程頁不會有「練題」分頁。

它會標出每個資料夾是否已登記、有幾堂、幾堂已有播放頁，並印出未登記資料夾的 `courses.json` 項目。把 `series` 填好後貼進 `courses.json` 的 `courses`，再重建。

名稱以 `_` 開頭的資料夾（例如備份用的 `_backup_…`）和它底下的內容不會列出。筆記旁邊的報告檔（`segments` 記的是段數而不是段落）也不算一堂課。

| 欄位 | 說明 |
| --- | --- |
| `id` | 網址用的代號，例如 `2026-br1` |
| `series` | 系列名稱，首頁依此分區（例如「乳疑陽課程」「乳房醫學新知」） |
| `year` | 年份，同系列內由新到舊排 |
| `kind` | 只有書要填，值為 `book`（見「教科書書架」） |
| `title` | 課程名稱 |
| `path` | 課程資料夾相對於 `--source` 的路徑，例如 `2026/Br1` |

`media_base` 是網站上連到影片、講義、投影片圖與播放頁的根路徑（預設 `/courses/Breast`，與網站放在同一台 NAS）；建置時可用 `--media-base` 覆寫。

資料夾裡還沒有播放頁（`<檔名>.viewer.html`）的課，時間碼會改連到影片檔；兩者都沒有就不顯示連結。

## 單堂課頁面

每堂課最多有五個分頁：

- **教學版**：重新編排過的講義（先想一題、一句話、對照表、步驟、容易錯的地方、投影片）。有教學版檔案時才出現，並排在最前面。
- **速讀**：幾行關鍵重點。
- **練題**：一題一卡，看答案後標記「會了」或「再看一次」；標記存在瀏覽器裡，首頁的「待複習」會列出還要再看的課。
- **跨年比較**：同一個主題在不同年份各有一堂課時，列出只有某一年有講的內容、兩年說法不同的地方，每一條連回各自的課程。有比較檔時才出現，兩堂課的頁面都會有。
- **課程題綱**：lecture2notes 的原始整理，逐段附時間碼與投影片。

## 教學版檔案

教學版是每堂課另外寫的一個檔案 `<檔名>.teach.json`，放在課程資料夾裡、該堂課的 JSON 旁邊；也可以集中放在別處，建置時用 `--teach <資料夾>` 指定（資料夾結構與課程根目錄相同）。內容來自課程，不放進這個 repo。

```json
{
  "hook": {"q": "先想一題", "a": "答案，可用 **粗體**", "t": 887},
  "one_liner": "一句話講完這堂課",
  "quick": ["速讀重點一", "速讀重點二"],
  "sections": [
    {
      "title": "小節標題",
      "t": 493,
      "lead": "這一節的一句話",
      "blocks": [
        {"type": "p", "text": "一段說明"},
        {"type": "list", "items": ["條列"]},
        {"type": "steps", "items": ["步驟一", "步驟二"]},
        {"type": "table", "head": ["情境", "做法"], "rows": [["cN0", "SLNB"]], "note": "表下註記"},
        {"type": "callout", "kind": "pitfall", "text": "容易錯的地方"}
      ],
      "frame": "frames/某張投影片.png",
      "caption": "圖說"
    }
  ],
  "quiz": [{"q": "題目", "a": "答案", "t": 84}],
  "source_note": "頁尾的來源說明"
}
```

怎麼寫見 [教學版寫作規格](docs/teach-authoring.md)；寫完用 `python check_teach.py <檔案> --lecture <課程 JSON>` 檢查格式。

`t` 是影片秒數，會變成連回播放頁的時間碼；`callout` 的 `kind` 可為 `pitfall`、`tip`、`note`；`frame` 是相對於課程資料夾的投影片圖路徑。除了 `sections` 之外的欄位都可省略；沒有 `quiz` 時，練題用 lecture2notes 每段的自測題。

## 教科書書架

一本書是 `courses.json` 裡 `kind` 為 `book` 的一筆；它沒有影片，也沒有 lecture2notes 的 JSON。書的資料夾裡每一個有 `title` 的 `<檔名>.teach.json` 就是一章，依檔名排序，頁面只有教學版、速讀、練題三個分頁。

```json
{"id": "requisites-3e", "series": "教科書", "kind": "book",
 "title": "書名（版次）", "about": "顯示在書的目錄頁的一句說明", "path": "books/Requisites"}
```

- 書不用填 `year`。資料夾裡還沒有任何一章時，這本書不會出現在網站上。
- 章節檔多了 `title`、`source` 與指回原書位置的 `ref`，沒有 `t`、`frame`、`caption`；寫法見 [教學版寫作規格](docs/teach-authoring.md) 第五節，格式檢查用 `python check_teach.py <檔案> --chapter`。
- 期刊文獻用同一套做法：`kind` 填 `papers`，資料夾裡每個檔是一篇的導讀頁，檔名以年份開頭，新的排前面；`ref` 寫「原文〈小節標題〉」或「原文 Figure 3」。
- 從網址建置時無法列出資料夾內容，章節檔要用 `--teach <資料夾>` 提供。
- 各章是依讀書筆記改寫的教學版，不是原書的翻譯，也不放原書的圖表；章節檔和課程的教學版一樣放在 NAS，不進這個 repo。

## 測試

```bash
python -m unittest discover -s tests
```

## 跨年比較

替較新的那堂課寫一個 `<檔名>.diff.json`，和教學版放在同一個地方（課程資料夾裡，或 `--teach` 指定的資料夾）。檔案裡用 `against` 指出較舊那堂課所在的課程 `id` 與檔名；兩門課都要登記在 `courses.json`。

怎麼寫見 [跨年比較寫作規格](docs/diff-authoring.md)；格式檢查：

```bash
python check_teach.py 新課.diff.json --lecture 新課.json --against 舊課.json
```
