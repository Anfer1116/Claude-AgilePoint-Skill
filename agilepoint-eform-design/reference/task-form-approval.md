# 簽核 / 審核 Task Form

## 按鈕 = Button control + Complete Task + outcome

| 按鈕 | Outcome | 顏色 | 分支 |
|---|---|---|---|
| 核准 | Approve | `#1d9e75` | → 下一關 |
| 拒絕退回 | Reject | `#dc2626` | → 退回前一關 |
| 儲存草稿 | Save | `#6b7280` | 不 Complete Task |
| 撤回申請 | Withdraw | `#9ca3af` | → 撤回終止 |

## 結構

- **申請摘要**:全唯讀,用 Label 綁定前關卡的 internal name(不要用 Input 設 readonly)。
- **審核意見**:唯一可填欄位,設必填 + validation。
- **確認視窗**:用 Button 的 `Confirmation Message` 屬性原生實現,不自己寫 JS。
- **進度條**:簽核 Task Form 上部放進度條,使目前關卡一目了然(範本見 `rawhtml-templates.md`)。
