# Import JSON 相容 Control

優先採用已在 AgilePoint eForm Import JSON 技能隨附範本中確認可複製的 Control。

## 提案規則

1. 以能滿足需求的已確認 Control 為第一方案。
2. 不自動提案未確認的 Control。
3. 若需要未確認的 Control，須註明屬 Import 未確認，並可能需手動施工。
4. 施工清單的 `Control Type` 直接使用下表的值。

## 已確認 Control

| 用途 | Control Type | 備註 |
|---|---|---|
| 顯示文字 | PlainText | 唯讀顯示 |
| 標題 | Heading | 標準標題 |
| 裝飾顯示 | RawHtml | 使用 inline style |
| 單行輸入 | TextBox | 對應必填／選填範本 |
| 多行輸入 | TextArea | 長文輸入 |
| 數值 | Number | 轉換為 NumericBox |
| 金額 | Currency | 轉換為 Money |
| 日期 | Date | 日期輸入 |
| 單選 | Dropdown | 必填 Options |
| 單選 | RadioButton | 必填 Options |
| 複選 | CheckBox | 必填業務需求的 Options。不沿用範例值 |
| 真偽切換 | Switch | 通常指定 1 個 Boolean 用 Option |
| 使用者選擇 | PeoplePicker | 僅單一使用者選擇。按鈕形狀，配置於對象欄旁 |
| 參照選擇 | Lookup | 由 ManualLookup 等複製 |
| 附件 | Attachment | 轉換為 MultiFile |
| 操作 | Button | Outcome 等也記錄到 Remarks |
| 自動採番 | AutoIncrement | 將 Prefix、LeadingZeros、StartValue、IncrementBy 記入 Remarks |
| 簡單計算 | Formula | 將 Formula Builder 公式、結果 Control、執行事件記入 Remarks |
| 輸入明細・行顯示 | SubForm11 | Subform Rows |
| 輸入明細・列顯示 | SubForm12 | Subform Columns |
| 表格・歷史 | DataGrid1 | 轉換為 KendoGrid |

## 不提案的 Control

- `SubForm`、`SubForm1`：legacy，禁止使用。
- DateTime、Tab、Accordion、Rich Label 等：未在隨附範本確認可直接生成，故排除於標準提案之外。

## 建議替代

| 需求 | 優先替代 |
|---|---|
| 日期時間 | 分開提案 `Date` 與 `Dropdown` 或 `TextBox`，並註明時刻側需驗證 |
| 說明文字 | `PlainText`，標題用 `Heading`，需裝飾時用 `RawHtml` |
| 分頁式資訊整理 | 用 RawHtml 標題與一般 Control 縱向配置 |
| 折疊 | 原則上不用，改用 RawHtml 標題分隔 |
| 可編輯明細 | `SubForm11` 或 `SubForm12` |
| 閱覽為主的一覽 | `DataGrid1` |

## 施工清單範例

| Control Type | Label | DataName | Required | Section | Row | CellStart | CellEnd | Options | Width Percentage | Visible / Hidden | Parent | Remarks |
|---|---|---|---|---|---:|---:|---:|---|---:|---|---|---|
| TextBox | 申請者名 | ApplicantName | true | 基本資訊 | 1 | 1 | 5 | | | Visible | | |
| Dropdown | 部門 | Department | true | 基本資訊 | 1 | 6 | 10 | 營業;開發;管理 | | Visible | | |
| SubForm12 | 明細 | ExpenseDetails | false | 明細 | 2 | 1 | 10 | | | Visible | | |
| TextBox | 品項 | ItemName | true | 明細 | 1 | 1 | 1 | | 50 | Visible | ExpenseDetails | |
| Currency | 金額 | Amount | true | 明細 | 1 | 2 | 2 | | 50 | Visible | ExpenseDetails | |
