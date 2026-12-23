---
name: open-exam-studio
description: 把教材、PDF、筆記或官方法規轉成附來源引文的題庫 JSON，並產出可離線使用的單檔刷題網頁。使用者說「幫我出題」「把講義做成題庫」「做刷題器／模擬考」「更新題庫法條」，或要準備證照、國考、內訓測驗時使用。只是問單一題目的答案時不要用。Turn notes, PDFs, laws or an exam topic into a source-cited question bank and an offline quiz page. Use when the user asks to make practice questions, a quiz or a mock exam, or to update a question bank.
---

# Open Exam Studio Skill（可驗證、低資安疑慮自建題庫規範）

## 目標
將使用者提供的教材／PDF／筆記，或指定考科的白名單官方資料，轉換成符合 `schema.json` 的結構化題庫 JSON，並嵌入已稽核的單檔離線 HTML 模板（`index.html`）。

**嚴禁每次重新發明整套 HTML/JS 引擎，也嚴禁任意更改視覺規範或加入 emoji。** 你只需產出合法、乾淨、可驗證的 JSON，再替換模板內 `#BANK_DATA` 區塊與 `data-style` 預設值。

---

## 開始前：先問使用者一件事

使用者只丟檔案、沒說要做什麼時，用一句話問：「要用你的檔案出題，還是選一個主題？」有檔案走模式一，只有主題走模式二。不要要求使用者懂 JSON、HTML 或指令。

**語言：** 用使用者的語言對話與出題；題目語言另有指定時照指定。引文保留原文語言。刷題器介面目前只有繁體中文，對使用其他語言的人先說明這一點。

*Language: talk and write questions in the user's language unless they ask for another. Keep quotes in the source language. The quiz interface is in Traditional Chinese only; tell other users so up front.*

**依你所在的環境交付：**
- 能產生檔案：交付已嵌入題庫的 `index.html`，請使用者直接點開。
- 只能回覆文字：輸出完整的題庫 JSON，請使用者存成 `.json`，再打開套件內的 `index.html`，從右上角「題庫」匯入。
- 不能執行 Python：自行依 `schema.json` 逐題檢查，並告訴使用者「尚未跑過驗證程式」。

---

## 步驟一：確認資料模式（預設最嚴格）

1. **模式一：`upload_only`（鎖定上傳檔案）**
   - 觸發條件：使用者上傳 PDF、講義、筆記或官方題庫檔，並要求只依據檔案出題。
   - 硬規則：
     - **禁止混入任何檔案以外的知識、數字或推測。**
     - 每題必須填寫 `source.status = "upload"`、`source.label`（檔名）、`source.ref`（頁碼或章節）、`source.quote`（原文短引句）。
     - 若檔案內缺少足夠依據，直接略過不出題，並在最後回報「未覆蓋範圍」。

2. **模式二：`allowlist`（領域白名單官方查核）**
   - 觸發條件：使用者指定證照、考科或法規主題（可搭配任何領域包，如 `profiles/tw-ehs.json`；沒有合適的就仿照它新增一份）。
   - 只允許查核與引用該領域包 `allowed_domains` 清單內的網址。
   - 硬規則：
     - 凡涉及門檻、罰則、年限、公式或施行日期，必須填寫 `source.url`、`source.quote` 與 `source.checked_date`。
     - 若法規已修正但分批施行／尚未生效，必須使用 `amendment` 物件列出 `before`、`after`、`effective_date`。
     - 若當下無法取得白名單原文驗證，必須將 `source.status` 設為 `"needs_review"`，**嚴禁以舊記憶偽裝成 `"verified"`**。

---

## 步驟二：選擇視覺風格預設（禁止 AI 模板套路）

產出前可讓使用者選擇下列三種風格之一（預設 `paper`）：

| 代號 (`data-style`) | 名稱 | 適用場景 | 核心配色 Tokens |
|---|---|---|---|
| `paper` | 紙本試卷／技術手冊 | 長時間閱讀法條、申論書寫、印製質感展示 | 暖白紙底 `#FAF8F4`、墨黑 `#171715`、深海藍主色 `#1D3A5F`、單線框 `#DDD7CB` |
| `linear` | 現代線性工具 | 高效率日常刷題、筆電／手機跨平台操作 | 淺灰底 `#F5F6F8`、純白平面 `#FFFFFF`、細框 `#E2E5EA`、墨黑主按鍵 `#181A1F` |
| `focus` | 高對比暗色專注 | 夜間刷題、錄製短影音展示 | 深碳底 `#111215`、抬升面 `#191B20`、柔白主字 `#F1F3F6`、低飽和翠綠／磚紅反饋 |

### 反 AI 套路與視覺紅線（強制）
- **禁止使用 emoji** 作為按鈕、標題、狀態或卡片圖示；一律使用極簡 1.5px 單色線條 SVG 圖示。
- **禁止濫用模板裝飾**：不堆疊無意義的 eyebrow 全大寫小標籤、不用 `A · B · C` 中點串連資訊、不做過度發光或彩虹漸層。
- **排版與操作流暢度**：以清楚的字階、留白、對齊與單線結構建立層次；數值、計時器與公式統一使用 `tabular-nums`；支援鍵盤快捷鍵、手機左右滑動換題、原地選取更新與互動考點心智圖（可匯出 SVG）。
- **可及性與動態節制**：文字與背景符合 WCAG AA 對比，僅動畫 `transform` 與 `opacity`，並支援 `prefers-reduced-motion`。

---

## 步驟三：題型設計與反幻覺守則

- **`single` / `multi` / `tf`**：確認答案索引在有效範圍內、選項無重複、無模稜兩可的誘答。
- **`fill`（填空／計算題）**：**禁止心算**。必須在 `steps` 陣列中完整列出公式、單位換算與代入過程，並確認 `answer` 與最後一步計算結果一致，必要時設定合理 `tolerance`。
- **`essay`（申論題）**：必須提供：
  - `hint`：破題架構與關鍵依據提示（不劇透全文）。
  - `model_answer`：條列式參考答案。
  - `rubric`：3～6 個明確得分點，包含 `criterion`、`points`、`keywords`（供前端本地比對）與 `law_ref`。關鍵字命中半數才會預先勾選；同義詞較多時用 `min_keywords` 指定門檻。

---

## 題庫格式（只拿到這份 md 時，照這裡輸出）

沒有 `schema.json` 也能出題。欄位名稱與結構必須與下例相同，五種題型各示範一題；`answer` 的選項索引從 0 開始，日期用 `YYYY-MM-DD`，`id` 不可重複。

```json
{
  "schema_version": "1.0.0",
  "meta": {
    "id": "my-bank", "title": "題庫名稱", "subtitle": "一句話說明", "version": "1.0.0",
    "source_mode": "upload_only", "profile_id": "upload-only", "updated_at": "2026-01-01"
  },
  "questions": [
    {
      "id": "q-01", "type": "single", "topic": "主題", "stem": "單選題幹？",
      "options": ["甲", "乙", "丙", "丁"], "answer": 1, "explanation": "解析",
      "source": { "status": "upload", "label": "講義.pdf", "ref": "第 3 頁", "quote": "原文短引句", "checked_date": "2026-01-01" }
    },
    {
      "id": "q-02", "type": "multi", "topic": "主題", "stem": "複選題幹？",
      "options": ["甲", "乙", "丙", "丁"], "answer": [0, 2], "explanation": "解析",
      "source": { "status": "upload", "label": "講義.pdf", "ref": "第 4 頁", "quote": "原文短引句", "checked_date": "2026-01-01" }
    },
    {
      "id": "q-03", "type": "tf", "topic": "主題", "stem": "是非題敘述。",
      "answer": false, "explanation": "解析",
      "source": { "status": "upload", "label": "講義.pdf", "ref": "第 5 頁", "quote": "原文短引句", "checked_date": "2026-01-01" }
    },
    {
      "id": "q-04", "type": "fill", "topic": "主題", "stem": "60 × 5 ÷ 20 是多少分鐘？",
      "answer": 15, "tolerance": 0, "unit": "分鐘", "steps": ["60 × 5 ＝ 300", "300 ÷ 20 ＝ 15"], "explanation": "解析",
      "source": { "status": "upload", "label": "講義.pdf", "ref": "第 6 頁", "quote": "原文短引句", "checked_date": "2026-01-01" }
    },
    {
      "id": "q-05", "type": "essay", "topic": "主題", "stem": "申論題幹？", "hint": "破題提示",
      "model_answer": "參考答案", "explanation": "解析",
      "rubric": [{ "criterion": "得分點", "points": 10, "keywords": ["關鍵字一", "關鍵字二"], "law_ref": "第 7 頁" }],
      "source": { "status": "upload", "label": "講義.pdf", "ref": "第 7 頁", "quote": "原文短引句", "checked_date": "2026-01-01" }
    }
  ]
}
```

- **只有主題、沒有檔案時**：`source_mode` 用 `allowlist`。能開啟官方網頁核對時，`status` 填 `verified` 並附 `url`（https）；不能上網或沒核對到，一律填 `needs_review`，`quote` 寫「待查核」，不可編造引文。
- **修過法的題目**：另加 `"amendment": { "before": "…", "after": "…", "effective_date": "…" }`。
- **沒有 `index.html` 可交付時**：輸出完整 JSON，並請使用者到專案的 Releases 下載 `index.html` 來匯入：`https://github.com/AlphaG60229/open-exam-studio-skill/releases/latest`。

---

## 步驟四：資安與離線紅線

1. **零外連**：不得加入任何 CDN、外部字型、遠端 JS、圖片外連或分析追蹤碼。
2. **保留嚴格 CSP**：不得移除 `<meta http-equiv="Content-Security-Policy" ... connect-src 'none'>`。
3. **防 XSS**：所有題幹、選項、解析與引文均透過模板的跳脫函式輸出。手動替換 `#BANK_DATA` 時，JSON 內的 `<` 一律寫成 `\u003c`，否則題目中的 `</script>` 會變成可執行程式碼。
4. **進度隱私**：預設只存本地 `localStorage`，匯出為純 JSON；雲端同步或 API 批改僅限使用者自行部署於免費網域的選配端點，不得硬編碼任何開發者金鑰。

---

## 交付前必做

執行 `python3 scripts/validate_bank.py <題庫.json 或 index.html>`，出現 `[OK]` 才能交付。驗證器只檢查格式、答案索引、來源欄位與網域，**不會連網核對引文**；引文是否與原文一致必須由你逐題確認，確認不了就標 `needs_review`。

---

## 步驟五：自我演進與自主更新（Evolution Loop）

要讓題庫長期保持可用而非一次性的靜態檔案，建立以下最小更新閉環：

1. **版本化題庫卡帶**：每次新增、修正或法規變動都必須遞增 `meta.version`（語意化版本 `MAJOR.MINOR.PATCH`）並更新 `meta.updated_at`；保留穩定的 `question.id` 避免覆蓋使用者已有的作答進度。
2. **法規／來源定期複查**：
   - 在 repo 內維護 `manifest.json`（記錄各題庫包版本、引用來源與最後查核日）。
   - 可搭配排程腳本或 GitHub Actions 定期比對 `allowed_domains` 來源頁面；偵測異動時自動開 Issue，並將受影響題目標記為 `source.status = "needs_review"`，確認原文後再補上 `amendment` 並升版。
3. **勘誤與弱點回饋**：保留輕量勘誤流程（Issue 範本只需填「題目 ID、原句、建議依據網址」），通過驗證後才合併回主題庫，並同步更新 `source.checked_date`。

---

## 步驟六：網頁部署與雙軌發布

產出後預設提供「離線單檔」與「免費靜態託管」兩條最乾淨的路徑：

1. **預設靜態部署（零後端、零維運成本）**
   - 將 `index.html`（可與 `schema.json`、`banks/*.json` 放同一個 repo）直接推送到 **GitHub Pages** 或 **Cloudflare Pages** 即可綁定自訂網域或免費子網域。
   - 保持 `connect-src 'none'`，使用者瀏覽你的網域時完全不會傳送個資或作答紀錄；同時保留「匯出單檔離線 HTML」功能，讓需要完全離線環境的人自行帶走。
2. **可選進階自架（BYO Backend）**
   - 若使用者想啟用**跨裝置自動同步**或**直連 AI 批改申論**，引導他們在**自己名下的免費額度帳號**部署輕量端點（例如 Cloudflare Workers + KV／D1 或私人 GitHub Gist）。
   - 僅在使用者自己的部署副本中，將 CSP 的 `connect-src 'none'` 改為最小權限白名單（只放行自己那一個端點網域），**絕不將他人的 API Key 或學習進度存進公開前端或開發者伺服器**。
