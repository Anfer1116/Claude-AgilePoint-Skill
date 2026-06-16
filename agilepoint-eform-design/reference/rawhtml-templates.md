# RawHtml 範本(全 inline style)

所有範本都用 inline style,因為 RawHtml 在獨立 iframe,外部 class 進不去(見 `platform-constraints.md`)。

## 目錄
- Banner
- 進度條

## Banner

```html
<div style="background:linear-gradient(135deg,#1b3a6b 0%,#2563b0 100%);border-radius:6px;padding:16px 20px;display:flex;align-items:center;justify-content:space-between;font-family:'Segoe UI',Arial,sans-serif;margin-bottom:12px;">
  <div>
    <div style="color:#fff;font-size:16px;font-weight:700;">表單標題</div>
    <div style="color:#a8c8ff;font-size:11px;margin-top:2px;">English Subtitle</div>
  </div>
  <div style="text-align:right;">
    <div style="color:#a8c8ff;font-size:11px;">{FormField:單號欄位}</div>
    <div style="display:inline-flex;align-items:center;background:rgba(255,255,255,0.15);border:1px solid rgba(255,255,255,0.3);color:#fff;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;margin-top:4px;">狀態</div>
  </div>
</div>
```

`{FormField:xxx}` 若未 resolve、顯示原文時,確認該欄位 internal name 正確。

**版型選用**:上方為**獨立 Banner**(深藍漸層、`border-radius:6px`、有下邊距),適合 Banner 單獨置頂、下方接一般欄位的表單。若 Banner 要**緊貼進度條或需要動態顯示單號**,改用 `reference/form-number-and-banner.md` 的 Banner 版型(下緣不圓角 `border-radius:8px 8px 0 0`、無下邊距以貼合下一塊,並預留 `<span id="bannerFormNo">` 載單號);兩者只是版型差異,配色依選定方案替換。

## 進度條

每個 Task Form 各放一份,只改 done / active 狀態(寫死,不靠 JS)。簡明風格:圓圈編號 + 水平連線 + active 步驟加粗;最後一關常用 ✓ 圖示(結案)。

狀態樣式:

- **done**:圓圈 `background:#1d9e75;border-color:#1d9e75;color:#fff` 加 ✓,文字 `#1b5e3b`。
- **active**:圓圈 `background:#1b3a6b;border-color:#1b3a6b;color:#fff`,文字 `#1b3a6b;font-weight:700`。
- **未到**:圓圈 `background:#fff;border:1.5px solid #d1d5db;color:#9ca3af`,文字 `#9ca3af`。
- **連接線**:done `#1d9e75`,未到 `#e5e7eb`。

可貼範本(5 關,active=第 1 關「填寫申請」;換關卡名、關數、active 位置即可)。每關一組「圓圈 + 文字」,關之間夾一條連接線 `<div>`:

```html
<div style="display:flex;align-items:center;width:100%;border:1px solid #e5e7eb;border-radius:8px;padding:18px 24px;box-sizing:border-box;font-family:'Segoe UI',Arial,'Microsoft JhengHei',sans-serif;">

  <!-- 第1關：active -->
  <div style="display:flex;align-items:center;flex:0 0 auto;">
    <div style="width:28px;height:28px;border-radius:50%;background:#1b3a6b;color:#fff;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;">1</div>
    <span style="margin-left:10px;font-size:14px;font-weight:700;color:#1b3a6b;white-space:nowrap;">填寫申請</span>
  </div>
  <div style="flex:1 1 auto;height:1px;background:#e5e7eb;margin:0 14px;"></div>

  <!-- 第2關：未到 -->
  <div style="display:flex;align-items:center;flex:0 0 auto;">
    <div style="width:28px;height:28px;border-radius:50%;background:#fff;border:1.5px solid #d1d5db;color:#9ca3af;font-size:13px;font-weight:600;display:flex;align-items:center;justify-content:center;">2</div>
    <span style="margin-left:10px;font-size:14px;font-weight:500;color:#9ca3af;white-space:nowrap;">主管審核</span>
  </div>
  <div style="flex:1 1 auto;height:1px;background:#e5e7eb;margin:0 14px;"></div>

  <!-- 第3關：未到 -->
  <div style="display:flex;align-items:center;flex:0 0 auto;">
    <div style="width:28px;height:28px;border-radius:50%;background:#fff;border:1.5px solid #d1d5db;color:#9ca3af;font-size:13px;font-weight:600;display:flex;align-items:center;justify-content:center;">3</div>
    <span style="margin-left:10px;font-size:14px;font-weight:500;color:#9ca3af;white-space:nowrap;">IT 評估</span>
  </div>
  <div style="flex:1 1 auto;height:1px;background:#e5e7eb;margin:0 14px;"></div>

  <!-- 第4關：未到 -->
  <div style="display:flex;align-items:center;flex:0 0 auto;">
    <div style="width:28px;height:28px;border-radius:50%;background:#fff;border:1.5px solid #d1d5db;color:#9ca3af;font-size:13px;font-weight:600;display:flex;align-items:center;justify-content:center;">4</div>
    <span style="margin-left:10px;font-size:14px;font-weight:500;color:#9ca3af;white-space:nowrap;">部門主管</span>
  </div>
  <div style="flex:1 1 auto;height:1px;background:#e5e7eb;margin:0 14px;"></div>

  <!-- 結案：未到，用 ✓ 圖示 -->
  <div style="display:flex;align-items:center;flex:0 0 auto;">
    <div style="width:28px;height:28px;border-radius:50%;background:#fff;border:1.5px solid #d1d5db;color:#9ca3af;font-size:13px;display:flex;align-items:center;justify-content:center;">✓</div>
    <span style="margin-left:10px;font-size:14px;font-weight:500;color:#9ca3af;white-space:nowrap;">結案</span>
  </div>

</div>
```

改 active / done:把該關圓圈與文字換成對應狀態樣式,done 圓圈內容換 ✓、其左側連接線改 `#1d9e75`。例如 active=第 3 關時,前兩關套 done(綠✓ + `#1b5e3b` 文字 + 綠連接線)、第 3 關套 active、其餘維持未到。

各 Task Form 的進度狀態(關卡名稱依設計前詢問結果替換)。**下表為示意:關數與關卡名依實際流程而定,此處以 4 個 Task Form 為例;上方可貼範本則以 5 關(含「結案」)示範狀態樣式,兩者關數不同屬正常,套用時以你實際流程的關數為準:**

| Task | done | active | 連接線 done |
|---|---|---|---|
| Task 1 | 無 | Step 1 | 無 |
| Task 2 | Step 1 | Step 2 | 1→2 |
| Task 3 | Step 1,2 | Step 3 | 1→3 |
| Task 4 | Step 1,2,3 | Step 4 | 1→4 全綠 |

步驟調整時所有 Task Form 進度條要手動更新;若步驟不穩定,改用「第 X 關 / 共 Y 關」Label 較省維護。
