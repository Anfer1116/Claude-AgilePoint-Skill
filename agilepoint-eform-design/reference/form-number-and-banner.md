# 單號取號與 Banner 顯示(取號架構模式 + 隱藏 Textbox + 跨 iframe JS)

> 本檔核心是**取號的架構模式**(在哪一端取號、何時取、金鑰怎麼不外洩),Banner 顯示只是其中的呈現環節。決定取號方式前先讀「為什麼 beforeSubmit + 外部 REST 取號是反模式」一段。

## 角色分工（兩情境共用）

| 角色 | 元件 | 職責 |
|---|---|---|
| 真實來源 | 隱藏 eForm Textbox `form_no` | 寫入單號；提交時帶走；對應 Custom Attribute。**唯一可信值。** |
| 顯示 | Banner RawHtml 內 `<span id="bannerFormNo">` | 純展示，不綁資料、不自己更新。 |
| 橋 | eForm JS | 把 `form_no` 的值跨 iframe 推進 span。 |

## 為什麼「beforeSubmit + 外部 REST 取號」是反模式（先讀）

`onBeforeSubmit` 回 `true` 表單就送出，是**同步閘門**；外部 REST 是**非同步**。兩者衝突：

- 不等 REST 就 `return true` → 表單已送出、號還沒到，`form_no` 存進 Custom Attribute 是空值。
- 想等 REST 回來再送 → 要「先擋下這次送出、callback 拿到號再用 JS 觸發送出」，在 AgilePoint 前端事件裡又脆又易重複送出。
- 且**前端直接打外部 REST = endpoint/金鑰暴露在瀏覽器**，可被重複呼叫狂取號。

**結論：取號不要放前端 beforeSubmit。** 兩個正解見下。

---

## 情境一（建議）：流程端呼叫 REST 取號，前端只顯示

### 時序
1. 使用者送出 → `onBeforeSubmit` 只做驗證/把關，`form_no` 維持空，`return true`。**前端不碰 REST。**
2. 進流程 → 第一個 activity 用 AgilePoint HTTP/REST 連接器（或 stored procedure 包一層）呼叫外部 REST 取號。
3. 號寫進 `form_no` 對應的 **Custom Attribute**。
4. 下一個 Task Form 載入 → `onFormLoadComplete` 把號跨 iframe 推進 Banner。

### 優點
REST 在伺服器端呼叫（不外洩）、時序乾淨（流程循序）、不撞號不空號、不耗號（送出才取）。前端 JS 只當「顯示者」。

### Banner RawHtml（顯示端，預留 id）
```html
<div style="background:linear-gradient(135deg,#1b5e3b 0%,#2f8f5b 100%);padding:16px 22px;display:flex;align-items:center;justify-content:space-between;border-radius:8px 8px 0 0;">
  <div>
    <div style="color:#fff;font-size:17px;font-weight:700;">請款單</div>
    <div style="color:#a9e0c2;font-size:11px;margin-top:3px;">Expense Reimbursement</div>
  </div>
  <div style="text-align:right;">
    <div style="color:#a9e0c2;font-size:11px;">單號 <span id="bannerFormNo">（草稿，送出後產生）</span></div>
    <div style="display:inline-flex;align-items:center;background:rgba(255,255,255,0.18);border:1px solid rgba(255,255,255,0.35);color:#fff;font-size:11px;font-weight:600;padding:3px 12px;border-radius:20px;margin-top:5px;">● 草稿 Draft</div>
  </div>
</div>
```

### eForm JS
```javascript
/* 跨 iframe 找 Banner 裡的 span。RawHtml 在 .rawHtmlIframe iframe 內，
   主 document 抓不到，要進每個 iframe 的 contentDocument 找 #bannerFormNo。 */
function setBannerFormNo(text) {
  var frames = document.querySelectorAll('iframe');
  for (var i = 0; i < frames.length; i++) {
    var doc;
    try { doc = frames[i].contentDocument || frames[i].contentWindow.document; }
    catch (e) { continue; }              // 跨網域 iframe 會丟錯，略過
    if (!doc) continue;
    var span = doc.getElementById('bannerFormNo');
    if (span) { span.textContent = text; return true; }
  }
  return false;
}

eFormEvents.onFormLoadComplete = function () {
  eFormHelper.getFieldValue({ fieldId: 'form_no' }, function (result) {
    if (result.isSuccess && result.data) {
      if (!setBannerFormNo(result.data)) {           // iframe 偶爾較晚 render
        setTimeout(function () { setBannerFormNo(result.data); }, 300);
      }
    }
    // 沒號 → 保留占位字
  });
};

eFormEvents.onBeforeSubmit = function () {
  // 只把關/驗證，不取號、不更新 Banner、不碰 REST
  return true;
};
```

### 流程端（AgilePoint）
- 送出後第一個 activity 用 HTTP/REST 連接器呼叫外部取號 API；認證金鑰存在流程/伺服器設定，不進前端。
- 回來的號寫回 `form_no` 的 Custom Attribute。
- 建議加重試/逾時與失敗分支（REST 掛了要有 fallback，例如暫存待補號）。

---

## 情境二：載入時取號（同張表單即時顯示，代價是耗號）

只有在「使用者送出前就要看到號」的硬需求才用。

### 時序
1. `onFormLoadComplete` 呼叫取號 → 寫進 `form_no` → 推 Banner。
2. 送出時 `form_no` 已有值，照常存 Custom Attribute。

### 重要：仍不建議前端直接打外部 REST
即使是載入取號，也應透過**流程端/伺服器 proxy**取號（例如 AgilePoint 自訂 REST 端點代呼叫外部 API），避免 endpoint/金鑰外洩。下方 `fetch` 是「呼叫自家 proxy」的示意，不是直接打外部 API。

### eForm JS
```javascript
function setBannerFormNo(text) { /* 同情境一 */
  var frames = document.querySelectorAll('iframe');
  for (var i=0;i<frames.length;i++){ var doc;
    try{ doc=frames[i].contentDocument||frames[i].contentWindow.document; }catch(e){ continue; }
    if(!doc) continue; var s=doc.getElementById('bannerFormNo');
    if(s){ s.textContent=text; return true; } }
  return false;
}

eFormEvents.onFormLoadComplete = function () {
  // 先看是否已有號（退回重送 / 已取過），有就直接顯示，避免重複取號
  eFormHelper.getFieldValue({ fieldId: 'form_no' }, function (r) {
    if (r.isSuccess && r.data) {
      setBannerFormNo(r.data) || setTimeout(function(){ setBannerFormNo(r.data); }, 300);
      return;
    }
    // 沒號 → 跟自家 proxy 取一個
    fetch('/your-internal-proxy/getFormNo', { method: 'POST' })
      .then(function (res) { return res.json(); })
      .then(function (data) {
        var no = data.formNo;
        eFormHelper.setFieldValue({ fieldId: 'form_no', value: no }, function () {});
        setBannerFormNo(no) || setTimeout(function(){ setBannerFormNo(no); }, 300);
      })
      .catch(function (e) { console.log('取號失敗', e); /* 保留占位字 */ });
  });
};
```

### 代價（務必接受再用）
開表單就佔號 → 使用者沒送出也耗號、會跳號；需要防連點重複取號（上面用「先查既有值」擋一部分）。

---

## 隱藏載體欄位的正確藏法（兩情境共用）

**用原生 Visible=false（或直接用 Hidden form control），不要用 CSS `display:none`。**

- AgilePoint control 原生有 **Visible 屬性**，設 false 由 eForm render 自動隱藏，這是平台機制，比 CSS 硬藏乾淨。
- **Visible=false 的 control，值會參與提交**（拿來當單號載體沒問題，不會掉值）。
- **但值必須用 `eFormHelper.setFieldValue` 寫入才有效** —— 不要靠 DOM 直接塞 `.value`，也不要靠 auto-lookup 設隱藏欄位然後指望它自己提交（這正是某些「隱藏值沒進 schema」案例的根因：值的寫入方式不對，而非「隱藏」本身）。
- 流程端寫值（情境一）則透過 Custom Attribute / 流程變數綁定，提交時帶入。

**一句話：載體欄位 Visible=false 即可，值一律走 `setFieldValue` 或流程端綁定。**

## 驗證（Console）
```javascript
document.querySelectorAll('iframe').forEach(function(f){
  try { var s=(f.contentDocument||f.contentWindow.document).getElementById('bannerFormNo');
        if(s) console.log('bannerFormNo =', s.textContent); } catch(e){}
});
eFormHelper.getFieldValue({ fieldId:'form_no' }, function(r){ console.log('form_no =', r.data); });
```

## 信心標註
- **已確認**：Visible=false 的 control 值會參與提交，前提是值用 `eFormHelper.setFieldValue` 寫入。
- **未實測（推斷）**：跨 iframe 逐一找 span 的寫法，不同 NX 版本 RawHtml iframe 結構可能不同。上線前用上方 Console 片段確認 span 抓得到。
