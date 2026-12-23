# 更新紀錄 / Changelog

## 1.2.0（2026-12-23）

- 申論可直接請 Claude 批改：放在 Claude Artifact 裡開啟時會出現「請 Claude 批改」。離線版維持零外連，改用「複製 AI 批改提示詞」。
- 新增 `scripts/build_skill.py`，產生 10 個檔以內、可直接拖進 AI 聊天視窗的精簡包。
- `SKILL.md` 補上開場提問，以及不能產生檔案或執行程式時的做法。
- 確認視窗改為頁面內建，在沙盒環境中也能運作。
- 修正勾選采分點或展開參考答案時，頁面會跳回上方。
- 新增 `scripts/build_artifact.py`，產生可發布為 Artifact 的版本。

- `SKILL.md` 內建完整題庫格式，只傳這一個檔也能出題。
- 新增英文說明與 MIT 授權。

*Claude can grade essays in the Artifact version. Added the small Skill package for AI chats, in-page dialogs, English docs and the MIT license. Fixed the page jumping to the top after ticking a rubric item.*

## 1.1.0（2026-12-23）

安全與資料正確性
- 修正匯出的 HTML 會執行題庫夾帶程式碼的漏洞。
- 進度改為依題庫分開儲存；匯出檔固定顯示自己的題庫。舊進度會自動沿用。
- 匯入題庫、進度檔與同步碼時先檢查格式。
- 答錯已掌握的題目時，會取消「已掌握」。
- 申論改為命中半數關鍵字才預先勾選，並可用 `min_keywords` 調整。模擬測驗的申論成績會存檔。

操作
- 修正匯出的心智圖 SVG 無法開啟。
- 手機上的心智圖改以可閱讀的大小開啟。
- 修正主按鈕懸停時文字看不見、焦點在其他按鈕時 Enter 會誤送答案、進度量大時無法產生同步碼。
- 對話框與心智圖可用鍵盤操作。
- 「官方已核對」改為「附官方來源」，因為這是題庫作者自行標示的狀態。

內容與工具
- 修正 `tw-ehs` 兩筆錯誤的法規代碼，`common_pcodes` 更名為 `common_laws`。
- 示範題補上施行日期與條號。
- `schema.json` 與 `validate_bank.py` 依題型檢查答案，並檢查來源網域。
- 移除與 `index.html` 重複的 `template.html`。
- 新增自動測試與勘誤範本。

*Fixed script injection in exported HTML, progress shared between banks, invalid imports, broken mind map SVG export and two wrong law codes. Added type-aware validation and automated tests.*

## 1.0.0（2026-12-22）

初版。 *First version.*
