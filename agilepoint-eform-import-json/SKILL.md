---
name: agilepoint-eform-import-json
description: 以 AgilePoint NX eForm Designer 匯出的 Base64 JSON 作為 Control Library，依據畫面模擬 HTML 與項目定義 Excel（eForm 設計書），產生可匯入的 Base64 JSON、Decoded JSON 與生成記錄。用於 AgilePoint Japan 的 DataName 命名規則驗證、AgilePoint eForm JSON 生成、範本 Control 複製、Section、Required、1～10 欄配置、選項、AutoIncrement、Modern SubForm、DataGrid、Control Property 套用等需求。
---

# AgilePoint eForm Import JSON Generator

以匯出的範本作為唯一的結構依據來生成 Import JSON。不可憑推測新建 JSON 結構或 Control 設定。

## Workflow

1. 確認輸入的 Base64 範本 JSON、HTML 模擬畫面、Excel eForm 設計書。新檔名一律使用 `<表單名>_eForm設計書.xlsx`。並確認命名規範檔已放在工作目錄的 `standards/` 子資料夾（`<工作目錄>/standards/AgilePoint_Japan_Naming_Standards_v1.1.xlsx`）；程式會自動掃描工作目錄與設計書各層上層目錄下的 `standards/`，找不到就不會生成。
2. 安裝相依套件 `python3 -m pip install -r scripts/requirements.txt`（Windows 用 `python -m pip ...`；讀取 Excel 需要 `openpyxl`），再執行 `scripts/main.py`。
3. 檢查生成記錄中的 `warnings` 與 `validation.errors`。
4. 僅在 `validation.valid` 為 `true` 時才交付可匯入的 Base64 JSON。
5. 對於不支援的 Control、DataName 命名違規、模稜兩可的父子關係，不可憑推測處理，應修正 eForm 設計書後重新生成。
6. `Section` 是畫面內的邏輯群組／標題名稱，不會轉換成 eForm 的頁籤 Section。需要分頁籤時才以 `eForm Section` 明確指定。未指定時，所有 Control 都配置於 `Section 1`。

macOS / Linux（bash / zsh）：

```bash
python3 scripts/main.py \
  --template assets/eFormTemplate.base64.json \
  --html mockup.html \
  --spec <表單名>_eForm設計書.xlsx \
  --out-base64 output_import.json \
  --out-decoded output_decoded.json \
  --out-log generation_log.json
```

Windows（PowerShell）：

```powershell
python scripts\main.py `
  --template assets\eFormTemplate.base64.json `
  --html mockup.html `
  --spec <表單名>_eForm設計書.xlsx `
  --out-base64 output_import.json `
  --out-decoded output_decoded.json `
  --out-log generation_log.json
```

命名規範檔放在工作目錄的 `standards/` 即會自動套用；若放在其他位置，才需加上 `--naming-standard <路徑>`。

## Guardrails

- `SubForm` / `SubForm1` 屬於舊版（legacy），不可生成。
- `SubFormV2` 由範本的 `SubForm11`（Rows）或 `SubForm12`（Columns）複製而來。
- DataGrid 由範本的 `DataGrid1` / `KendoGrid` 複製而來。
- 維持既有 Control 的 `settings.en.properties.Property`，僅變更既有 Property 的 `DefaultValue` 與 Options。
- `fields[n].id`、`name`、`FieldId`、`System_ID`、`DataName` 每次都要保持唯一。
- 生成前先以 AgilePoint Japan 命名規則驗證 DataName，只要有 1 筆違規就不生成 Import JSON。優先採用工作區的 `standards/AgilePoint_Japan_Naming_Standards_v1.1.xlsx`，亦可用 `--naming-standard` 明確指定。Heading 必須用 `hdr_`、PlainText 用 `lbl_`、Button 用 `btn_`、RawHtml 用 `html_`；`sec_` 只用於實際的 eForm Section。
- `Reserved Names` 是 AgilePoint 系統變數，不可作為畫面 Control 的 DataName。起票者（建立者）顯示用的 TextBox 採用 `s_Initiator_Name`；若要初始顯示登入使用者的全名，設定 `FieldText=${UserFullName}`。不可使用 `${Initiator}`。
- 將匯出格式的 `fields[n].*` 鍵以連續的 `n` 重新建構。
- 務必驗證 Section ID 與 `sequence.pc.wizardId` 的一致性。
- 頁面欄數最多為 10，但不要一律設為 10 欄。依最上層列（top-level row）的最大項目數選擇 eForm 設計書的欄數，生成時將最大的 `CellEnd` 設定到 `settings.noOfColumns`。
- 將 `Remarks` 中指定的既有 Property（例如 `ReadOnly=true; FieldText=${UserFullName}`）套用到範本 Property。不可新增不存在的 Property。
- 若 eForm 設計書有 `override CSS` 工作表，將第 2 列以後的 CSS 區塊合併，以 `//EOL` 格式套用到匯出格式的 `agileForm.formCSS`。
- `Number` 與 `Currency` 預設設定為 `TextAlign=right`。含中文標籤的表單中，若 `Currency` 未指定貨幣，預設使用 `CurrencySymbol=元`、`CurrencySymbolPlacement=suffix`。Remarks 的明確指定優先於預設值；小數位數維持需求或範本設定。
- `Switch`、`RadioButton`、`CheckBox`、`Dropdown` 須以 eForm 設計書的業務需求 `Options` 取代範本 Options。不可保留標準範例的 `Option 1～3`。
- `PeoplePicker` 以單一使用者選擇的按鈕 Control 生成。不可推測或設定複數選擇；顯示用 TextBox 應視為另一個獨立 Control。
- `Formula` 由範本的 `CalculatedField` 複製而來，用於 Formula Builder 可表達的簡單計算。子表單列計算、`[this]` 參照、結果 Control 的 Rule、從 Columns 顯示中排除等，依 `references/formula-control.md` 處理。
- `SubForm12`（Display Style=Columns）中**要顯示的子 Control**，務必設定 `Width=100`，讓輸入框佔滿欄寬。以 `ExcludeFields` 標記為 `excludeInColumnLayout=true` 的計算用／隱藏子 Control 不會被繪製成欄，因此不在 `Width=100` 的驗證範圍內。`Attachment`（MultiFile）務必設定 `Width=100`，讓上傳區域佔滿配置寬度。
- Date、DateTime、Time、CheckBox、Switch、RadioButton、DropdownList（ComboBox）沒有 ReadOnly Property。要設為不可輸入時，以 `Enabled=false` 生成。即使 eForm 設計書寫的是 `ReadOnly=true` 或 `InputDisabled=true`，這些 Control 也要轉換成 `Enabled=false`。
- 單一畫面表單時，於生成記錄確認 Section 數為 1。不可從 RawHtml 標題名稱或施作上的群組名稱自動產生頁籤 Section。

## Excel conventions

必填欄位與解讀規則請閱讀 [references/spec-format.md](references/spec-format.md)。若要生成 SubForm/DataGrid，也須確認父子指定規則。

## Template-specific notes

附帶範本中確認過的 Control 對照表請閱讀 [references/template-catalog.md](references/template-catalog.md)。使用其他範本時，請確認生成記錄的 catalog 並調整 Control 名稱。

生成 Formula 時也請閱讀 [references/formula-control.md](references/formula-control.md)。

## Outputs

- Base64 JSON：供 AgilePoint Import 使用的 Base64 字串
- Decoded JSON：UTF-8、含縮排的確認用 JSON
- Generation log：生成的 Control、使用的範本、ID 置換、警告、驗證結果
