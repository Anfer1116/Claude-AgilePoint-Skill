# DataName 命名與 eForm 設計書標準

## 正本來源

建立 DataName 之前,先從工作區讀取下列檔案:

- `standards/AgilePoint_Naming_Standards_v1.1.xlsx`
- `standards/AgilePoint_eForm_Standards_v1.1.docx`

以 Excel 取得資料型別前綴、子表單縮寫、DataGrid 範例、保留名稱;以 Word 取得物件命名模式。兩者不一致時,採用直接定義該命名物件的檔案。**找不到標準檔時,不可憑推測命名,須明確向使用者註明。**

## 核心命名模式

- 欄位:`[datatype]_[field]`,例如 `s_Request_Title`。
- eForm Section:`sec_[name]`(只用於實際的 AgilePoint eForm Section/Tab)。
- Tab:`tab_[name]`。
- Heading / Header:`hdr_[name]`。
- Label / PlainText:`lbl_[name]`。
- Button:`btn_[action]`。
- Image:`img_[name]`。
- HTML / RawHtml:`html_[name]`。
- 子表單(Subform):`sf_[name]`。
- 子表單欄位:`[SFAbbr]_[datatype]_[field]`,例如 `ED_f_Amount`。
- DataGrid:`dg_[name]`。
- DataGrid 欄:`DG[Abbr][Field]`(僅英數字、以字母開頭)。
- Process variable:`pf_[name]`。
- Shared variable:`g[type]_[name]`。
- Data entity:CamelCase。

**保留名稱**:Excel 標準中列出的保留名稱是 AgilePoint 系統變數名,**不可當 eForm Control 的 DataName**(internal name 必須唯一、不得與系統變數衝突)。請改用一般具型別的 Control 名。例如發起人 TextBox 用 `s_Initiator_Name`,並設 `FieldText=${UserFullName}` 初始顯示登入者全名。

**顯示專用 control 不加資料型別前綴**;絕不把 `sec_` 用於頁面內顯示的 Heading(那是 `hdr_`)。

## 子表單縮寫(SFAbbr)推導

子表單子項目的 `SFAbbr` 不用固定值或業務名推測,而是由父子表單的 DataName 生成:

1. 去掉父 DataName 的 `sf_`。
2. 將剩餘各以底線分隔的單字取首字母大寫後串接。
3. 子項目以 `[SFAbbr]_[datatype]_[field]` 命名。

例:
- `sf_Estimate_Detail` → `Estimate_Detail` → `ED` → `ED_s_Item_Name`
- `sf_Order_Detail` → `Order_Detail` → `OD` → `OD_n_Qty`
- `sf_Expense_Report_Detail` → `Expense_Report_Detail` → `ERD` → `ERD_f_Amount`

若縮寫無法唯一識別父子表單,不省略單字、加首字母使其唯一。父 DataName、子項目前綴、`Parent`、計算式、`TotalFields` 都使用相同縮寫。

## eForm 設計書(workbook)

- 設計書存為 `outputs/<表單名>_eForm設計書.xlsx`(新輸出不再用 `_施工清單.xlsx`)。
- 若有 `standards/<範例>_eForm設計書_版面範例.xlsx`,僅供版面與可讀性參考;DataName 仍以命名標準檔為正本。
- 分頁順序、Import Spec 欄位、可讀性設定見 `output-and-debug.md`。
- 凍結標題列、表格分頁開篩選、長文自動換行、採用實用欄寬、標題列用可區別的樣式。
