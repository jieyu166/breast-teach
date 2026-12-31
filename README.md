# breast-teach

乳房醫學教學網的產生器。讀取課程資料夾裡 lecture2notes 產生的 JSON，建出靜態網站：首頁（依系列與年份列課程、可搜尋題綱）、課程頁、各堂課的介紹頁（先想一題、重點速讀、段落題綱、自測題），時間碼連回原始課程的播放頁。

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

在 `courses.json` 的 `courses` 加一筆：

| 欄位 | 說明 |
| --- | --- |
| `id` | 網址用的代號，例如 `2026-br1` |
| `series` | 系列名稱，首頁依此分區（例如「乳疑陽課程」「乳房醫學新知」） |
| `year` | 年份，同系列內由新到舊排 |
| `title` | 課程名稱 |
| `path` | 課程資料夾相對於 `--source` 的路徑，例如 `2026/Br1` |

`media_base` 是網站上連到影片、講義與播放頁的根路徑（預設 `/courses/Breast`，與網站放在同一台 NAS）。

資料夾裡還沒有播放頁（`<檔名>.viewer.html`）的課，時間碼會改連到影片檔；兩者都沒有就不顯示連結。

## 測試

```bash
python -m unittest discover -s tests
```
