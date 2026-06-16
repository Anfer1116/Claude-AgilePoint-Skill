# Formula Control 設計規則

Formula Control 用於在 eForm 上進行四則運算、比較、邏輯運算、函式等簡單計算。金額、數量、單價、稅額、合計、日期差等可不使用 JavaScript、改以 Formula Builder 表達的計算，為優先對象。

官方參照：`https://documentation.agilepoint.com/9000/appbuilder/cloudformFormulaBuilder.html`

## 基本規則

- Formula 是執行計算的 Control，不設計為使用者輸入欄。
- 公式中可使用表單 Control、流程資料變數、運算子、Formula Builder 函式。
- 運算子可使用 `+ - * / % <= < >= > != = && ||`。
- 代表性函式有 `sum`、`avg`、`if`、`decimal`、`max`、`min`、`round`、`floor`、`trunc`、`abs`、`datediff` 等。可用版本請在官方資料確認。
- 簡單計算能以 Formula 實現時，不把自訂 JavaScript 當作第一選擇。

## 子表單內的行計算

要參照子表單同一列時使用 `[this]`。

例：

```text
${sf_Estimate_Detail/ED_f_Unit_Price:[this]} * ${sf_Estimate_Detail/ED_n_Quantity:[this]}
```

若另有 Control 用來顯示／儲存計算結果，則用 Formula 的 Rule 對同一列的目標 Control 設值。

```text
計算 Control: ED_f_Line_Amount_Formula
結果 Control: ED_f_Line_Amount
```

## 在 Columns 顯示時的處理

- 計算專用 Formula 納入父子表單的 `ChildControls`。
- 因不在畫面欄顯示，於 `ExcludeFields` 設 `excludeInColumnLayout=true`。
- 被排除的 Formula 不是顯示欄，故不要求欄寬 `Width Percentage` 或輸入框 `Width=100`。
- 使 Formula 的 System_ID、`ChildControls`、`ExcludeFields`、Rule 的參照對象一致。
- 顯示與彙總對象使用結果 Control。不把 Formula Control 本身當作合計欄顯示。

## eForm 設計書

使用 Formula 時，除 Control Type、DataName、Parent 外，將以下記入 Remarks。

```text
Formula=${sf_Estimate_Detail/ED_f_Unit_Price:[this]} * ${sf_Estimate_Detail/ED_n_Quantity:[this]}; FormulaTarget=ED_f_Line_Amount; FormulaEvent=change keyup; ExcludeInColumnLayout=true
```

不省略 Formula 的公式、結果 Control、執行事件、排除設定。
