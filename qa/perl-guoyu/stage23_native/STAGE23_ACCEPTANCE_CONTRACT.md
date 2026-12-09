# 第23階段原生驗收契約

## 範圍與隔離

- 專案識別碼：`PC-BRANCH-PERL-GUOYU`。
- 分支：`Perl+國語`。
- 候選模組固定為本目錄中的 `lib/Pastafari/Monster/WeavingPrimitive.pm`；其 SHA256 必須等於來源鎖。
- 正式模組不修改、不覆蓋；候選只在 `qa/perl-guoyu/stage23_native` 內執行。
- 原生驗收整合於既有 `.github/workflows/canonical-names-lock.yml`；只有推送至本分支且提交訊息含 `[stage23-native]` 時才執行。此標記同時略過原有一般 Stage01／Stage22 長測，保留 canonical names `verify`，避免重複消耗。不得合併、不改 main、不發布。

## 可測契約

輸入為月份長度向量 `p`：月份數 1–14；每個長度為正整數；總日數不超過56。候選必須提供：

1. `count_weavings(p)`：回傳精確的合法字序總數。
2. `unrank_weaving(p,r)`：對一基序數 `1 <= r <= count` 回傳字典序第 r 個合法字序。
3. `rank_weaving(p,w)`：回傳合法字序 `w` 的一基字典序排名。

排名與反排名必須互為反函數；所有計數不得溢位或截斷。

## 獨立參照

- 小型混合輪廓以 Perl 暴力列舉所有合法字序，測試計數、排名及反排名。
- 舊版13×52、14×56混合輪廓及最大 arena 輪廓使用獨立 Perl 前向事件轉移參照器；參照器不載入候選模組，使用4×32位元表示。每個實際參照輪廓的總數須能容納於128位元。
- Catalan14 的 `[2]×14` 由獨立 Dyck 路徑參照器分片核驗；原生工作流程執行全部2048分片及2,674,440組序數對。
- 預檢另以 `Math::BigInt` 驗證51位數上界、12,106,881最大狀態容量及Catalan14總數。不得把特定輪廓參照結果誤稱為所有可能輪廓的窮舉。

## 資源與收據

- 每個 Perl 子程序：VSZ 上限393,216 KiB、逾時120秒、終止寬限5秒。
- Catalan14 分片並行度固定為2；不無限制建立程序。
- 每個測試保存 stdout、stderr、exit、elapsed、RSS；每個分片另保存外層結束碼。
- Native 工作流程須保存完整結果 artifact，並以 run、job、log、SHA 及 artifact 裁定；queued／in_progress 不得視為 PASS。
- 任一必要檢查失敗即不得標記第23階段完成。CI／Native／差分／全階段驗收須分別記錄。
- Native 工作流程整體逾時上限為90分鐘；單一 Perl 子程序仍受120秒逾時及5秒終止寬限限制。
- 中斷後只可從環境 SHA 明確相符、來源鎖9/9完整的 Artifact 續跑。只有 exit 與 outer_exit 均為0、stderr空白、分片範圍及序數數量吻合、輸出含 RESULT=PASS 且計時 exit=0 的分片才可略過；沒有終結碼的部分收據可重新執行；已有但不合格的終結碼收據必須拒絕覆寫。
