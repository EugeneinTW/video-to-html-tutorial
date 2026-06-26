# Design Spec — 影片圖文教學 HTML

> 經 2026-06-11「Ship your first Managed Agent」(37 min) 實戰驗證的完整規格。
> 每份 HTML 依內容客製，但共用這套骨架、元件與新手框規範。

## 目錄
1. [整體風格](#整體風格)
2. [HTML 骨架與 CSS](#html-骨架與-css)
3. [元件目錄](#元件目錄)
4. [🔰 新手補充框規範](#新手補充框規範)
5. [內容撰寫規則](#內容撰寫規則)

---

## 整體風格

Editorial Academic Journal 風：奶油紙底（`#faf7f0`）＋深墨字（`#1a1d29`）＋
赤陶土強調色（`#c45b3c`）＋深藏青（`#1e2a4a`）。
標題用 Noto Serif TC（900/700），內文 Noto Sans TC，程式碼 JetBrains Mono。
除 Google Fonts 外零外部依賴；圖片全部 base64 內嵌；響應式＋可列印。

## HTML 骨架與 CSS

直接以下方骨架起稿（已含全部 CSS，可依影片主題微調色票）：

```html
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{影片標題} — 完整學習教材</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@400;600;700;900&family=Noto+Sans+TC:wght@300;400;500;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{
  --paper:#faf7f0; --ink:#1a1d29; --ink-soft:#4a4e5c; --ink-faint:#8a8d99;
  --accent:#c45b3c; --accent-deep:#9a3f26; --navy:#1e2a4a; --sage:#5a7058;
  --card:#ffffff; --line:#e2ddd0; --code-bg:#22253a; --code-ink:#e8e6f0;
  --quote-bg:#f2ece0; --story-bg:#eef1ea; --warn-bg:#f7e9e2;
}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:'Noto Sans TC',sans-serif;background:var(--paper);color:var(--ink);line-height:1.85;font-size:17px}
.serif{font-family:'Noto Serif TC',serif}
code{font-family:'JetBrains Mono',monospace}
.wrap{max-width:860px;margin:0 auto;padding:0 28px}
@media(min-width:1280px){.wrap{margin-left:max(300px,calc(50% - 430px))}}
#toc{position:fixed;left:24px;top:90px;width:230px;max-height:78vh;overflow-y:auto;
  font-size:13px;display:none;border-left:2px solid var(--line);padding-left:16px}
@media(min-width:1280px){#toc{display:block}}
#toc .toc-title{font-family:'Noto Serif TC',serif;font-weight:700;font-size:14px;letter-spacing:.15em;color:var(--accent-deep);margin-bottom:12px}
#toc a{display:block;color:var(--ink-faint);text-decoration:none;padding:4px 0;line-height:1.5;transition:color .15s}
#toc a:hover{color:var(--accent)}
#toc a.lv2{padding-left:14px;font-size:12.5px}
header.hero{padding:72px 0 48px;border-bottom:3px double var(--line)}
.kicker{font-size:13px;letter-spacing:.35em;color:var(--accent);font-weight:700;text-transform:uppercase;margin-bottom:18px}
h1.title{font-family:'Noto Serif TC',serif;font-weight:900;font-size:clamp(34px,5vw,52px);line-height:1.25;margin-bottom:10px}
.subtitle{font-size:19px;color:var(--ink-soft);margin-bottom:28px}
.meta-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:0;border:1px solid var(--line);background:var(--card)}
.meta-grid>div{padding:14px 18px;border-right:1px solid var(--line)}
.meta-grid>div:last-child{border-right:none}
.meta-grid .k{font-size:11px;letter-spacing:.2em;color:var(--ink-faint);text-transform:uppercase;margin-bottom:2px}
.meta-grid .v{font-size:14.5px;font-weight:500}
.meta-grid a{color:var(--accent-deep)}
section{padding:54px 0 10px}
.sec-num{font-family:'JetBrains Mono',monospace;font-size:13px;color:var(--accent);letter-spacing:.2em;margin-bottom:6px}
h2{font-family:'Noto Serif TC',serif;font-weight:700;font-size:clamp(25px,3.4vw,33px);line-height:1.35;margin-bottom:6px}
.ts{display:inline-block;font-family:'JetBrains Mono',monospace;font-size:12px;background:var(--navy);color:#fff;padding:2px 10px;border-radius:99px;margin-bottom:20px;text-decoration:none}
.ts:hover{background:var(--accent-deep)}
h3{font-family:'Noto Serif TC',serif;font-weight:700;font-size:21px;margin:34px 0 12px;color:var(--navy)}
p{margin-bottom:18px;color:var(--ink-soft)}
p strong,li strong{color:var(--ink)}
ul,ol{margin:0 0 18px 24px;color:var(--ink-soft)}
li{margin-bottom:8px}
figure{margin:26px 0 30px;background:var(--card);border:1px solid var(--line);box-shadow:0 3px 14px rgba(26,29,41,.07)}
figure a{display:block;line-height:0}
figure img{width:100%;height:auto;display:block}
figcaption{padding:12px 18px;font-size:13.5px;color:var(--ink-faint);border-top:1px solid var(--line);line-height:1.6}
figcaption .fig-ts{font-family:'JetBrains Mono',monospace;color:var(--accent);font-weight:600;margin-right:8px}
.pullquote{border-left:4px solid var(--accent);background:var(--quote-bg);padding:22px 26px;margin:28px 0;font-family:'Noto Serif TC',serif;font-size:19px;line-height:1.8;color:var(--ink)}
.pullquote .en{display:block;font-size:14px;color:var(--ink-faint);margin-top:10px;font-family:'Noto Sans TC',sans-serif}
.story{background:var(--story-bg);border:1px solid #d8dfd2;padding:24px 28px;margin:28px 0;border-radius:4px}
.story .tag{font-size:11px;letter-spacing:.25em;font-weight:700;color:var(--sage);text-transform:uppercase;margin-bottom:8px}
.note{background:var(--warn-bg);border-left:4px solid var(--accent);padding:18px 24px;margin:26px 0;font-size:15.5px;border-radius:0 4px 4px 0}
.note .tag{font-weight:700;color:var(--accent-deep);margin-right:6px}
.newbie{background:#e9eff7;border:1px solid #c9d8ec;border-left:5px solid #3c6ab0;padding:20px 26px;margin:26px 0;border-radius:0 6px 6px 0;font-size:15px}
.newbie .tag{display:block;font-size:12px;letter-spacing:.22em;font-weight:700;color:#3c6ab0;text-transform:uppercase;margin-bottom:10px}
.newbie p{font-size:15px;margin-bottom:10px;color:#3a4150}
.newbie p:last-child{margin-bottom:0}
.newbie dt{font-weight:700;color:#27374f;margin-top:10px}
.newbie dd{margin:2px 0 8px 0;color:#4a5466;line-height:1.75}
pre{background:var(--code-bg);color:var(--code-ink);padding:22px 26px;overflow-x:auto;font-size:14px;line-height:1.7;margin:24px 0;border-radius:6px}
pre .cm{color:#8e93b8}
code.inline{background:#ece7da;padding:1px 7px;border-radius:4px;font-size:.86em;color:var(--accent-deep)}
table{width:100%;border-collapse:collapse;margin:24px 0;font-size:14.5px;background:var(--card)}
th{background:var(--navy);color:#fff;text-align:left;padding:10px 14px;font-weight:500;font-size:13.5px}
td{padding:10px 14px;border-bottom:1px solid var(--line);color:var(--ink-soft);vertical-align:top}
tr:last-child td{border-bottom:none}
.steps{counter-reset:step;margin:26px 0}
.step{display:flex;gap:18px;margin-bottom:22px}
.step .n{counter-increment:step;flex:0 0 40px;height:40px;border-radius:50%;background:var(--accent);color:#fff;
  display:flex;align-items:center;justify-content:center;font-family:'Noto Serif TC',serif;font-weight:700;font-size:18px}
.step .n::before{content:counter(step)}
.step .body{flex:1;padding-top:4px}
.step .body b{font-size:17px;color:var(--ink)}
.glossary{background:var(--navy);color:#dfe3f0;padding:42px;margin:40px 0;border-radius:6px}
.glossary h2{color:#fff;margin-bottom:24px}
.glossary .sec-num{color:#e9a48c}
.glossary .g-grid{display:grid;grid-template-columns:1fr;gap:14px}
@media(min-width:680px){.glossary .g-grid{grid-template-columns:1fr 1fr;gap:14px 22px}}
.g-item{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.10);border-left:3px solid #e9a48c;border-radius:6px;padding:14px 18px}
.g-term{font-family:'JetBrains Mono',monospace;font-weight:600;color:#f0b9a2;font-size:15px;margin-bottom:6px}
.g-def{font-size:14px;line-height:1.75;color:#bfc6dd}
.think{border:2px solid var(--accent);padding:26px 30px;margin:30px 0;border-radius:6px;background:#fff}
.think .tag{font-size:12px;letter-spacing:.3em;font-weight:700;color:var(--accent);text-transform:uppercase;margin-bottom:12px}
.think li{margin-bottom:12px}
footer{margin-top:60px;padding:36px 0 60px;border-top:3px double var(--line);font-size:13.5px;color:var(--ink-faint)}
@media print{#toc{display:none}.wrap{margin:0 auto}body{font-size:13px}figure{box-shadow:none;break-inside:avoid}section{padding:28px 0 4px}}
</style>
</head>
<body>
<nav id="toc"><!-- 每節一個 <a href="#sN">，小節加 class="lv2" --></nav>
<div class="wrap">
  <header class="hero"><!-- kicker / h1.title / subtitle / meta-grid / 開頭導讀 newbie 框 --></header>
  <section id="s1">…</section>
  <!-- … -->
  <section id="glossary"><div class="glossary">…</div></section>
  <footer>出處聲明</footer>
</div>
</body>
</html>
```

## 元件目錄

| 元件 | 用途 | 寫法重點 |
|------|------|----------|
| `header.hero` | 標題區 | kicker（系列名）＋ h1 ＋ subtitle ＋ `meta-grid`（講者／影片連結／程式碼 repo／難度）＋「如何閱讀本教材」newbie 框 |
| `#toc` | 浮動目錄 | ≥1280px 顯示；每節一連結，小節 `class="lv2"` |
| `.sec-num` + `h2` + `.ts` | 章節標頭 | `.ts` 連到 `https://youtu.be/{id}?t={秒數}` |
| `figure > a > img` + `figcaption` | 截圖 | 外層 `<a>` 連回影片對應秒數；figcaption 以 `.fig-ts` 標時間＋一句說明截圖內容 |
| `.pullquote` | 金句 | 中文翻譯為主體，`.en` 附英文原文 |
| `.story` | 故事框 | 演講中的案例/軼事（例：context anxiety 的故事）；`.tag` 寫類別＋時間 |
| `.note` | 劃重點 | 一句話收斂該節核心 |
| `.newbie` | 🔰 新手補充 | 見下節規範 |
| `pre` + `.cm` | 程式碼 | 註解用 `<span class="cm">`；逐字呈現影片中的程式碼 |
| `.steps/.step` | 編號步驟 | 演進史、流程 |
| `table` | 對照表 | 資源對照、功能清單 |
| `.think` | 思考題 | 結尾 2-3 題，每題附思考方向 |
| `.glossary` | 名詞速查表 | 深色收尾區塊，10-15 條。**必須用卡片式**：每條一個 `.g-item`（內含 `.g-term` ＋ `.g-def`），放進 `.g-grid` 兩欄排列——不要用 dl/dt/dd 對齊不了的兩欄（術語與說明會視覺脫鉤、糊成一片） |
| `footer` | 出處 | 影片連結、著作權聲明（截圖屬原作者）、整理方式說明 |

## 新手補充框規範

這是本 skill 的招牌元件。目標讀者：**非工程背景或剛入門**的人，
讓他們不用離開頁面查 Google 就能跟上主線。

### 數量與位置
- 全文 **8–15 個**，依影片術語密度調整。
- **就地解釋**：放在術語第一次出現的段落「之後」（或該節開頭），不要集中到附錄。
- Hero 區固定放一個「🔰 如何閱讀本教材」導讀框：說明藍框用途（可跳過、不影響主線）、
  時間戳與截圖可點擊跳回影片。

### 格式
```html
<div class="newbie">
  <div class="tag">🔰 新手補充 · {本框主題}</div>
  <dl>
    <dt>{術語} 是什麼？</dt>
    <dd>{2-4 句白話解釋}</dd>
  </dl>
</div>
```
單一概念可用 `<p>` 替代 `<dl>`。每框 1–4 條，相關術語併框（例：容器＋沙箱＋解耦）。

### 撰寫原則
1. **生活化類比優先**：沙箱＝小孩玩沙的圍欄；MCP＝AI 界的 USB 接口；
   webhook＝「事情發生時請打這支電話通知我」。
2. **講「為什麼重要」**，不只下定義：p99 不只是「第 99 百分位」，
   而是「最倒楣的 1% 使用者體驗到的速度」。
3. **連回主線**：解釋完點一句它在本文哪裡派上用場
   （「這正是後面查出來的病根」）。
4. **可跳過**：主文不依賴框內內容；熟手略過藍框閱讀完全通順。
5. 程式碼段落的框負責「看懂這段 code」：逐一解釋關鍵語法
   （decorator、型別註記、yield…），用該段真實程式碼舉例。

### 常見該補的術語類型
API/SDK、token/context window、agent/harness/loop、容器/沙箱、
git/commit/PR/rollback、log/監控指標（p99、error rate）、
資料庫概念（連線池、N+1 query）、串流/事件/webhook、
狀態機、憑證/OAuth/API key 安全、安裝指令逐行解釋（venv、pip、.env）。

## 內容撰寫規則

1. **語言**：繁體中文為主，技術名詞保留英文原文（首次出現附中文）。
2. **修正 ASR 錯誤**：自動字幕常見錯：品牌名（"Cloud Code"→Claude Code、
   "Entropic"→Anthropic）、同音詞。依上下文修正後再寫入教材，不確定的保留原文。
3. **章節結構**：依影片邏輯分 8–12 節；每節 = sec-num + h2 + 時間戳 + 內文 +
   1–3 張截圖。demo/實作段落保留程式碼與操作順序。
4. **截圖挑選**（上游步驟決定）：只用乾淨的全螢幕投影片或 demo 畫面；
   講台遠景只在無全螢幕版時使用。每張都要有資訊量，避免重複。
5. **金句**：挑 2–4 句演講原話做 pullquote，中譯＋英文原文。
6. **收尾固定三件套**：總結回顧（對應影片 recap）→ 思考題（.think）→
   名詞速查表（.glossary）→ footer 出處聲明。
7. **誠實標註**：教材內容「依演講逐字稿整理並翻譯」；截圖著作權屬原頻道。
