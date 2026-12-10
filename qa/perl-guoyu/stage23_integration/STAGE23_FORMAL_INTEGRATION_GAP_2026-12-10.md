# 第23階段正式模組整合差異與舊域回歸基線

日期：2026-12-10  
專案：PC-BRANCH-PERL-GUOYU  
分支：Perl+國語  
基準 HEAD：b0e572f51317bc9f9d554a05b606019d6c45990f  
正式模組：`lib/Pastafari/Monster/WeavingPrimitive.pm`，blob `4a7cd53e7132a6b3ab5fdaffd2d93a498e9296a6`  
隔離候選：`qa/perl-guoyu/stage23_native/lib/Pastafari/Monster/WeavingPrimitive.pm`，blob `81ffa54a34045e12af76e1f7c02d0160b92e49e0`

## 1. 本次工作範圍

本文件只記錄正式模組與已驗收隔離候選的差異、正式呼叫者及舊域相容性門檻。正式模組與候選模組均未修改；候選仍留在 `qa/perl-guoyu/stage23_native/`，不得以候選驗收代替正式來源驗收。

## 2. 隔離候選原生證據

- GitHub Actions run `48404364758`：`push`、分支 `Perl+國語`、受測 SHA `487bf82563198423d055185041643dba9e812104`，狀態 `completed/success`，嘗試 1。
- 工作 `148662521862`：`completed/success`；日誌包含 `FULL_Q3_NATIVE_PASS=2048/2048`、`Q3_SHARDS=2048`、`TOTAL_ORDINAL_PAIRS=2674440`、`XARGS_EXIT=0`、`FAILURES=0`。
- 候選 artifact `16334269462`：1,529,095 位元組；SHA256 `34760ad45915bfcebdc77de01aa3a492baedcd593317ab7bb09cc11db6d5f9f8`；CRC 10325/10325。
- 獨立 DFS 不載入候選或其 DP 表，對 2,674,440 個字序重建並核對 2,048/2,048 個摘要。來源鎖 9/9；混合／算術 3,705 TAP；13×52、14×56 混合及最大 arena 輪廓通過。
- 該 run 的驗收對象是隔離候選。正式模組整合及正式來源回歸依契約略過，不能把這次 PASS 標成正式模組 PASS。

## 3. 介面與契約差異

| 項目 | 正式模組（現況） | 隔離候選 |
|---|---|---|
| 套件與匯出 | `Pastafari::Monster::WeavingPrimitive`；匯出 `count_weavings`、`rank_weaving`、`unrank_weaving` | 相同 |
| 呼叫介面 | `count_weavings($profile)`；`rank_weaving($profile,$word)`；`unrank_weaving($profile,$rank)` | 相同 |
| 輪廓界限 | 月份數 1–13；總日數不超過 52 | 月份數 1–14；總日數不超過 56 |
| 輸入形狀 | 月長陣列參照；每個月長為正、無前導零的十進位整數 | 相同 |
| 排名語意 | 一基字典序；使用 `Math::BigInt`；排名／反排名互逆 | 相同 |
| 計數表示 | 4 個 64 位元 limb；每 limb 基數 10^12；每狀態 32 位元組，另有 visited bitmap | 3 個 64 位元 limb；每 limb 基數 10^18；每狀態 24 位元組 |
| 求解方式 | 遞迴狀態求解及 memo；顯式 visited bitmap | 反向拓樸順序填表；延遲配置完整 memo arena |
| 執行環境 | 未在此模組中顯式檢查 `Config{ivsize/uvsize}` | 明確要求 64 位元 IV/UV，並檢查 `Q<` 整數封裝 |
| 額外平台錯誤 | 無上述兩項前置檢查 | 可能回報「64-bit IV/UV required」或「integer packing unavailable」 |

兩份模組的公開函式名稱、參數位置及主要輸入錯誤文字一致；真正的整合差異不是 API 改名，而是**接受域擴張、內部計數表示／求解方式改變，以及候選新增的 64 位元執行環境前置條件**。

## 4. 正式呼叫者盤點

已逐一檢查目前分支 `lib/` 下的 20 個 Perl 模組。唯一直接匯入正式 `WeavingPrimitive` 的執行期呼叫者是：

- `lib/Pastafari/Monster/MonthOccurrence.pm`：匯入 `unrank_weaving`，並在呼叫前維持更窄的 Stage04 投影域：最多 9 個月、總日數最多 36；之後只投影月份索引及月內日數。

因此，正式模組擴域不應順帶放寬 `MonthOccurrence` 的 9/36 契約。其餘目前檢查的 `lib/` 模組沒有直接匯入或呼叫這三個函式。

相關既有測試包括：

- `t/47_stage02_weaving_primitive.t`：小型完整排列窮舉、計數／排名／反排名及輸入不變性。
- `t/48_stage03_weaving_extended.t`：較大混合輪廓、Catalan 閉式及 BigInt 邊界。
- `t/49_stage04_month_occurrence.t`：獨立完整字串枚舉及 9/36 投影邊界。
- `t/70_stage22_weaving_thirteen_months.t`：13 月／52 日舊域、Catalan13 及獨立 ballot oracle；其中 `[(1)x14]` 與 `[53]` 目前明確屬於拒絕案例。

## 5. 整合風險與必守條件

1. 若直接以候選覆蓋正式模組，`[(1)x14]`、`[53]` 等輸入將從舊正式模組的拒絕域進入候選的接受域；Stage22 測試中的舊拒絕案例必須經過明確遷移，而不能不加區分地刪除。
2. 必須保留 1–13 月、總日數 ≤52 的舊域結果、排名順序、BigInt 型別、錯誤邊界及輸入不變性。
3. `MonthOccurrence` 的 9/36 限制是呼叫者自己的契約，不能因底層模組擴域而改變。
4. 候選的 64 位元 IV/UV 及 `Q<` 封裝要求，必須成為正式執行環境的明確契約；不能只因目前 Ubuntu Native 通過就推定所有 Perl 平台皆相容。
5. 候選 14×56 最大狀態容量為 12,106,881；24 位元組原始 arena 約 290,565,144 位元組（約 277 MiB）。本次觀測的最大單一輪廓 RSS 為 328,696 KiB。資源門檻、VSZ/RSS 區別及 120 秒子程序逾時／5 秒終止寬限，須在正式來源 Native 回歸中重新驗證。
6. 不得重跑已驗收候選的 2,048 個分片；正式來源回歸必須以正式 blob `4a7cd53e7132a6b3ab5fdaffd2d93a498e9296a6` 為受測來源，並保存獨立的 run、job、log、SHA 及 artifact。

## 6. 本次新增舊域回歸

新增 `t/97_stage23_formal_compatibility.t`，只載入正式 `lib/` 模組，不載入隔離候選。測試內容：

- 以完整多重集合排列窮舉、完成後才檢查首次／末次出現順序的獨立 oracle，逐一核對小型混合輪廓的 count/rank/unrank。
- 保留 13 個單日月份、單月 52 日、13 月總計 52 日異質輪廓，以及 13×4 精確計數。
- 鎖定舊域超界、非法月長、錯誤排名、錯誤字序的既有錯誤文字。
- 確認 `MonthOccurrence` 仍接受 36 日邊界並拒絕 10 月／37 日。
- 確認輸入輪廓、BigInt 排名及反排名回傳值不會互相污染。

本次提交不含 `[stage23-native]` 標記，預期觸發既有一般 Stage01 CI；不觸發候選 Native 工作，也不觸發 `perl-stage23-native.yml` 的路徑式工作流程。CI 結果須以實際完成的 run/job/log 裁定。

## 7. 裁定

- 隔離候選：Stage23 Native 契約 PASS。
- 正式模組：未修改；本次只建立差異清單及舊域回歸基線。
- 正式來源 Native、正式整合、完整 Stage23 驗收：尚未完成。
- 不提升 `LAST_COMPLETED_STAGE`；不合併、不變更 main、不發布。
