# 配色與 override CSS(實測 selector,可直接貼入)

## 目錄
- 配色表
- CSS 注入位置與驗證
- 按鈕 input.Button
- Column Layout 內按鈕位置補正(controlholdername)
- 子表單新增按鈕
- 子表單表格佈局(Display Style:Columns / Summary Columns)
- 子表單表格列外觀樣式 → 見 `subform-style.md`
- Kendo input / focus / readonly

## 配色表

此為**預設配色方案**。若使用者要求「重新設計配色」,改用自行設計的方案(見 SKILL.md「配色模式」),定案後再回到本檔用下方 selector 套入選定色碼。

| 用途 | 色碼 |
|---|---|
| 主色 / 標題列 / active | `#1b3a6b` |
| 主色漸層終點 | `#2563b0` |
| 次要標題列 | `#374151` |
| 核准 / 成功 | `#1d9e75` |
| 成功色-深(進度條 done 文字 / Banner 綠漸層起點) | `#1b5e3b` |
| 成功色漸層終點(Banner 綠版) | `#2f8f5b` |
| 拒絕 / 危險 | `#dc2626` |
| 儲存 / 中性 | `#6b7280` |
| 撤回 / 次要 | `#9ca3af` |
| 邊框 | `#dde1e7` / `#e5e7eb` |
| 畫布背景 | `#f0f0f0` |
| 唯讀欄位底 | `#f3f4f6` |
| 字體 | `'Segoe UI', Arial, sans-serif` |

## CSS 注入位置與驗證

注入位置:CSS → eForm Builder CSS 區塊(render 後注入 `<style id="dynamicCss">`)。
驗證:Console 執行 `document.getElementById('dynamicCss').innerText`。

## 按鈕 input.Button

實測:按鈕是 `<input type="button" class="Button">`,不是 k-button。`all: unset` 先清掉 Kendo 繼承樣式再重設,背景色一定加 `!important`。

```css
input.Button {
  all: unset !important;
  display: inline-block !important;
  font-family: 'Segoe UI', Arial, sans-serif !important;
  font-size: 13px !important; font-weight: 700 !important;
  padding: 10px 24px !important; border-radius: 4px !important;
  cursor: pointer !important; white-space: nowrap !important;
  line-height: 1 !important; min-width: unset !important;
}
#btn_submit     { background-color: #1b3a6b !important; color: #fff !important; }
#btn_save_draft { background-color: #6b7280 !important; color: #fff !important; }
#btn_reject     { background-color: #dc2626 !important; color: #fff !important; }
```

## Column Layout 內按鈕位置補正(controlholdername)

`TextAlign=right` 或 `RightToLeft=true` 是按鈕內部的顯示/方向設定,**不會移動 Column Layout 上的 Control 容器本身**。當僅靠標準配置會讓按鈕群分離時(例如 2 欄表單要把第 1 欄的「取消」往右靠到接近第 2 欄的「登錄」),用 `controlholdername` 指定外層容器來補正位置。

```css
[controlholdername="btn_Cancel"] {
  position: relative !important;
  left: 90% !important;
}
```

- selector 用對應設計書 DataName 的 `controlholdername`,不要用 Designer 內部連號名。
- `position: relative` 保留原本在 Column Layout 上的領域,`left` 只把顯示位置往右移。
- `left` 比例依欄寬、按鈕寬、相鄰按鈕間距邊看畫面邊調(範例 2 欄報價表單用 `90%`)。
- 窄寬度也要確認重疊、超出畫面、按鈕順序;必要時用 media query 把位移量還原。

```css
@media (max-width: 768px) {
  [controlholdername="btn_Cancel"] {
    left: 0 !important;
  }
}
```

此法只用於例外性位置補正。一般項目版面仍以 Column Layout 設計,不用 CSS 把多個 Control 全面重新配置。

## 子表單新增按鈕

實測 class 是 `.ap-fb-subFormAddRecordIcon`,是 `<input>`。`<input>` 不支援 `::before`,**改文字必須用 JS 設 `.value`,不能用 CSS content**(JS 做法見 `javascript.md`)。

```css
[name="subFormV21"] .ap-fb-subFormAddRecordIcon {
  all: unset !important; display: flex !important;
  align-items: center !important; justify-content: center !important;
  width: 100% !important; font-size: 12px !important; font-weight: 700 !important;
  color: #1b3a6b !important; background: #eff6ff !important;
  border: 1px dashed #93c5fd !important; border-radius: 4px !important;
  padding: 7px 0 !important; cursor: pointer !important; text-align: center !important;
}
```

## 子表單表格佈局(Display Style:Columns / Summary Columns)

表格列佈局是**子表單原生功能**(Configure tab → Display Style),不需靠 CSS 把 record 硬壓成列。平台行為與選用準則見 `platform-constraints.md`。本節只提供「列表 / 彈窗」的外觀微調 selector。

> **信心標註:以下 selector 為「未實測(推斷自 Kendo 結構,mockup 階段可用)」**,不同 NX 版本的 render DOM 可能不同,尤其 Summary Columns 的編輯彈窗是 Kendo Window,class 會隨版本變動。**貼入後務必用 Console 確認實際 class(用 `reference/output-and-debug.md`「Console / debug 片段」段的子表單列表/彈窗驗證碼),確認無誤再把本節改標為「實測」。** 新增按鈕那節(上方)才是已實測。

把 `[name="subFormExpense"]` 換成實際子表單 internal name。次要標題列色 `#374151`、主色 `#1b3a6b` 依配色方案替換。

```css
/* 摘要列表容器 */
[name="subFormExpense"] table {
  width: 100% !important; border-collapse: collapse !important;
  font-size: 12.5px !important;
}
/* 摘要列表頭(次要標題列色) */
[name="subFormExpense"] table thead th {
  background: #374151 !important; color: #fff !important;
  font-weight: 600 !important; text-align: left !important;
  padding: 9px 12px !important;
}
/* 摘要列資料格 */
[name="subFormExpense"] table tbody td {
  border-bottom: 1px solid #e5e7eb !important;
  padding: 9px 12px !important; vertical-align: middle !important;
}

/* Summary Columns 編輯/新增彈窗(Kendo Window) — class 視版本確認 */
.k-window-titlebar {
  background: #1b3a6b !important; color: #fff !important; border-bottom: none !important;
}
.k-window-titlebar .k-window-title { color: #fff !important; font-weight: 700 !important; }
.k-window-titlebar .k-button { color: #fff !important; }
```

選用提醒:一筆明細欄位多(7+)時優先 **Summary Columns**(列表顯關鍵欄、彈窗填詳細);欄位少時用 **Rows**;多筆類表格瀏覽用 **Columns**。Display Style 在 Configure tab 設定,非 CSS 控制。

## 子表單表格列外觀樣式

子表單表格列外觀(Display Style=Columns)的完整施工規範已獨立成 **`reference/subform-style.md`**,包含:

- 容器定位(`controlholdername` vs `name`)
- 實測 DOM 結構
- 四條踩雷規則(外框雙層、float 塌陷、`!important`、`background` shorthand 蓋 SVG icon)
- 行/列(SubForm11/SubForm12)選定規則與標準外觀
- TextBox 可編輯 vs 純文字展示底線取捨
- 可直接貼入的 CSS 完整模板
- 殘留外框 Console 排查碼

## Kendo input / focus / readonly

```css
.k-input, .k-textbox, .k-textarea {
  border: 1px solid #c8cdd4 !important; border-radius: 4px !important;
  font-size: 13px !important; padding: 7px 10px !important;
  font-family: 'Segoe UI', Arial, sans-serif !important;
}
.k-input:focus, .k-state-focused .k-input {
  border-color: #2563b0 !important; box-shadow: 0 0 0 2px rgba(37,99,176,0.12) !important;
}
.k-input[readonly], .k-state-disabled .k-input {
  background-color: #f3f4f6 !important; color: #6b7280 !important;
}
```
