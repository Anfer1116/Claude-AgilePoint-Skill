# AgilePoint Japan eForm Standards

設計、生成 AgilePoint eForm 時，包含 DataName 在內的命名一律套用以下規則。

- `AgilePoint_Naming_Standards_v1.1.xlsx`：DataName 等命名規則
- `AgilePoint_eForm_Standards_v1.1.docx`：eForm 設計標準
- `eForm_design_book_layout_sample.xlsx`（經費核銷 版面範例）：可讀性與分頁構成的參考範例。DataName 務必以 v1.1 規則重新驗證

規則間有差異時，以直接定義該對象的資料為優先。DataName 以 Excel 的命名規則為優先。

`Reserved Names` 是 AgilePoint 的系統變數名，不可用於畫面 Control 的內部名。起單人顯示 TextBox 的內部名用 `s_Initiator_Name`，若要初始顯示登入者全名，設定 `FieldText=${UserFullName}`。

新的設計 Excel 一律命名為 `<表單名>_eForm設計書.xlsx`，不使用 `_施工リスト.xlsx` 與 `_eForm設定書.xlsx`。

v1.1 將顯示專用 Control 與輸入項目區分：Heading 用 `hdr_`、Label／PlainText 用 `lbl_`、Button 用 `btn_`、Image 用 `img_`、RawHtml 用 `html_`，`sec_` 只用於實際的 eForm Section。
