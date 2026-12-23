# Open Exam Studio｜AI 出題 Skill

**繁體中文** ｜ [English](README.en.md)

考古題刷完了，然後呢？把講義或考試主題交給 AI，變成附出處、可離線練習的題庫。

不用付費、不限主題、不必註冊，作答紀錄只存在你的瀏覽器。

## 三步開始

1. **下載**：到 [Releases](../../releases/latest) 下載 `open-exam-studio-skill.zip`，不用解壓縮。
2. **拖給 AI**：拖進你常用的 AI 聊天視窗，說「幫我用這個出題」。
3. **選一種方式**：附上自己的講義、筆記，或直接說想練的主題。

**AI 不收 ZIP？** 解壓縮後只傳 `SKILL.md` 就好，出題所需的規則和格式都在裡面。

AI 會給你一個網頁檔，點開就能練。如果它只能回覆文字，請把題庫存成 `.json`，再打開壓縮檔裡的 `index.html`，從右上角「題庫」匯入。

> Skill 就是給 AI 看的說明書，告訴它怎麼出題、怎麼標出處，以及查不到依據時該怎麼做。只要 AI 能讀附件就可以試，各平台能做到的程度不同。

## 刷題器有什麼

- 單選、複選、是非、計算、申論
- 模擬測驗、錯題複習、考點心智圖
- 每題附出處，法規題可看修正前後對照
- 三種外觀，手機和電腦都能用
- 可匯出成一個檔案，分享給別人

只想看看樣子，直接下載 `index.html` 打開即可，內建 6 題職安衛示範題。

## 使用前請知道

- **題目由 AI 產生，請自行核對。** 「附官方來源」是出題者的標示，驗證程式不會比對引文與原文。
- **申論分數只是關鍵字比對**，看不懂語意，僅供自評。
- **進度不會自動同步。** 清除瀏覽資料就會消失，換裝置請用「進度同步」的同步碼。
- **你上傳給 AI 的檔案**，依該平台的規定處理。刷題器本身不會連線傳送資料。

## 給開發者

| 路徑 | 用途 |
|---|---|
| `SKILL.md` | AI 出題規範 |
| `index.html` | 刷題器與示範題庫 |
| `schema.json` | 題庫格式 |
| `profiles/` | 各領域允許引用的官方網域 |
| `examples/` | 示範講義與依它產出的題庫 |
| `scripts/validate_bank.py` | 檢查題庫與 HTML（只需 Python 3） |
| `scripts/build_skill.py` | 產生可拖進聊天視窗的精簡包（10 檔以內） |
| `scripts/build_artifact.py` | 產生 Claude Artifact 版，可一鍵請 Claude 批改申論 |
| `tests/` | 自動測試 |

```
python3 scripts/validate_bank.py 題庫.json
pip install playwright jsonschema && playwright install chromium
python3 -m unittest discover -s tests
```

Artifact 版要開啟 `sample` 與 `downloads` 能力，批改會用到開啟者自己的 Claude 用量。

想放上網，啟用 GitHub Pages 即可。推送 `v*` 標籤會自動建立 Release。

題目有誤請用「題目勘誤」範本開 Issue，並附上官方網址。想支援其他考科，仿照 `profiles/tw-ehs.json` 新增來源包。

## 授權

[MIT](LICENSE)。可自由使用、修改與分享，請保留授權聲明。
