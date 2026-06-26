---
name: video-to-html-tutorial
description: >
  將 YouTube 影片（簡報/演講/workshop 類型）轉成「圖文並茂的 HTML 教學檔」：
  下載影片與字幕、感知雜湊偵測投影片切換、AI 親自目視挑選關鍵截圖、
  依逐字稿撰寫繁中教學文章（編輯期刊風、含 🔰 新手補充框、思考題、名詞表），
  最後把截圖 base64 內嵌成單一自包含 HTML，截圖與章節時間戳可點回 YouTube 對應秒數。
  當使用者提供 YouTube 連結並提到「做成 HTML 教學」、「圖文教學檔」、「教學網頁」、
  「影片整理成教材」、「文字搭配影片畫面」、「影片轉 HTML」時，請使用此 Skill。
  即使使用者只是貼連結說「幫我把這個影片做成可以讀的教材」或「整理成一頁網頁」也應觸發。
  不適用於：要 PDF 講義（用 video-to-pdf）、只要純文字筆記（用 reading-notes）、
  無投影片的 vlog/音樂影片。
---

# Video to HTML Tutorial — 影片圖文教學檔產生器

把演講/workshop 影片變成一份**單檔 HTML 學習教材**：文字依逐字稿重新撰寫成繁中文章，
搭配從影片中挑出的關鍵畫面截圖，並為非工程背景讀者就地補上「🔰 新手補充」框。
成品可離線開啟、可列印、可直接分享；每張截圖與章節時間戳都連回 YouTube 對應秒數。

> 與 `video-to-pdf` 的差異：那個產出 PDF（每張投影片一頁、字幕原文照貼）；
> 本 skill 產出 HTML，且**文字是重寫過的教學文章**（修正 ASR 錯誤、補充說明、加新手框），
> 截圖是**目視篩選**過的（只留乾淨、有資訊量的畫面）。

## 系統需求（Windows 已驗證）

- `yt-dlp`（過舊會抓不到格式 → `winget upgrade yt-dlp`）
- `ffmpeg` 在 PATH 上
- Python 3 + venv，套件：`pillow`、`imagehash`

## 工作目錄

在使用者目前的工作目錄下建立專案資料夾（用影片主題命名，如 `managed-agent-tutorial/`）：

```
<workdir>/
├── video.mp4            ← 步驟 1
├── video.en.srt         ← 步驟 1（語言碼依影片而定）
├── frames/              ← 步驟 2（中間產物）
├── slides/              ← 步驟 2：每段一張代表截圖 slide_NNN.jpg
├── slides.json          ← 步驟 2：時間段 + 分組字幕
├── segments.txt         ← 步驟 2：人類可讀的段落總表
├── tutorial_template.html  ← 步驟 5（圖片用相對路徑）
└── <影片標題>_教學.html  ← 步驟 6：最終單檔成品
```

## 執行步驟

### 步驟 0：確認影片資訊

```powershell
yt-dlp --skip-download --print "%(title)s | %(duration_string)s | %(channel)s" "<URL>"
yt-dlp --list-subs --skip-download "<URL>"   # 看有哪些字幕語言
```

判斷：是否為簡報/演講型影片（不是就提醒使用者本 skill 不適用）；
選字幕語言（優先：人工字幕 > 原文自動字幕；中文影片選 zh-TW/zh）。
若 yt-dlp 報「version older than 90 days」或大量格式錯誤，先 `winget upgrade yt-dlp`。

### 步驟 1：下載字幕與影片

```powershell
# 字幕（自動字幕用 --write-auto-subs；人工字幕用 --write-subs）
yt-dlp --no-update --skip-download --write-auto-subs --sub-langs "en" `
  --convert-subs srt -o "video" "<URL>"

# 影片：截圖用，720p 視訊軌即可（不必抓音訊），長片建議 run_in_background
yt-dlp --no-update -f "bv*[height<=720][ext=mp4]/bv*[height<=720]/b[height<=720]" `
  -o "video.%(ext)s" "<URL>"
```

### 步驟 2：投影片偵測＋字幕分組

建 venv（或重用既有的）並執行本 skill 附帶的腳本：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --quiet pillow imagehash
.\.venv\Scripts\python.exe "<skill路徑>\scripts\extract_slides.py" <workdir>
```

原理：每 2 秒抽一幀 → 感知雜湊（裁掉底部 20% 字幕區）偵測畫面切換 →
每段存一張穩定代表幀到 `slides/` → SRT 去重（YouTube 自動字幕的滾動重複行）→
字幕依時間段分組進 `slides.json`。

參數調整：段落太碎（demo 畫面狂切）→ `--threshold 14`；漏切換 → `--threshold 7`。

### 步驟 3：讀段落總表，規劃章節

用 Read 讀 `segments.txt`（每段的時間、長度、字幕字數與開頭）。
依此把影片切成 **8–12 個教學章節**（開場/概念/實作步驟/demo/總結…）。
零字數的開頭段通常是片頭音樂，可忽略。

### 步驟 4：目視挑選截圖（關鍵步驟，不可跳過）

**親自用 Read 看圖**——這是本 skill 與全自動工具的差別。
從各章節時間段挑候選 `slides/slide_NNN.jpg`，每批 8–10 張平行 Read，依此標準篩選：

- ✅ 全螢幕投影片畫面（乾淨、文字清晰）
- ✅ 全螢幕 demo 畫面（IDE、瀏覽器、終端機——能看清內容）
- ❌ 講台遠景（投影片太小看不清）——僅在該投影片無全螢幕版時才用
- ❌ 轉場中、重複、純講者畫面

同一張投影片常先出現「講台遠景版」再出現「全螢幕版」，挑全螢幕那張。
目標 15–25 張，每張都有獨立資訊量。順便記下每張圖上的關鍵內容（標題、數字、程式碼），
寫 figcaption 時要用。

#### ⚠️ 逐步展開投影片（Progressive Reveal）的兩種情況

演講者常用動畫逐步顯示內容（先出標題，再逐條出現）。scene detector 會把每一步都切成獨立 segment，導致你挑到「只有標題、內容還沒出現」的幀。

**情況 A：完整版出現在同一 segment 的末尾**
`extract_slides.py` 已改為選取每 segment **末尾**的幀（非開頭），自動捕捉到完整狀態。✅ 不需額外處理。

**情況 B：每一步 reveal 各自是獨立 segment（更常見）**
需人工修正。判斷方式：該章節有多個相似編號的 slide，且第一張只有標題或少量內容。

**修正流程**：
1. 查 slides.json 確認哪個 segment 含目標時間：
   ```python
   # find_segments.py
   import json
   data = json.loads(open('slides.json', encoding='utf-8').read())
   for i, s in enumerate(data):
       if START_S <= s['start'] <= END_S:
           print(f"slide_{i+1:03d}: {s['start']:.0f}s-{s['end']:.0f}s  {s['text'][:70]}")
   ```
2. 用 ffmpeg 抓精確幀（秒數由使用者或目視確認）：
   ```powershell
   ffmpeg -ss {秒數} -i video.mp4 -vframes 1 -q:v 2 slides/slide_custom_{秒數}.jpg -y 2>$null
   ```
3. Read 確認畫面正確後，在 `tutorial_template.html` 把舊 slide 路徑換成新檔名，`?t=` 也同步更新。
4. 重新跑步驟 6（build_html.py）並推送。

**最佳實踐**：HTML 初版完成後，讓使用者瀏覽一遍，針對看起來不完整的截圖指出更好的時間點（格式：「XX分YY秒」），再用上述流程逐張修正。

### 步驟 5：讀逐字稿、撰寫教學 HTML

1. 寫個小腳本把 `slides.json` 各段全文 dump 成 UTF-8 檔再 Read
   （**不要**用 PowerShell `>` 重導向——會變 UTF-16；在 Python 裡 `write_text(encoding="utf-8")`）。
2. **讀完整逐字稿再動筆**——教學內容的準確性來自全文，不是段落預覽。
3. 依 `references/design-spec.md` 撰寫 `tutorial_template.html`：
   - 骨架、CSS、元件全部照 design-spec（裡面有完整可複製的 skeleton）
   - 章節時間戳 `.ts` 與截圖 `<a>` 都連到 `https://youtu.be/{id}?t={秒}`
   - 圖片先用相對路徑 `src="slides/slide_NNN.jpg"`（步驟 6 才內嵌）
   - **🔰 新手補充框 8–15 個**：規範見 design-spec「新手補充框規範」一節。
     這是本 skill 的招牌——術語出現的當下就地白話解釋，生活化類比、可跳過、不打斷主線
   - 修正 ASR 錯誤（品牌名、同音詞）再寫入
   - 收尾三件套：思考題 `.think`、名詞速查表 `.glossary`、footer 出處聲明

### 步驟 6：打包成單檔

```powershell
.\.venv\Scripts\python.exe -X utf8 "<skill路徑>\scripts\build_html.py" `
  tutorial_template.html "<影片標題>_教學.html"
```

`-X utf8` 必加（輸出檔名含中文時，cp1252 終端機的 print 會炸）。
打包後用 Grep 確認 `data:image/jpeg;base64` 出現次數 = 截圖張數，
且無殘留 `src="slides/`。

### 步驟 7：回報

告訴使用者：
1. 最終 HTML 路徑與大小（一般 2–5 MB）
2. 章節數、截圖張數、新手框數量
3. 中間產物保留在 workdir，可要求調整選圖或文字後重建（只需改 template 再跑步驟 6）

### 步驟 8（可選）：推送到 GitHub Pages 分享

```powershell
cd <workdir>
git init; git checkout -b main
git config user.email "urdreamliu@gmail.com"; git config user.name "EugeneinTW"
Copy-Item "<影片標題>_教學.html" "index.html"
git add index.html
git commit -m "feat: add tutorial HTML"
gh repo create <repo-name> --public --source . --remote origin --push
# 啟用 GitHub Pages
gh api repos/EugeneinTW/<repo-name>/pages --method POST `
  -H "Accept: application/vnd.github+json" `
  -f "source[branch]=main" -f "source[path]=/"
```

Pages 啟用後約 1–2 分鐘可從 `https://eugeneintw.github.io/<repo-name>/` 存取。
後續修改只需重建 index.html 再 `git add index.html && git commit && git push`。

## 踩坑對照表（Windows 實戰紀錄）

| 症狀 | 原因 | 解法 |
|------|------|------|
| yt-dlp 大量 HTTP 400 / n challenge failed | 版本過舊 | `winget upgrade yt-dlp` |
| `python -c "<多行>"` 報 ScriptBlock 錯 | PowerShell 不吃多行 -c | 一律寫成 .py 檔再執行 |
| print 報 UnicodeEncodeError | cp1252 終端機 + 中文輸出 | 腳本 print 全英文；或 `python -X utf8` |
| PowerShell `>` 重導向的檔案亂碼 | 預設 UTF-16 LE | 在 Python 內用 `write_text(encoding="utf-8")` |
| 偵測出 100+ 段 | demo 畫面變動頻繁 | 正常——章節規劃時合併；或調高 `--threshold` |
| 自動字幕大量重複行 | YouTube 滾動式字幕 | `extract_slides.py` 已內建去重 |
| 影片沒有字幕 | — | 告知使用者；可改走 audio-transcriber 產 SRT 再回到步驟 2 |
| 截圖模糊（640×360） | 轉載片源最高只有 360p | 用 `yt-dlp -F` 確認；照常產出但在導讀框與 footer 註明畫質受限，重要文字在內文重新打出；可建議使用者改用官方原片 URL |
| 全片只有講台遠景、無全螢幕投影片切換 | 轉播運鏡風格 | 挑「鏡頭推近投影片」的畫面；同一張投影片常有遠近兩版，選近的 |
| 截圖只有標題、內容沒出現 | 逐步展開投影片，每步各自是獨立 segment | 用 `ffmpeg -ss {秒} -i video.mp4 -vframes 1` 抓精確幀，換掉 template.html 中的 src 路徑 |
| 使用者說「XX分YY秒比較好」 | 使用者看過 HTML 後回饋更好的時間點 | `ffmpeg -ss {秒數}` 抓幀 → Read 確認 → Edit template.html → 重建 build_html.py → push |
| PowerShell `Copy-Item` 複製含特殊字元 SRT 檔失敗（無報錯） | 中文＋冒號＋方括號使 PowerShell 靜默失敗 | 改用 Bash `cp` 指令 |
| `git commit` 報 Author identity unknown | 新 git repo 沒有設 identity | `git config user.email "..."` 和 `git config user.name "..."` 先設好再 commit |

## 相關 Skills

- `video-to-pdf`：要 PDF 講義時用（每投影片一頁、字幕照貼）
- `reading-notes` / `key-points`：只要文字筆記、不要截圖時用
- `audio-transcriber`：影片無字幕時先轉逐字稿
- `meeting-html-educator`：輸入是會議/訪談整理稿（非影片）時用
