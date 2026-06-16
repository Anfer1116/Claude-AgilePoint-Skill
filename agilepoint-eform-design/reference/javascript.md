# eForm JavaScript

**寫任何 eForm JS 前,先 web_fetch 官方 method/event 清單確認名稱與簽章**(連結見 SKILL.md 工作流程)。

## 目錄
- 基本規則
- 避免使用 jQuery
- 兩個物件的分工:eFormEvents vs eFormHelper(務必先看)
- 事件:eFormEvents
- 內建 JavaScript Methods(eFormHelper)

## 兩個物件的分工:eFormEvents vs eFormHelper(務必先看)

AgilePoint eForm JS 有兩個不同的全域物件,**前綴用錯是最常見的坑**:

- **`eFormEvents`** → 用來**掛事件**(form 生命週期),例如 `eFormEvents.onFormLoadComplete = function(){...}`。
- **`eFormHelper`** → 用來**呼叫內建 method**(取值、設值、操作 subform 等),例如 `eFormHelper.getFieldValue(options, callback)`。

關鍵澄清:`eFormHelper` 這個物件本身是**正確且必要**的——method 一定要加 `eFormHelper.` 前綴。`eFormHelper.OnFormLoadCompleted` 之所以錯,不是因為 `eFormHelper` 錯,而是因為「把**事件**掛到 helper 上」這個用法錯;事件要掛在 `eFormEvents`。簡記:**事件 → eFormEvents,method → eFormHelper。**

## 基本規則

- 動手寫任何 eForm JS 前,先用 web_fetch 讀官方 method / event 清單,確認確切名稱與簽章再產出程式碼。
- 官方文件:
  - JavaScript Methods:`https://documentation.agilepoint.com/9011/developer/cloudjsMethodsIntro.html`
  - eForm Events:`https://documentation.agilepoint.com/9011/developer/cloudformEvents.html`

## 避免使用 jQuery

- 不要用 `$(...)`、`$(document).ready()`、jQuery 的 `.val()` 等語法。
- 一律改用原生 DOM API:`document.querySelector`、`document.querySelectorAll`、`element.value`、`element.style`、`element.addEventListener` 等。
- 原因:不應假設頁面載入了 jQuery;原生 DOM 更穩定、相依性低、跨環境一致。

## 事件:eFormEvents

事件類別為 `eFormEvents`,呼叫方式 `eFormEvents.[eventname]`。常用事件:`onFormLoadComplete`、`onBeforeSubmit`、`onEditRecord`、`OnBeforePrint`。**注意各事件大小寫不一致(例如 `onFormLoadComplete` 小駝峰、`OnBeforePrint` 大寫開頭)——此處依記憶列出,確切拼寫與大小寫一律以官方文件為準,寫前先 web_fetch 確認(連結見本檔「基本規則」)。**

正確寫法(eFormEvents + 原生 DOM):

```javascript
eFormEvents.onFormLoadComplete = function() {
  var addBtn = document.querySelector('[name="subFormV21"] .ap-fb-subFormAddRecordIcon');
  if (addBtn) { addBtn.value = '＋ 新增步驟'; }   // input 改文字用原生 .value

  // 選用 — 平台限制方案A:原生 DOM 把區塊 control 包成卡片框
  // (僅在客戶明確要卡片外框時才用,否則採預設的標題列分隔)
  // var a = document.getElementById('ctrlField_applicant_name');
  // var b = document.getElementById('ctrlField_applicant_dept');
  // var wrap = document.createElement('div');
  // wrap.className = 'ap-sec-body';
  // a.parentNode.insertBefore(wrap, a);
  // wrap.appendChild(a); wrap.appendChild(b);
};
```

常見錯誤:

- `eFormHelper.OnFormLoadCompleted` — 錯在「把事件掛到 helper」;事件要用 `eFormEvents.onFormLoadComplete`(注意 helper 物件本身在 method 呼叫時是正確的,見下節)。
- `$(document).ready(...)` / `$('...').val(...)` — jQuery,避免。
- 正確:事件用 `eFormEvents.onFormLoadComplete` + 原生 DOM;method 用 `eFormHelper.[method]` + callback。

## 內建 JavaScript Methods(eFormHelper)

所有內建 method 都掛在 `eFormHelper` 物件上,呼叫方式 `eFormHelper.[methodName](...)`。多數是**非同步、callback 式**:輸入一個 options 物件,結果透過 callback 的 `result` 物件回傳(含 `result.isSuccess` / `result.data` / `result.error`),**不是同步回傳值**。

官方提供如 `getFieldValue`、`setFieldValue`、`getFieldsValues`、`addRowsToSubform`、`deleteRowsFromSubForm`、`getSubFormData`、`navigateToSection`、`confirmMessage`、`showNotification`、`validateForm`、`saveForm`、`setFormHeader` 等。優先使用這些官方 helper 取值/操作,而非自己手刻 DOM。**使用前 web_fetch 確認該 method 的 options 參數與 callback 結構。**

範例:`getFieldValue`(官方確認簽章)。通常在事件內呼叫:

```javascript
eFormEvents.onFormLoadComplete = function () {
  var options = {};
  options.fieldId = 'applicant_name';   // 控制項 internal name
  // subform 用法:'Subform1/TextBox1'(全列)、'Subform1/TextBox1: [*]'、'Subform1/TextBox1: [rowindex]'(指定列)

  eFormHelper.getFieldValue(options, function (result) {
    if (result.isSuccess) {
      var value = result.data;          // 取得的欄位值
      console.log('applicant_name =', value);
    } else {
      console.log('getFieldValue error:', result.error);
    }
  });
};
```

注意:`getFieldValue` 是非同步的,值只在 callback 內可用——不要寫成 `var v = eFormHelper.getFieldValue(...)` 期待直接拿到回傳值。
