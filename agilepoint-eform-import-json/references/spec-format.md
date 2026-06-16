# eForm settings workbook format

Use `<表單名>_eForm設計書.xlsx` for new files. The preferred human-readable workbook order is `畫面項目一覽`, `Import Spec`, `RawHtml 內容`, `override CSS`, and `建立條件`. The reader locates the machine-readable sheet by headers, so readable companion sheets are allowed.

若存在 `override CSS` 工作表，將第 1 列視為標題，把第 2 列以後每一列最後的非空儲存格合併為 CSS 區塊，套用到生成 JSON 的 `agileForm.formCSS`。

若存在 `RawHtml 內容` 工作表（分頁名含 `rawhtml`），第 2 列以後每一列：以「含 `html_*` token 的儲存格」作為 RawHtml 的 DataName、以「含 `<` 的儲存格」作為 HTML 本體，寫入該 RawHtml control 的 `FieldText` property。未提供對應內容時，會發出 warning 並保留範本佔位字 `Raw HTML`（畫面會空白），務必為每個 RawHtml 在此分頁逐塊放可貼的 inline-style HTML。Heading 的標題列樣式以 Remarks 既有 property 指定，例 `Heading=h3; BackColor=#1B3A6B; ForeColor=#FFFFFF`。

若存在 `eForm JavaScript` 工作表（分頁名含 `javascript`），第 1 列視為標題，第 2 列以後每列最後的非空儲存格合併為 JS 區塊，以 `//EOL` 格式注入 `agileForm.formJS`。事件掛 `eFormEvents`、method 用 `eFormHelper`，避免 jQuery；寫前先以官方文件確認 API 名稱。

**子表單 override CSS selector**：子表單在 eFormRender 的 internal name 出現在 DOM 的 `controlholdername` 屬性（`name` 是系統值如 `subFormV21`）。針對子表單的 override CSS 一律用 `[controlholdername="<SubFormDataName>"]`，用 `[name=...]` 會選不到。子表單新增鈕（`input.ap-fb-subFormAddRecordIcon`）改文字須用 JS 設 `.value`。

The reader matches headers case-insensitively and ignores spaces, underscores, hyphens, and parentheses.

## Preferred columns

| Column | Meaning |
|---|---|
| Control Type | Control alias such as TextBox, Dropdown, SubForm12, DataGrid1 |
| Label | Field label or button text |
| DataName | Unique schema name |
| Required | true/false, yes/no, required/optional, or 1/0 |
| Section | Section display name. It may also identify a parent when it exactly matches a SubForm/DataGrid DataName |
| eForm Section | Actual AgilePoint tab/wizard Section. Optional; defaults to `Section 1`. Use different values only when the form must be split into tabs/steps. |
| Row | 1-based PC row |
| CellStart | 1-10 |
| CellEnd | 1-10 and not less than CellStart |
| Options | Semicolon-separated values, for example `A;B;C` |
| Width Percentage | SubForm column width or DataGrid column width |
| Visible / Hidden | Visible, Hidden, true, false, 1, or 0 |
| Remarks | Free text. `Parent=DataName` can explicitly assign a SubForm/DataGrid child |

Optional aliases `Parent`, `ParentDataName`, and `Container` are supported and take precedence over Remarks.

## DataName validation

Read `standards/AgilePoint_Japan_Naming_Standards_v1.1.xlsx` and `standards/AgilePoint_Japan_eForm_Standards_v1.1.docx` from the workspace. The generator accepts `--naming-standard <xlsx>` and otherwise searches the current workspace and the eForm settings workbook's ancestor directories.

- Top-level field: `[datatype]_[field]`.
- Actual eForm Section identifiers use `sec_[name]`; Heading controls use `hdr_[name]` and must never use `sec_`.
- Display-only PlainText/Label uses `lbl_[name]`; Button uses `btn_[action]`; Image uses `img_[name]`; RawHtml uses `html_[name]`.
- SubForm: `sf_[name]`; child: `[SFAbbr]_[datatype]_[field]`.
- DataGrid: `dg_[name]`; column: `DG[Abbr][Field]` with alphanumeric characters only.
- Reserved names listed in the standard workbook are AgilePoint system variables and are invalid as eForm Control DataName values. Use a distinct typed DataName. For an initiator TextBox, use `s_Initiator_Name` and set `FieldText=${UserFullName}` to initially display the logged-in user's full name; do not use `${Initiator}` for this purpose.
- Display-only and action controls are validated against their v1.1 prefixes rather than datatype prefixes.

## Section semantics

- `Section` is a construction-list grouping label and may describe visual blocks such as 基本資料 or 申請內容. It does not create AgilePoint tabs.
- `eForm Section` controls the actual `formSection.sections` and each control's `wizardId`.
- If `eForm Section` is absent or blank, every top-level control and SubForm child belongs to one `Section 1`.
- RawHtml headings inside one page must use different `Section` labels if useful, but the same `eForm Section` value.
- For a multi-tab form, explicitly repeat the intended tab name in `eForm Section` for each top-level control. SubForm/DataGrid children inherit their parent's generated `wizardId`.

## Modern SubForm

- Use `SubForm11` or `Modern SubForm Rows` for row layout.
- Use `SubForm12` or `Modern SubForm Columns` for column/table layout.
- Child rows must identify the parent with a Parent column, `Parent=<DataName>` in Remarks, or Section equal to the parent DataName.
- For column layout, `Width Percentage` updates the cloned `SummaryFields` and `ExcludeFields` entries.
- A hidden child is represented by `excludeInColumnLayout=true`.
- SubForm12 / Columns 中要顯示的子 Control，生成時自動設定 `Width=100`。`Width Percentage` 是各欄之間的比例，Control 的 `Width=100` 是各欄內輸入框的寬度，用途不同。以 `ExcludeFields` 標記為 `excludeInColumnLayout=true` 的計算用／隱藏子 Control 不會被繪製成欄，因此不在寬度驗證範圍內。

## DataGrid

- Use `DataGrid1` or `DataGrid` for the parent.
- Child rows identify the grid by the same parent rules as SubForm.
- Child Control Type maps to grid DataType: text=`string`, number/currency=`number`, date=`date`, dropdown/radio/checkbox/switch=`enum`.
- Required maps to `Mandatory`; Width Percentage maps to `Width`.
- Parent Remarks may contain `PageSize=20`, `AllowAdding=false`, or `AllowDeleting=false`.

## Options

`A;B;C` preserves the template option object shape and replaces each option's Text and Value. Empty items are ignored. Use `顯示文字=儲存值` when they differ, for example `啟用 AI 自動填入=true`.

- Dropdown、RadioButton、CheckBox、Switch 須指定基於業務需求的 Options。
- Switch 通常指定 1 個項目的真偽選擇。例：`從收據圖片啟用 AI 自動填入=true`。
- RadioButton 為單選、CheckBox 為複選，依需求數量指定候選項。
- 範本中包含的 `Option 1`、`Option 2`、`Option 3` 是顯示範例，不可保留在生成結果中。

## PeoplePicker

- PeoplePicker 是 eForm 標準的按鈕形狀單一使用者選擇 Control。
- 與申請者、核准者等顯示用 TextBox 使用不同的 DataName。
- 將選擇結果套用到 TextBox 或所屬欄位的連動設定，記錄於 Remarks 與設計說明。

## Attachment width

- Attachment / MultiFile 生成時自動設定 `Width=100`，並以配置到的 Cell 寬度作為上傳區域。

## Control property overrides

- Semicolon-separated `PropertyName=value` entries in `Remarks` update existing template properties only. Unknown properties are ignored rather than invented.
- Examples: `ReadOnly=true; FieldText=${UserFullName}` and `Heading=h3; BackColor=#1976d2; ForeColor=#ffffff`.
- For AutoIncrement use `Prefix=ER-; LeadingZeros=8; StartValue=1; IncrementBy=1`.
- For Modern SubForm totals use `TotalFields=PaymentAmount`. Multiple child DataNames may be separated by `|`, `+`, or `,`.
- The generated form's `settings.noOfColumns` is the greatest top-level `CellEnd`. Construction lists must use the intended page column count, not always 10.

## Number and currency defaults

- `Number` 與 `Currency` 生成時預設設定 `TextAlign=right`。
- 含中文標籤的表單，若 Remarks 中沒有 `CurrencySymbol` 與 `CurrencySymbolPlacement`，預設設定 `CurrencySymbol=元`、`CurrencySymbolPlacement=suffix`。
- Remarks 的明確指定會覆寫預設值。`DecimalPlaces` 等小數設定不可從貨幣符號推測，應使用設計書或範本設定。

## Input disabled semantics

- TextBox、TextArea 等具有 ReadOnly Property 的 Control，以 `ReadOnly=true` 設為不可輸入。
- Date、DateTime、Time、CheckBox、Switch、RadioButton、DropdownList（ComboBox）沒有 ReadOnly Property，因此以 `Enabled=false` 設為不可輸入。
- 上述僅支援 Enabled 的 Control，若 Remarks 指定了 `ReadOnly=true` 或 `InputDisabled=true`，生成器會轉換成 `Enabled=false`。
- 要恢復為可輸入時，明確指定 `Enabled=true`。

## Formula

- Control Type 使用 `Formula`。
- 於 Remarks 記載 `Formula=<運算式>`、`FormulaTarget=<結果 Control 的 DataName>`、`FormulaEvent=<事件>`。
- 子表單的同一列以 `${Parent/Child:[this]}` 形式參照。
- 在 Columns 顯示中不顯示僅供計算的 Formula 時，指定 `ExcludeInColumnLayout=true`。
- 被排除的 Formula 不在 `Width Percentage` 與 `Width=100` 的範圍內。
