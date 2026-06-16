# Changelog

## 2026-06-15

### 文件
- **SKILL.md / Workflow**：將命名規範檔列為明確前置條件。需放在工作目錄的 `standards/AgilePoint_Japan_Naming_Standards_v1.1.xlsx`；程式會自動掃描工作目錄與設計書各層上層目錄下的 `standards/`，找不到就不生成。
- **SKILL.md / Workflow**：新增安裝相依套件步驟（`python3 -m pip install -r scripts/requirements.txt`，Windows 用 `python -m pip ...`）。
- **SKILL.md / 執行範例**：原 PowerShell 寫法在 macOS/zsh 無法執行。改為同時提供 macOS/Linux（bash/zsh）與 Windows（PowerShell）兩種版本；修正範例檔名為實際資產 `assets/eFormTemplate.base64.json` 與規定的 `<表單名>_eForm設計書.xlsx`；移除 `--naming-standard`（改由自動掃描），並註明其他位置才需明確指定。

### 程式
- **打包可攜性**：`scripts/naming_validator.py` 的 `find_naming_standard` 新增「腳本相對路徑」候選（`scripts/../standards/AgilePoint_Japan_Naming_Standards_v1.1.xlsx`），讓打包後的 skill 不論 cwd（Claude Chat / Claude Code、macOS / Windows）都能找到隨附命名標準。明確 `--naming-standard` 與工作目錄/設計書上層的 `standards/` 仍優先。
- **eForm JavaScript 注入（新功能）**：範本 `agileForm.formJS` 與 formCSS 同為 `//EOL` 格式。新增讀取「eForm JavaScript」分頁（分頁名含 `javascript`）並比照 CSS 合併注入 `formJS`。
  - `scripts/eform_generator.py`：抽出 `_apply_form_block()`，`_apply_form_css` / 新增 `_apply_form_js` 共用；`generate()` 新增 `form_js` 參數。
  - `scripts/design_reader.py`：新增 `read_form_js()`。
  - `scripts/main.py`：呼叫 `read_form_js(args.spec)` 並傳入。
  - 用途例：子表單原生圓形「+」新增鈕改為文字橫條，需 `onFormLoadComplete` 內以 `.value` 設定（CSS 無法對 `<input>` 加文字）。
  - **子表單 selector 重要修正**：子表單 internal name 在 DOM 的 `controlholdername` 屬性，**不是 `name`**（`name` 是系統值如 `subFormV21`）。override CSS 針對子表單一律用 `[controlholdername="<DataName>"]`，否則選不到、樣式不生效。
- **RawHtml 內容實作（新功能）**：原本生成 RawHtml 只設 `FieldLabel`，RawHtml 本體（`FieldText`）維持範本佔位字 `Raw HTML`，匯入後畫面空白。新增讀取「RawHtml 內容」分頁並寫入各 RawHtml control 的 `FieldText`。
  - `scripts/design_reader.py`：新增 `read_rawhtml_content()`，掃描分頁名含 `rawhtml` 的工作表，每列以含 `html_*` token 的儲存格為 DataName、含 `<` 的儲存格為 HTML 本體，建立 `{DataName: HTML}` 對照。
  - `scripts/eform_generator.py`：`generate()` 新增 `rawhtml_map` 參數；對 `RawHtml`/`html` control 以對照表設定 `FieldText`；找不到內容時發 warning 並保留佔位字。
  - `scripts/main.py`：呼叫 `read_rawhtml_content(args.spec)` 並傳入 `generate()`。
  - Heading 樣式（`Heading=h3; BackColor=#1B3A6B; ForeColor=#FFFFFF`）沿用既有 Remarks property 套用機制，於設計書 Remarks 指定即可。
- **scripts/design_reader.py**：修正 `CellEnd` 預設值問題。CellEnd 留空時改為退回 CellStart（佔單一欄）而非預設 10，並於生成記錄發出 warning；`DesignItem.cell_end` 預設由 `10` 改為 `1`。避免漏填 CellEnd 時 `noOfColumns` 被誤推到 10。
