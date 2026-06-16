# Formula Control Import 規則

Formula Control 用於執行 Formula Builder 可表達的簡單計算。官方規格請參考 `https://documentation.agilepoint.com/9000/appbuilder/cloudformFormulaBuilder.html`。

## 生成要件

- 複製匯出範本的 `CalculatedField`。不可憑推測新建結構。
- eForm 設計書的 Control Type 使用 `Formula`。
- 將 `Remarks` 的 `Formula` 設定到 Formula Property。
- 將 `FormulaEvent` 設定到既有 Property。
- 若有 `FormulaTarget`，以 Formula 的 Rule 將計算值設定到目標 Control。
- 子表單內以 `[this]` 參照同一列的 Control。

範例：

```text
Formula=${sf_Estimate_Detail/ED_f_Unit_Price:[this]} * ${sf_Estimate_Detail/ED_n_Quantity:[this]}; FormulaTarget=ED_f_Line_Amount; FormulaEvent=change keyup; ExcludeInColumnLayout=true
```

## Columns 顯示

- 將僅供計算的 Formula 納入 `ChildControls`。
- 若為 `ExcludeInColumnLayout=true`，於父項的 `ExcludeFields` 以 `excludeInColumnLayout=true` 登錄。
- 被排除的 Formula 不是顯示欄，因此不在 `Width Percentage` 與 `Width=100` 的驗證範圍內。
- 僅要顯示的子 Control 才必須 `Width=100`。
- 驗證 Formula 的 System_ID、父項的 `ChildControls`／`ExcludeFields`，以及 Rule 的參照對象。
