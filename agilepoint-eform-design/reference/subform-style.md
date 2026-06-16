# 子表單樣式規範(實測確認)

子表單表格列外觀的完整施工規範。所有 selector 來自 eFormRender 實際 DOM dump,可直接貼入 eForm Builder CSS 區塊。

> **本檔只處理子表單的樣式。子表單與 AgilePoint Data Grid control(Telerik Controls tab)是兩個不同 control,用途與 JS API 皆不同。本檔的 selector(`ap-fb-subform-*`、`ap-fb-subFormRowWrapper` 等)全是子表單專屬 DOM,套不到 Data Grid。選用原則見 `platform-constraints.md`。子表單的正式 Control Type 為 `SubForm11`(顯示樣式「行」)與 `SubForm12`(顯示樣式「列」),legacy `SubForm` / `SubForm1` 不使用。**

---

## 目錄
- 容器定位(關鍵)
- 實測 DOM 結構
- 四條踩雷規則
- Display Style 選用
- 行/列選定規則(SubForm11 vs SubForm12)
- SubForm11/SubForm12 標準外觀
- TextBox 底線取捨(可編輯 vs 純文字展示)
- CSS 完整模板
- 殘留外框排查(Console)

---

## 容器定位(關鍵):用 `controlholdername`,不是 `name`

子表單的 internal name 出現在 **`controlholdername`** 屬性;`name` 屬性是系統產生值(如 `subFormV21`)。

**`[name="sf_items"]` 完全選不到任何東西**,必須用 `[controlholdername="sf_items"]`。

```css
/* ✅ 正確 */
[controlholdername="sf_items"] .ap-fb-subFormRowWrapper { ... }

/* ❌ 錯誤：name 是系統值，選不到 */
[name="sf_items"] .ap-fb-subFormRowWrapper { ... }
```

把 `sf_items` 換成實際 internal name(eForm Builder 設定的那個)。

---

## 實測 DOM 結構(Display Style=Columns)

```
[controlholdername="sf_items"] (.previewCtrlHolder, id=ctrlFieldN)  ← 最外層容器
└ .ap-fb-subform-control                                            ← 外框來源①
  └ .subFormContentWrapper                                          ← 外框來源②
    └ .ap-fb-subform-rowContentWrapper
      ├ .ap-fb-subform-layoutHeaderWrapper                          ← 表頭列
      │ └ .ap-fb-subColumnHeaderCell
      │   └ .ap-fb-subColumnHeaderCellContent                       ← 表頭欄位文字
      └ .ap-fb-subform-layoutContentWrapper  (id="sf_items-xxxxxxxx")
        └ .ap-fb-subFormRowWrapper.columnStructure                  ← 每筆 record 列
          ├ .ap-fb-subFormContentRowWrapper
          │ └ .ap-fb-subFormContentWrapper (width: calc(100% - 36px))
          │   └ .ap-fb-subCtrlPreviewRow
          │     └ .ap-fb-subCtrlPreviewCell                         ← 每格
          │       └ .ap-fb-subCtrlPreviewCtrlHolder → .control
          │         ├ label.alignLabel                              ← 格內欄位 label
          │         └ input.textInput.ap-textbox-default-field      ← 輸入框
          └ .ap-fb-subFormColumnActionButtonsWrapper (width: 36px)
            └ input.ap-fb-subFormColumnDeleteBtn                    ← 刪除按鈕
```

---

## 四條踩雷規則(務必遵守)

### 規則 1:外框是雙層,兩層都要清

外框來自 `.ap-fb-subform-control`(第一層)＋ `.subFormContentWrapper`(第二層),只清一層仍殘留。最外層 `.previewCtrlHolder` / `#ctrlFieldN` 視情況一併清。

```css
/* 兩層都要清，缺一不可 */
[controlholdername="sf_items"] .ap-fb-subform-control,
[controlholdername="sf_items"] .subFormContentWrapper {
  border: none !important;
  box-shadow: none !important;
}
```

### 規則 2:隱藏 `.alignLabel` 後,必須同時修 input 的 float

input 帶 inline style `width:80%; float:left; clear:both`(原本配合 label 排版用)。`.alignLabel` 設 `display:none` 後,input 的 float 會塌掉,**文字完全看不見**。必須同時覆寫:

```css
[controlholdername="sf_items"] .alignLabel {
  display: none !important;
}

/* ← 這段必須同時加，缺了文字會消失 */
[controlholdername="sf_items"] input.textInput.ap-textbox-default-field {
  float: none !important;
  clear: none !important;
  display: block !important;
  width: 95% !important;
}
```

### 規則 3:inline style 必須 `!important` 才壓得過

`width / float / clear` 寫在 input 的 inline `style` 屬性,CSS 優先級最高。沒有 `!important` 一律失效。

### 規則 4:Delete 按鈕禁用 `background` shorthand,只能用 `background-color`

AgilePoint 用 `background-image: url(data:image/svg+xml;base64,...)` 注入原生 SVG icon 到 `.ap-fb-subFormColumnDeleteBtn`。

CSS shorthand `background: transparent` **會同時覆寫 `background-image`**,導致 icon 消失。

```css
/* ❌ 錯誤：background shorthand 蓋掉 SVG icon */
.ap-fb-subFormColumnDeleteBtn {
  background: transparent !important;
}

/* ✅ 正確：只清背景色，保留 background-image（SVG icon） */
.ap-fb-subFormColumnDeleteBtn {
  background-color: transparent !important;
}
```

**此規則適用所有帶原生 SVG icon 的 AgilePoint 元素。**

---

## Display Style 選用

Display Style 在 eForm Builder → 子表單 → Edit → **Configure tab** 設定,非 CSS 控制。

| Display Style | Control Type | 外觀 | 適用情境 |
|---|---|---|---|
| **Rows** | `SubForm11` | 每筆獨立區塊/卡片,欄位在區塊內排列 | 欄位少、需逐筆詳細檢視 |
| **Columns** | `SubForm12` | 每筆一列、欄位橫排(本檔實測樣式) | 多筆明細、類表格瀏覽 |
| **Summary Columns** | — | 列表顯摘要、點擊彈窗填詳細 | 欄位多(7+)、明細筆數多 |

---

## 行/列選定規則(SubForm11 vs SubForm12)

設計新表單時,從需求與提供的畫面圖選擇顯示樣式,並簡短說明選定理由:

1. 有原圖或既有畫面時,**最優先採用其資訊結構**:
   - 共通欄標題下排列多筆明細的表格型 → 優先 `SubForm12`(顯示樣式「列」)。
   - 每筆記錄重複標籤、以卡片或輸入區塊縱向排列 → 優先 `SubForm11`(顯示樣式「行」)。
2. 要橫向比較多筆明細、重視一覽性與輸入速度 → 選「列(SubForm12)」。適合報價明細、費用明細、商品一覽。
3. 重視以 1 筆記錄為單位的內容確認、整體感、折疊、個別操作 → 選「行(SubForm11)」。
4. 確認項目數與畫面寬度:
   - 少量短項目、同一項目要輸入多列 → 適合「列」。
   - 有長文或寬度不一的項目、1 筆記錄內換行較易讀 → 適合「行」。
   - 項目過多 → 避免橫向塞滿,改用 Summary Columns 或另行設計。
5. 原圖與業務需求衝突時,不只以外觀重現決定,提出以操作性為優先的建議方案與理由。
6. 判斷材料不足時,先提建議方案,簡短說明行/列差異後確認。

---

## SubForm11/SubForm12 標準外觀

### SubForm11(顯示樣式「行」)

- 整個子表單以淺灰圓角框包圍。
- 外框上部工具列靠左放圓形的新增、複製、刪除按鈕;新增為藍色填滿,其他灰色框線。
- 每筆記錄縱向堆疊,記錄上部放淺灰操作帶。
- 操作帶右端放刪除、複製、折疊圖示。
- 記錄本文中各 Control 標籤在輸入欄上方,項目橫向並排。
- 輸入欄白背景、淺灰框、輕微圓角,focus 變藍框。
- 不加行號或自訂彩色行標題;不要把行顯示畫成帶欄名標題的表格(那是「列」)。
- 業務項目多到橫寬放不下時,1 筆記錄內換行,或重新檢討顯示樣式。不為 mockup 把輸入 Control 做進 RawHtml 內。

### SubForm12(顯示樣式「列」)

- 整個子表單以淺灰圓角框包圍。
- 外框上部工具列靠左放圓形的新增/上傳/下載按鈕;新增為藍色填滿,其他灰色框線。
- 表格開頭一列淺灰背景共通欄標題;必填項目標籤末端紅色 `*`。
- 標題下每筆記錄橫向一列,輸入 Control 白背景、淺灰框、輕微圓角。
- 各資料列右端放刪除、複製圖示;不顯示每列折疊操作帶。
- 有彙總值時,資料列下方加分隔線,於子表單框內最下方顯示合計。
- 欄寬依業務輸入內容分配,放不下時於子表單區域內橫向卷動。
- 不對每筆資料列重複各 Control 標籤;不要畫成每筆卡片或彩色行標題(那是「行」)。

---

## TextBox 底線取捨(可編輯 vs 純文字展示)

| 情境 | input 底線 | 額外設定 | 適用 |
|---|---|---|---|
| **可編輯表格**(使用者仍輸入/修改) | 保留 `border-bottom`,focus 變藍 | — | 入料區、可改明細 |
| **純文字展示**(唯讀/純呈現) | **完全不要 border** | 加 `pointer-events:none` | 審核檢視、列印、唯讀回顯 |

- 純展示目的是「像 HTML 純文字」,底線是「可編輯」暗示,兩者矛盾,**不應保留**。
- `pointer-events:none` 徹底斷掉使用者互動感;**可編輯版絕對不能加這行**。
- 唯讀回顯更正規的做法是在 eForm Builder 把欄位設成 **Read Only**(CSS 只處理視覺,control 本身仍可被 JS 寫值)。

---

## CSS 完整模板

把 `sf_items` 換成實際 controlholdername,`#ctrlField10` 換成實際 id。

```css
/* ══ 1. 清外框（含最外層 + 雙層 wrapper）══════════════════ */

#ctrlField10,
#ctrlField10 .control,
#ctrlField10 .ap-fb-subform-control,
[controlholdername="sf_items"].previewCtrlHolder,
[controlholdername="sf_items"] .subFormContentWrapper {
  border: none !important;
  box-shadow: none !important;
  outline: none !important;
  background: transparent !important;
  padding: 0 !important;
}

[controlholdername="sf_items"] .subFormContentWrapper,
[controlholdername="sf_items"] .ap-fb-subform-contentWrapper {
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  background: transparent !important;
}

[controlholdername="sf_items"] .ap-fb-subform-rowContentWrapper {
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
}

/* ══ 2. 表頭列（深藍底白字）══════════════════════════════ */

[controlholdername="sf_items"] .ap-fb-subform-layoutHeaderWrapper {
  background: #1b3a6b !important;
  border-radius: 4px 4px 0 0 !important;
  padding: 0 !important;
}

[controlholdername="sf_items"] .ap-fb-subColumnHeaderCell {
  padding: 8px 10px !important;
}

[controlholdername="sf_items"] .ap-fb-subColumnHeaderCellContent {
  color: #ffffff !important;
  font-size: 11.5px !important;
  font-weight: 700 !important;
  font-family: 'Segoe UI', Arial, sans-serif !important;
}

/* ══ 3. record 列：去卡片框、底線、奇偶底色 ══════════════ */

[controlholdername="sf_items"] .ap-fb-subFormRowWrapper {
  border: none !important;
  border-bottom: 1px solid #e5e7eb !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  margin: 0 !important;
  padding: 4px 0 !important;
  background: transparent !important;
}

[controlholdername="sf_items"] .ap-fb-subFormRowWrapper:nth-child(odd) {
  background: #f8fafd !important;
}
[controlholdername="sf_items"] .ap-fb-subFormRowWrapper:nth-child(even) {
  background: #ffffff !important;
}

/* ══ 4. 隱藏格內 label（規則2：必須同時修 input float）══ */

[controlholdername="sf_items"] .alignLabel {
  display: none !important;
}

/* ══ 5a. TextBox【可編輯版】：底線提示 + 修 float ════════ */

[controlholdername="sf_items"] input.textInput.ap-textbox-default-field {
  border: none !important;
  border-bottom: 1px solid #e5e7eb !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  background: transparent !important;
  outline: none !important;
  font-size: 13px !important;
  color: #111827 !important;
  font-family: 'Segoe UI', Arial, sans-serif !important;
  padding: 4px 6px !important;
  height: auto !important;
  float: none !important;       /* 規則2：必填 */
  clear: none !important;       /* 規則2：必填 */
  display: block !important;    /* 規則2：必填 */
  width: 95% !important;        /* 規則2：必填，需 !important */
  margin: 0 !important;
}

[controlholdername="sf_items"] input.textInput.ap-textbox-default-field:focus {
  border-bottom: 1.5px solid #2563b0 !important;
}

/* ══ 5b. TextBox【純文字展示版】：完全無框（取代 5a）══════
   唯讀展示用；可編輯版請使用 5a，不可同時存在兩段

[controlholdername="sf_items"] input.textInput.ap-textbox-default-field {
  border: none !important;
  border-bottom: none !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  background: transparent !important;
  outline: none !important;
  font-size: 13px !important;
  color: #111827 !important;
  font-family: 'Segoe UI', Arial, sans-serif !important;
  padding: 4px 6px !important;
  height: auto !important;
  float: none !important;
  clear: none !important;
  display: block !important;
  width: 95% !important;
  margin: 0 !important;
  pointer-events: none !important;
  cursor: default !important;
}
══════════════════════════════════════════════════════════ */

/* ══ 6. 每格 .control：清除 float 塌陷影響 ══════════════ */

[controlholdername="sf_items"] .ap-fb-subCtrlPreviewCtrlHolder .control {
  overflow: visible !important;
  min-height: 32px !important;
}

/* ══ 7. Delete 按鈕：保留原生 SVG icon（規則4）══════════
   ⚠️ 只用 background-color，禁用 background shorthand
   background shorthand 會覆寫 background-image → SVG icon 消失  */

[controlholdername="sf_items"] .ap-fb-subFormColumnDeleteBtn {
  background-color: transparent !important;  /* ✅ 只清背景色，SVG icon 保留 */
  border: none !important;
  box-shadow: none !important;
  opacity: 1 !important;
  visibility: visible !important;
  cursor: pointer !important;
  width: 20px !important;
  min-width: 20px !important;
  height: 20px !important;
  padding: 0 !important;
  display: inline-block !important;
}

[controlholdername="sf_items"] .ap-fb-subFormColumnDeleteBtn:hover {
  background-color: #fef2f2 !important;
}

/* ══ 8. Delete 按鈕容器對齊 ══════════════════════════════ */

[controlholdername="sf_items"] .ap-fb-subFormColumnActionButtonsWrapper {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
}
```

---

## 殘留外框排查(Console)

CSS 貼入後若仍有殘留外框,執行以下程式碼找出哪層還有 border:

```javascript
// 從容器往上找有 border 的層
var el = document.querySelector('[controlholdername="sf_items"]');
while (el && el !== document.body) {
  var s = window.getComputedStyle(el);
  if (s.borderTopWidth !== '0px') {
    console.log(el.tagName, '|', el.className, '| border:', s.border);
  }
  el = el.parentElement;
}

// 確認 Delete 按鈕的 background-image 是否還在（應為 url(data:...)）
var delBtn = document.querySelector('[controlholdername="sf_items"] .ap-fb-subFormColumnDeleteBtn');
if (delBtn) {
  console.log('background-image:', window.getComputedStyle(delBtn).backgroundImage);
} else {
  console.log('delBtn 找不到 — 請先新增至少一列後再執行');
}
```
