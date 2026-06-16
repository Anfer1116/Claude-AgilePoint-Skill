# 平台實戰限制(實測確認)

AgilePoint NX eForm 在實際環境反覆測試後確認的硬限制。違反這些會導致 mockup 在 eForm Builder 做不出來。

## 目錄
- RawHtml 在獨立 iframe
- RawHtml 自動封閉 div
- Section 天生是 Tab 導覽列
- 區塊視覺呈現的正確做法
- 子表單原生支援表格佈局(Display Style)
- 子表單容器定位用 controlholdername(實測)

## RawHtml 在獨立 iframe,外部 CSS class 無法套用

RawHtml 內容被包進 `<div class="rawHtmlIframe">`,override CSS(`dynamicCss`)作用於外層,進不了這層。

**結論:RawHtml 內所有樣式必須用 inline style,絕不依賴 class + 外部 CSS。**

## RawHtml 自動封閉 div,無法夾住 control

想用兩個 RawHtml(一個放開 `<div>`、一個放關 `</div>`)把中間的 control 包進卡片框 → 行不通。每個 RawHtml 都是獨立封閉的 DOM 節點,開標籤在同一個 RawHtml 內就被強制關閉。

## Section 天生是 Tab 導覽列

AgilePoint Section 預設變成頂部 Tab bar,沒有垂直堆疊模式。

**結論:要垂直堆疊區塊,不要用 Section,改用「純畫布 + RawHtml 標題列」。** 因此 eForm 設計書中,單畫面表單所有列的 `eForm Section` 應統一為 `Section 1`,畫面內的分區改用 `Section` 欄(畫面內群組名)整理,不要為每個 RawHtml 標題切一個實際 Tab。

## 區塊視覺呈現的正確做法

- **標題列**:用 RawHtml(全 inline style,深藍底白字)。範本見 `rawhtml-templates.md`。
- **內容白色卡片框**:因為 RawHtml 無法包夾 control,白框做法二選一:
  - **預設(B):放棄外框,只做標題列分隔**,欄位靠間距區隔。最省力,實務上足夠,優先採用。
  - **例外(A):用原生 JS 在 `onFormLoadComplete` 動態把該區塊 control 包進一個 div**。最接近原設計,但較脆弱,只在客戶明確要求卡片外框時才用。JS 範例見 `javascript.md`。

## 表格呈現原則

- 不需要修改異動資料的:DataGrid(`DataGrid1`),例如簽核歷程
- 會需要互動或修改資料的:子表單(`SubForm11` / `SubForm12`)

## 子表單原生支援表格佈局(Display Style)

**別誤判**:子表單不需要靠 override CSS 硬壓成表格列。AgilePoint 子表單原生就有表格佈局,由 Configure tab 的 **Display Style** 設定控制,共三種模式:

- **Rows**:每筆 record 各自成一組,record 內的欄位上下/橫向排成一個獨立區塊(像逐筆卡片)。適合欄位少、需逐筆詳細檢視。對應 `SubForm11`(顯示樣式「行」)。
- **Columns**:在共通欄標題列下,每筆 record 渲染成橫向一列(這就是「表格列形態」,本套件實測樣式)。適合多筆明細、類表格瀏覽。對應 `SubForm12`(顯示樣式「列」)。
- **Summary Columns**:每列收合成一條摘要,點開用**彈窗**編輯完整欄位;搭配 Validate On Form Submission 可存草稿(需 v9.0 Software Update 1 以上)。

> **修正註記(原 v1 兩檔曾打架)**:早期版本 `platform-constraints` 曾把 Rows 描述為「表格列形態」,與 `subform-style.md` 實測的「Columns 才是每筆一列橫排」相矛盾。**以實測為準:Columns=每筆一列橫排(表格)、Rows=逐筆獨立區塊(卡片)。** 上線前仍建議以實機再確認一次。

**選用準則**:一筆明細欄位多(約 7 欄以上)時,Columns 會把欄位擠在一列、窄螢幕橫向卷動,審核端體驗差;改用 **Summary Columns**,列表只顯關鍵欄、詳細欄進彈窗,畫面乾淨,且與自動計算欄(匯率換算、本幣金額)搭配良好(在彈窗內算、摘要列顯示結果)。詳細的行/列選定流程見 `subform-style.md`「行/列選定規則」。

**版本/legacy**:新表單一律用新的子表單(`SubForm11` / `SubForm12`,官方明示效能與 form render 較佳),不要用 legacy `SubForm` / `SubForm1`。

**常見誤判記錄**:曾誤以為「子表單原生是每筆一組直立欄位,要做成表格列得靠 override CSS 把 record 容器壓成 flex/grid、隱藏重複 label,且較脆弱」——這是錯的。表格列是 Display Style=Columns 的原生功能。

**來源**:官方文件 Sub Form Control → Configure tab → Display Style 設定;eFormRender 實際 DOM dump 實測確認。

## 子表單容器定位用 controlholdername(實測)

要用 override CSS 改子表單樣式時,容器 selector 是 **`[controlholdername="<internal name>"]`**,不是 `[name=...]`。

- `controlholdername` 屬性 = 你設定的 internal name(如 `sf_items`)。
- `name` 屬性 = 系統產生值(如 `subFormV21`),不可拿來定位。
- **用 `[name="sf_items"]` 會完全選不到**,這是最常見的子表單 CSS 失效原因。

兩個連帶踩雷(詳見 `subform-style.md`「四條踩雷規則」):
1. **外框雙層**:`.ap-fb-subform-control` + `.subFormContentWrapper` 兩層都要清,只清一層仍殘留。
2. **隱藏格內 label 連帶塌 input**:`.alignLabel` 設 `display:none` 後,input 帶的 inline `float:left; clear:both` 會塌掉使文字消失,必須同時覆寫 `float:none; clear:none; display:block`(全加 `!important`)。

**來源**:eFormRender 實際 DOM dump 實測確認。
