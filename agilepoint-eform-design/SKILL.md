---
name: agilepoint-eform-design
description: "Design, mock up, or troubleshoot AgilePoint NX eForms: RawHtml, Subform/Data Grid, override CSS/JS, eFormEvents/eFormHelper, progress bars, approval forms, 單號 generation/display, field lists, DataName 命名, Formula, eForm 設計書. 若後續要生成 AgilePoint Import JSON，優先採用 Import 技能可生成的 Control，並產出 Import 相容的 eForm 設計書。"
---

# AgilePoint NX eForm 設計指南

在 AgilePoint NX 內部環境(eFormRender)反覆實測後驗證的結論。設計 eForm mockup、eForm 設計書、override CSS/JS 時遵守本指南。若後續工程要生成 Import JSON，第一優先採用 Import 技能可直接生成的 Control，並產出 Import 相容的設計書。

## 用語規則

- 一般名稱英文用 `Subform`、中文用「子表單」。新設計不附加世代名,不把「V8 Sub Form」「Sub Form」當一般名稱使用(僅在引用平台官方文件時可註明)。
- `SubForm11`、`SubForm12`、`getSubFormData`、`deleteRowsFromSubForm` 等 Control Type、API 名稱、既有識別碼為正式名稱,不得變更。

## 必須遵守的工作流程

1. **設計前先做一組前置詢問(分欄、配色、進度條),問完才展開完整 mockup**。同一張表單後續迭代不必重問;換新表單時再問一次。
   - **分欄(欄數)**:先決定這張頁面要設定幾欄(Column Layout,可選 1–10,RWD)。**此設定一旦設定即鎖死、不可變更**,是整張表單的版面基準,所有控制項都以此排版,設計前務必問清楚、確定後才展開,沒有回頭路。常見:單欄(1)、雙欄(2)、三欄(3)。控制項可跨欄佔寬,故同一張表單仍可逐列混用。
     - 從圖片或既有表單重現時,以一般輸入控制項在同一行最多並排幾個為基準選欄數。最多 4 項就以 4 欄為第一案,不要只為重現留白而加到 10 欄。全幅標題、TextArea、子表單不計入項目數。
   - **配色**:**一律主動詢問,不可略過**——拋出選項:用預設深藍方案(`#1b3a6b` 那套),或重新設計配色(自行設計 2–3 套並排讓使用者挑)。僅在使用者明確表示沒偏好時,才退回預設深藍。細節見「配色模式」段。
   - **進度條關卡示意圖**:問「是否要在表單頂部產生簡明進度條」(簽核 / 多關卡流程常用;單純資料登錄可略)。**若要,接著問有哪些關卡(名稱與順序)、目前這張表單停在第幾關(決定 active 步驟)**。範本見 `reference/rawhtml-templates.md`。
   - **(若要生成 Import JSON)** 一併確認是否有要使用的、已 Export 的 Base64 範本。未指定時以 Import 技能同梱範本為前提,只優先提案其對應的 Control。
2. **涉及 eForm JavaScript 時(事件、method、行為),先 web_fetch 官方文件確認 API 名稱與簽章,不可憑記憶寫**:
   - JavaScript Methods:`https://documentation.agilepoint.com/9011/developer/cloudjsMethodsIntro.html`
   - eForm Events:`https://documentation.agilepoint.com/9011/developer/cloudformEvents.html`
   - 常見記憶錯誤:把事件寫成 `eFormHelper.OnFormLoadCompleted`、或用 jQuery `$(document).ready()` — 都是錯的。正確事件類別是 `eFormEvents`,詳見 `reference/javascript.md`。
   - 無法連網時,明確註明,並把既有 references 的知識當作依據(非官方確認)。
3. **提案項目前先確認 Import 相容性**。原則上以 Import 技能能直接生成的 Control 為第一選擇。對照表、正式 Control Type、替代規則見 `reference/import-json-compatibility.md`。
4. **mockup 階段(依環境選輸出方式,見「輸出方式:依環境自動判斷」)**:依第 1 步選定的欄數渲染版面預覽,定案後才產 eForm 設計書與 CSS/JS。
   - eForm 標準 Control 的 mockup 表現見 `reference/control-visual-guidance.md`。標準畫面的範例值或 `Option 1~3` 僅供外觀確認,不可當業務需求沿用。
5. **建立 DataName 前先讀專案命名標準**。以工作區的 `standards/AgilePoint_Naming_Standards_v1.1.xlsx` 與 `standards/AgilePoint_eForm_Standards_v1.1.docx` 為正本。Heading 用 `hdr_`、Label/PlainText 用 `lbl_`、Button 用 `btn_`、Image 用 `img_`、RawHtml 用 `html_`,`sec_` 只用於實際的 eForm Section。細節見 `reference/naming-and-workbook-standard.md`。找不到標準檔案時,不可憑推測命名,須明確註明。
6. **eForm 設計書以 Import 相容欄位製作**。`Control Type`、`DataName`、`Row`、`CellStart`、`CellEnd` 必填,選擇類填 `Options`,子表單/DataGrid 子項目填 `Parent`。`Section` 表畫面內群組,`eForm Section` 表實際分頁;單畫面表單所有列的 `eForm Section` 設為 `Section 1`。格式與分頁見 `reference/output-and-debug.md`。
7. **eForm 設計書必須含「RawHtml 內容」分頁**:凡 mockup 用到 RawHtml(Banner、區塊標題列、進度條、總額條等),設計書一定要有獨立分頁逐塊放可直接貼入的 inline-style HTML——不可只在說明欄寫一句描述。RawHtml 樣式只進此分頁(iframe 隔離只能 inline);其他 control 樣式只進 override CSS,兩邊不重複放色碼。
8. **交付前跑完成前交叉檢查**:確認 CSS/JS 內的引用都有對應內容、沒有斷引用;internal name、配色、DataName、父子關係跨檔一致;Import 相容性檢查項。清單見 `reference/output-and-debug.md`。
   - 僅靠 Column Layout 無法把操作按鈕群移到預期位置時,用 `controlholdername` 指定目標 Control 外層容器,再用 override CSS 補正位置。見 `reference/override-css.md`。
9. **產出必須是 eForm Builder 與 Import 技能實際做得出來的**,不是天馬行空網頁設計。

## 輸出方式:依環境自動判斷

mockup 與 eForm 設計書的「載體」依當前執行環境決定,設計內容(選定欄數版面、平台限制、配色、Import 相容性)不受影響:

- **Artifact 可用時(claude.ai / Claude Desktop)**:mockup 用 HTML artifact 即時渲染預覽;eForm 設計書與 override CSS 用 artifact 或對話呈現(設計書若要 .xlsx,在有檔案輸出能力時才產)。
- **檔案輸出環境(Claude Code / 終端機,無 artifact 面板)**:
  - mockup → 寫成 `.html` 檔到專案目錄(例 `mockups/<表單名>.html`),提示用瀏覽器開啟預覽;不要嘗試開 artifact。
  - eForm 設計書 → 直接產 `.xlsx`(用 openpyxl 等)寫到 `outputs/<表單名>_eForm設計書.xlsx`,欄位格式見 `reference/output-and-debug.md`;override CSS 與 eForm JS 分別寫成 `.css` / `.js` 檔落地,方便版控與貼入 eForm Builder。
- **判斷原則**:能建立並渲染 artifact 就走 artifact;若身處終端機/Claude Code、或使用者要求「輸出檔案/存檔/寫到專案」,就走檔案輸出。不確定時以「使用者看得到、留得住」為準。

檔案讀寫以 UTF-8 為前提(中日英數混雜)。

## 布局約束(不可違反)

1. 基於**頁面當初選定的欄數(Column Layout,1–10,RWD)**;此設定**設定後即鎖死、不可變更**,是全表單版面基準,control 以此排版、佔整數欄寬;控制項可跨欄,故同一張表單可逐列混用分欄。
2. 不可用不對稱布局、瀑布流、卡片錯位、絕對定位浮動、側邊欄交錯等非網格排版。
3. 內容由上而下、由左而右,以「列(row)」為單位垂直堆疊。
4. 不要設計需 hover 才出現的關鍵內容、複雜 tab 切換動畫、或仰賴 JS 動態重排版面的布局。
5. Rich Label / RawHtml 只能放展示用內容,不能放需輸入或綁定資料的 control。
6. 多筆明細原則用**子表單**;依資訊結構、一覽比較需求、逐筆操作性選顯示樣式「行(SubForm11)」或「列(SubForm12)」。閱覽用歷史可考慮 Data Grid。選用準則見 `reference/subform-style.md`,平台限制見 `reference/platform-constraints.md`。

## Control 提案方針

第一選擇為 Import 技能已確認可複製範本的下列 Control:

`PlainText | Heading | RawHtml | TextBox | TextArea | Number | Currency | Date | Dropdown | RadioButton | CheckBox | Switch | PeoplePicker | Lookup | Attachment | Button | AutoIncrement | Formula | SubForm11 | SubForm12 | DataGrid1`

- 輸入明細用 `SubForm11`(行)或 `SubForm12`(列),閱覽/表格資料用 `DataGrid1`。
- 金額、數量、稅額、日期差等可用 Formula Builder 表達的簡單計算優先用 `Formula`,並把公式、結果 Control、事件、子表單列排除設定記入設計書。見 `reference/formula-control.md`。
- `Number`/`Currency` 原則上輸入值靠右對齊,設計書 Remarks 記 `TextAlign=right`。日文/未指定幣別時以日圓為預設(`CurrencySymbol=円; CurrencySymbolPlacement=suffix`);有明確幣別/符號位置/小數位需求時以指定為準。
- 申請編號等流水號,範本有則優先 `AutoIncrement`,把 Prefix、LeadingZeros、StartValue、IncrementBy 記入設計書。
- `PeoplePicker` 為按鈕形狀的單一使用者選擇 Control,與顯示用 TextBox 分離,放對象欄旁或正下方;不作多人選擇用途提案。
- `Switch`/`RadioButton`/`CheckBox` 的選項依業務需求設計,不沿用 `Option 1~3`。Switch 單一真偽、RadioButton 單選、CheckBox 複選。
- 不提案 legacy 的 `SubForm` / `SubForm1`。
- DateTime、Tab、Accordion、Rich Label 等未在 Import 技能確認可直接生成者不自動提案;確有必要時註明「Import 未確認」並先給已確認 Control 的替代方案。
- 中文顯示名稱與設計書的 `Control Type` 分離,`Control Type` 只填上述正式別名。

## 配色模式

布局與配色是兩件事;無論哪種配色,布局約束與平台硬限制都照常套用。配色於設計前**一律主動詢問**(見工作流程第 1 步):選預設、或使用者明確沒偏好 → 用 `reference/override-css.md` 既有深藍方案;選重新設計 → 自行設計 2–3 套並排讓使用者挑,選定後用 `override-css.md` 實測 selector 套色碼。

進度條配色沿用選定方案:active 用主色、done 用成功色、未到用中性灰(見 `reference/rawhtml-templates.md`)。

## 各坑一句話總結(收尾自檢索引)

關鍵詞自檢,細節見括號內 reference:RawHtml 用 inline、別夾 control、別用 Section(以上 `platform-constraints.md`)/ 按鈕 `input.Button`、子表單新增鈕改文字用 `.value`、按鈕位置補正用 `controlholdername`(以上 `override-css.md`)/ 子表單表格列外觀四條踩雷(容器用 `controlholdername`、外框雙層、float 塌陷、`background` shorthand 蓋 SVG icon)見 `subform-style.md` / JS 事件掛 `eFormEvents`、method 掛 `eFormHelper`、別用 jQuery、寫 JS 前先查官方文件(以上 `javascript.md` + 工作流程第 2 步)/ 子表單表格列用原生 Display Style、勿用 legacy(`platform-constraints.md`)/ 提案前先查 Import 相容、命名前先讀標準、簡單計算優先 Formula(以上 `import-json-compatibility.md`、`naming-and-workbook-standard.md`、`formula-control.md`)。

## 參考檔案(依任務需要讀取)

- `reference/platform-constraints.md`:RawHtml iframe、Section 變 Tab、區塊呈現做法、子表單 Display Style 表格佈局與選用
- `reference/override-css.md`:配色 + 可直接貼入的 override CSS(按鈕、Kendo input、按鈕位置補正、子表單周邊)
- `reference/subform-style.md`:子表單容器定位、實測 DOM、四條踩雷、行/列選定規則、SubForm11/12 標準外觀、CSS 完整模板、TextBox 底線取捨、Console 排查
- `reference/javascript.md`:eFormEvents / eFormHelper 分工、避免 jQuery、原生 DOM 與非同步 callback 範例
- `reference/rawhtml-templates.md`:Banner、進度條(全 inline style)
- `reference/task-form-approval.md`:簽核 Task Form 的按鈕 outcome、結構、確認視窗
- `reference/output-and-debug.md`:eForm 設計書/施工清單分頁格式、Import Spec 欄位、完成前交叉檢查、Console debug
- `reference/import-json-compatibility.md`:Import 對應 Control、提案優先序、正式 Control Type、替代規則
- `reference/naming-and-workbook-standard.md`:DataName 命名規則、子表單縮寫推導、設計書命名與分頁構成
- `reference/control-visual-guidance.md`:eForm 標準 Control 的 mockup 表現、PeoplePicker、選擇 Control 處理
- `reference/formula-control.md`:Formula Builder、簡單計算、子表單 `[this]` 參照、結果 Control、排除設定
- `reference/form-number-and-banner.md`:單號取號架構模式(流程端 vs 載入時)、隱藏 Textbox、跨 iframe 推值進 Banner
