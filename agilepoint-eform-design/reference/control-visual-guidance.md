# eForm 標準 Control 的 mockup 表現

eForm Builder 的標準 Control 一覽畫面，作為判斷 mockup 中可實作外觀與配置的參照資料。畫面內的標籤名稱、初始值、`Option 1～3` 是 Control 的顯示範例，不是業務規格。

## 基本表現

- TextBox、Number、Currency、Date、Dropdown：優先採用標籤在上、輸入框在下的標準表現。
- TextArea、Attachment、子表單、DataGrid：確保所需輸入面積，考慮跨整個頁面欄的配置。
- Heading：能以 eForm 標準 Heading 重現的標題，優先用 Heading 而非 RawHtml。背景色、文字色、層級用 Remarks 的既有 Property 指定。
- Button、PeoplePicker：以 eForm 標準的藍色圓角按鈕表現為基準。
- 子表單的 Rows／Columns、DataGrid：把標準的新增、複製、刪除、分頁位置反映到 mockup。`SubForm11` 的顯示樣式「行」以上部工具列、記錄上方的淺灰操作帶、右端的刪除／複製／折疊、附標籤的橫向並排輸入來表現。`SubForm12` 的顯示樣式「列」以上部工具列、共通欄標題、橫向並排的資料列、右端的刪除／複製、框內下方的彙總來表現。不加自訂的彩色行標題或行號。

## 選擇 Control

- Switch：通常為單一真偽選擇。顯示文字與儲存值依需求決定。
- RadioButton：從多個候選中選 1 個的用途。候選數依需求。
- CheckBox：可選多個候選的用途。候選數依需求。
- Dropdown：用於選項較多的單選。
- 不把標準範例的 `Option 1`、`Option 2`、`Option 3` 複製到施工清單或 Import JSON。

## PeoplePicker

- 與系統側使用者資訊連動的、按鈕形狀的單一使用者選擇 Control。
- 點擊後顯示使用者一覽，選擇 1 人。
- 與申請者名、簽核者名等顯示用 TextBox 分離，配置於對象欄旁邊或正下方。
- 若選擇後要把姓名、所屬等自動設定到其他 Control，將目標 DataName 與連動方式記入設計說明／Remarks。
- 不設計為多使用者選擇 Control。
