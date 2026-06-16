# eForm 設計書輸出格式 + Debug

eForm 設計書(也稱施工清單)以 Excel 製作,優先採 Import 相容欄位,讓後續可生成 Import JSON。檔名 `outputs/<表單名>_eForm設計書.xlsx`。

## Excel 分頁構成

原則上依此順序:`畫面項目一覽`、`Import Spec`、`RawHtml 內容`、`override CSS`、`製作條件`;需要 JavaScript 時加 `eForm JavaScript`。若工作區有 `standards/<範例>_eForm設計書_版面範例.xlsx`,格式可參考它(命名仍以命名標準檔為正本)。

### 1. Import Spec(機器可讀,逐 control 一列)

Import JSON 生成的輸入分頁。1 個 control 一列。

欄位:`Control Type | Label | DataName | Required | Section | eForm Section | Row | CellStart | CellEnd | Options | Width Percentage | Visible / Hidden | Parent | Remarks`

- `Control Type` 用 `reference/import-json-compatibility.md` 的正式別名,不寫中文名稱。
- `DataName` 為表單內唯一的英數字與底線,且符合 `reference/naming-and-workbook-standard.md` 命名規則。
- `Section` = 畫面內群組名(如「基本資訊」「申請內容」),用來整理 RawHtml 標題,**不轉成 eForm 的 Tab Section**。
- `eForm Section` = AgilePoint 上實際的 Tab / 精靈 Section 名。**單畫面表單全列統一 `Section 1`**,僅在明確要求多 Tab 時才分值。
- `Row` 從 1 起算;`CellStart` / `CellEnd` 為選定 Column Layout 內的整數。全幅 control 用 `CellStart=1, CellEnd=<總欄數>`。
- 選擇類(Dropdown/RadioButton/CheckBox)的選項以分號分隔記入 `Options`。
- 子表單/DataGrid 子項目務必在 `Parent` 填父 control 的 `DataName`;子表單/DataGrid 欄寬填 `Width Percentage`。
- 唯讀、預設值、標題色、按鈕 outcome、資料來源等 Import 不直接解讀的資訊記入 `Remarks`(用既有 Property 名,如 `ReadOnly=true; FieldText=${UserFullName}`;DataGrid 親可記 `PageSize=20; AllowAdding=false`),並註明另需手動設定。

### 2. 畫面項目一覽(給人看,放最前)

人類審查用首頁分頁。記中文的項目種別、目的、資料來源、唯讀/自動設定、驗證、按鈕 outcome、手動設定事項;以 Import Spec 的 `DataName` 為鍵對應。

可讀性:凍結標題列、表格分頁開篩選、長文(Remarks/HTML/CSS/手動設定)自動換行加寬、標題列深底白字粗體、加 `No` 連號欄、設框線與適當行高。

### 3. RawHtml 內容分頁(必備,不可省)

**規則:凡是 mockup 用到 RawHtml(Banner、區塊標題列、進度條、總額條等),設計書一定要有一個獨立「RawHtml 內容」分頁,逐塊放可直接貼入 eForm Builder 的完整 inline-style HTML。**

- 為什麼獨立分頁:RawHtml 樣式因 iframe 隔離只能 inline,這段「CSS」內嵌在 HTML 內,必須跟 HTML 一起交付;一段 Banner 有十幾行,塞進主清單某一欄會被壓成一句話帶過(常見偷懶失誤),故一律獨立分頁逐塊列出。
- 每塊一列:`RawHtml 區塊名稱 | 可貼內容(HTML 含 inline style)`。
- 末尾加備註列:標題列與 control 如何堆疊、`&` 在 HTML 內寫成 `&amp;`、換配色要改哪些 inline 色碼。

### 4. override CSS(可直接貼入)

放另一個分頁或獨立 `.css` 檔。**只放非 RawHtml control 的樣式**(按鈕 input.Button、Kendo input、子表單列表/彈窗等)。

**邊界(避免雙重來源):RawHtml 的 inline 樣式只進「RawHtml 內容」分頁;其他 control 的樣式只進 override CSS。兩邊不重複放色碼,否則改色易不同步。** override CSS 若要提到 Banner/標題列,只用註解「見 RawHtml 內容分頁」**引用**,不複製內容。

### 5. eForm JavaScript(需要時)

獨立 `.js` 檔或分頁。需官方確認的 API,用註解明示「已確認/未確認」。

## 完成前交叉檢查(務必跑過)

產完設計書與 CSS/JS 後,逐項確認,任一項不過就回頭補:

1. **無斷引用**:override CSS / JS 內若寫了「見 RawHtml 內容分頁 / 見設計書」,該分頁就**必須真的有對應內容**;反向也檢查 RawHtml 內容分頁每塊主清單都有對應列。
2. **RawHtml 內容齊全**:mockup 裡每一塊 RawHtml 在「RawHtml 內容」分頁都有可貼 HTML,沒有只剩一句描述的。
3. **樣式來源唯一**:同一塊色碼不同時出現在 RawHtml 分頁與 override CSS;RawHtml→inline,其他→override CSS。
4. **Internal Name 一致**:JS/CSS 內引用的 internal name(子表單 name、欄位 DataName、按鈕 id)與設計書一致。
5. **配色一致**:設計書配色註記、override CSS 色碼、RawHtml inline 色碼為同一套(預設或選定方案)。
6. **(若做 HTML mockup)** 用瀏覽器確認文字溢出、重疊、對選定 Column Layout 的欄位破版。
7. **Import 相容**:Import Spec 每個 `Control Type` 都在 `import-json-compatibility.md` 對照表內。
8. **DataName 無空白/重複**,且全部符合 `naming-and-workbook-standard.md` 命名規則。
9. **子表單/DataGrid 每個子項目都有有效的 `Parent`**。
10. **`Row` / `CellStart` / `CellEnd` 不省略、不依賴預設配置**。
11. **單畫面表單 `eForm Section` 只有一種**,沒有按畫面內 RawHtml 標題去切 Tab。
12. **Formula 欄**(若有)在 Remarks 記了公式、結果 Control、執行事件、子表單列排除設定(見 `formula-control.md`)。

## Console / Claude in Chrome debug 片段

```javascript
// RawHtml 數量與內容
document.querySelectorAll('.rawHtmlIframe').length;
document.querySelectorAll('.rawHtmlIframe')[0].innerHTML;

// CSS 是否注入
document.getElementById('dynamicCss').innerText.substring(0, 200);

// 按鈕真實結構
document.querySelectorAll('input.Button').forEach(function(el){ console.log(el.id, el.value); });

// 子表單 name / controlholdername
document.querySelectorAll('[controlholdername]').forEach(function(el){
  console.log('controlholdername:', el.getAttribute('controlholdername'));
});

// 子表單列表/彈窗實際 class(驗證 Summary Columns selector 用)
var sf = document.querySelector('[name="subFormExpense"]'); // 換成實際 name
if (sf) { console.log(sf.querySelector('table') && sf.querySelector('table').className); }
document.querySelectorAll('.k-window-titlebar').forEach(function(el){ console.log('popup titlebar:', el.className); });
```

全頁截圖:DevTools → Ctrl+Shift+P → 輸入 "Capture full size screenshot"。
