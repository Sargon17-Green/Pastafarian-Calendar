# 第24階段：隔離分層計數初次差分收據

2026-12-11；PC-BRANCH-PERL-GUOYU。已批准研究15月／60日；正式14／56與 MonthOccurrence 9／36 不變。原基準 607218ebe63a1d73a6d904136e5934ce598377ae。研究來源已回讀，與實測 Git blob 一致：

| 檔案 | Git blob | SHA256 |
|---|---|---|
| qa/perl-guoyu/stage24_layered_count.pl | 9a59aa22f773c32daac432ad0f9789a7de1ac2cd | 10b7e73cb51f0c0ca34fed7b7510399073535f9a230f27c1c82c7e135587cb61 |
| qa/perl-guoyu/stage24_forward_reference.pl | ca6607e17fb26cb4910931bfecfb7020ec0a9e1d | 89cfdd061bb8a14666c6b6abbec45473e2c25cb1977817c9c1de330015ef3d45 |

兩個檔案皆經 Perl 5.40.1 語法檢查；Linux x86_64 本機隔離程序，未載入正式模組。每程序以 ulimit -v 393216、timeout -k 5s 120s 執行，GNU time 記錄峰值 RSS；實際峰值 VSZ 未採樣，不宣稱完整資源驗收。

## 實測

| 測試 | 結束碼 | 秒 | 峰值 RSS KiB |
|---|---:|---:|---:|
| 小型全面差分 | 0 | 0.43 | 11264 |
| 3×20 候選 | 0 | 0.20 | 11136 |
| 3×20 獨立參照 | 0 | 0.17 | 10624 |
| 4×15 候選 | 0 | 1.02 | 11264 |
| 4×15 獨立參照 | 0 | 1.19 | 12928 |

五次 stderr 均為零位元組。原始 stdout：

```
SMALL_PROFILES=127 INDEX_STATES=1007 LEGAL_EDGES=992 REJECT=8 CARRY=PASS OVERFLOW=PASS CATALAN15=9694845 BOUNDARIES=2/2
PROFILE=20 20 20 COUNT=16961808322884795406636501 STATES=7642 EDGES=21720
PROFILE=20 20 20 COUNT=16961808322884795406636501 REACHABLE_STATES=7642 EDGES=21720
PROFILE=15 15 15 15 COUNT=5550054730971478352829827555400 STATES=44553 EDGES=165484
PROFILE=15 15 15 15 COUNT=5550054730971478352829827555400 REACHABLE_STATES=44553 EDGES=165484
```

小型127種為總日數1至7的全部正整數有序組成。獨立暴力參照枚舉多重集合排列，於完整字序才檢驗首末出現順序。另以已用標籤向量核對合法轉移；雙射索引1007個狀態，992條轉移，8項輸入拒絕，跨兩個 limb 進位及溢位拒絕，Catalan15及15個單日月份／單月60日邊界均通過。兩個60日輪廓使用獨立前向 BigInt 參照器，計數、狀態數、轉移數一致。此原型只計數，未實作排名及反排名；未進行正式回歸或新遠端 CI。

原始收據封存檔 PC_BRANCH_PERL_GUOYU_STAGE24_LAYERED_COUNT_20261211.zip，11033位元組，SHA256 3cd644bb563955bfbb0d1a3746caa61bf36b8aba3897581492a53b3c717829b5；CRC 通過；內部23筆 SHA256 全匹配。

## 下一步

直接索引的實測吞吐量約每秒4.37萬狀態（4×15）；即使樂觀按同一吞吐量推估，15×4 的32285032狀態也約需739秒，尚未計入更多活躍標籤的轉移成本。這不是大型實測，亦非超時結果；三個大型輪廓均尚未執行。先研究後綴係數累積和與相鄰狀態索引增量更新，避免每條邊重新掃描向量及雜湊查找；維持兩層資料配置、精確 limb 與原始限制。須對新實作重做小型差分，再量測中型輪廓的吞吐量與峰值 VSZ，最後在限額內測試契約三個大型輪廓。獨立前向參照器目前用雜湊及 BigInt，亦須在不共用候選索引的條件下研究大型記憶體成本。排名／反排名的分塊檢查點仍待研究。

LAST_COMPLETED_STAGE=23；第24階段研究開放，NOT_ACCEPTED。不得提升正式限制、合併或發布。
