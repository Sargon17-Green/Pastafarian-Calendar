# 第24階段：增量索引第二版及資源量測收據

2026-12-11；PC-BRANCH-PERL-GUOYU。基準 4fbeb7202c09b877630a05823a5dec37c04ac35d。正式14／56、MonthOccurrence 9／36 不變；只新增隔離研究來源及量測器。

| 來源 | Git blob | SHA256 |
|---|---|---|
| stage24_layered_count_v2.pl | 4f9cde1706d44c4aaefb4777abc9d48ec4a4e8c2 | 0a4fab95b3693d7e537def0c926fe7e3eb505d4bd68d16bf66be215bbe2beabc |
| stage24_linux_peak.pl | 74cfe3f7098986d3ebc62c773b05299bbba61d3a | d058ff43a6f5a00d57ca692c3544ec39cb5b9a672a227d6e7b0cbc58d9c973df |
| stage24_layered_count.pl（原版） | 9a59aa22f773c32daac432ad0f9789a7de1ac2cd | 10b7e73cb51f0c0ca34fed7b7510399073535f9a230f27c1c82c7e135587cb61 |
| stage24_forward_reference.pl（未變更） | ca6607e17fb26cb4910931bfecfb7020ec0a9e1d | 89cfdd061bb8a14666c6b6abbec45473e2c25cb1977817c9c1de330015ef3d45 |

## 演算法

若目前剩餘活躍數字和為 L、當前數字為 d，後綴係數為 C(k)，累積係數 P(k)=sum(C(h), h=0..k)，則字典序貢獻為 P(L)-P(L-d)。增加第 j 個數字時，j 前面的貢獻差為 C(L+1)-C(L-d+1)，第 j 個貢獻差為 C(L+1)，其後不變。一次前向掃描累積差值即可計算全部同區間子索引。關閉首月時扣除第一項貢獻；開啟新月時使用新區間的累積係數。每群組預先解析下一層對應群組，不再逐邊查找雜湊。保留兩層、10^18 limb、溢位拒絕及索引界限檢查。稽核模式逐條比較原版索引與新索引，再以獨立已用向量核對合法標籤。

## 本機隔離實測

Perl 5.40.1；Linux x86_64；每程序 ulimit -v 393216、timeout -k 5s 120s；GNU time 峰值 RSS；在同一 Perl 程序執行完畢後從 /proc/self/status 讀取核心累計 VmPeak（非間隔抽樣）。所有八程序 exit0、stderr 零位元組，四來源語法檢查通過。VmPeak 是讀取時核心記錄峰值，非退出後監控。

| 測試 | 秒 | RSS KiB（GNU time） | VmPeak KiB |
|---|---:|---:|---:|
| 小型第二版 | 0.32 | 11264 | 15988 |
| 3×20 第二版 | 0.11 | 11136 | 15856 |
| 3×20 獨立參照 | 0.13 | 10752 | 15300 |
| 4×15 第二版 | 0.42 | 11392 | 16012 |
| 4×15 獨立參照 | 0.96 | 13056 | 17716 |
| 6×8 原版 | 4.84 | 11776 | 16336 |
| 6×8 第二版 | 1.49 | 11776 | 16440 |
| 6×8 獨立參照 | 5.86 | 26752 | 31708 |

```
SMALL_PROFILES=127 INDEX_STATES=1007 LEGAL_EDGES=992 REJECT=8 CARRY=PASS OVERFLOW=PASS CATALAN15=9694845 BOUNDARIES=2/2
PROFILE=20 20 20 COUNT=16961808322884795406636501 STATES=7642 EDGES=21720
PROFILE=15 15 15 15 COUNT=5550054730971478352829827555400 STATES=44553 EDGES=165484
PROFILE=8 8 8 8 8 8 COUNT=8265520199382533389449733872 STATES=160132 EDGES=823542
```

三個中型輪廓的獨立前向 BigInt 參照器計數、可達狀態與合法轉移數全相符。原版與第二版的 6×8 比較為同環境新輪廓量測，非重跑舊驗收。第二版耗時改善 4.84/1.49=3.25 倍；約107471狀態／秒。15×4 至少需要32285032/120=269042狀態／秒；若沿用6×8吞吐量，約300秒，僅樂觀推估而非大型實測。

獨立參照器 4×15 最大相鄰狀態數4048、6×8為23234；VmPeak差13992 KiB。僅依兩點線性外推，每個相鄰狀態約0.73 KiB，15×4 最大相鄰6642460狀態會遠超預算；這不是大型實測或嚴格記憶體下界。下一步研究獨立的壓縮前向鍵／排序合併策略，以及候選 limb 加總與列舉熱路徑；先補充中型吞吐量及峰值資料，達到可行門檻才逐一執行三大輪廓及舊域代表。

原始封存檔 PC_BRANCH_PERL_GUOYU_STAGE24_LAYERED_V2_20261211.zip，24734位元組，SHA256 239d0cef063a48826b6a658a629ebba83ec768352a9bb50e7c91b4f8a64a6885，ZIP CRC通過；內含57筆SHA256清單、原始命令、stdout、stderr、結束碼、計時與核心記憶體收據。量測器使用方法：設定 PEAK_FILE，執行 perl stage24_linux_peak.pl ./stage24_layered_count_v2.pl count 8 8 8 8 8 8，外層依上述限額執行。

LAST_COMPLETED_STAGE=23；第24階段 NOT_ACCEPTED。排名／反排名、三大輪廓、正式回歸及新遠端 CI 尚未驗收；不得提升正式限制、合併或發布。
