# 第24階段：V11 分層固定寬度專用迴圈研究

2026-12-12；PC-BRANCH-PERL-GUOYU；基準 HEAD 063a6879378258439ff9b14e11695523fe854e38，分支 Perl+國語；變更前查驗分支未受保護，push／pull_request／workflow_dispatch 執行均為0。

## 研究變更
以 SHA256 鎖定兩個 V10 原始檔，採用可重現的 Python 產生器產生純 Perl 5.40 隔離候選。每層依來源及目的寬度選擇一個專用函式，將核心加總直接置於狀態迴圈；子索引相對位移在更新前綴時預先乘以來源寬度，來源排名及目的位置以固定增量更新。緊密版以純量參照傳遞層資料，避免因修改引發整層複製。保留原合法轉移、精確索引稽核、邊數與溢位拒絕；核心測試與狀態迴圈由同一加總產生器產生。每狀態最多15條合法邊，B=10^17，每位累加含進位最大15(B−1)+14 < 2^63；未使用位的單次進位至多14。保留1–4位及有號64位元整數限制，不以浮點運算替代。未變更正式入口、上限或既有驗收。

## 量測結果
Linux x86_64，Perl 5.40.1、Math::BigInt 2.003002，ivsize=uvsize=8；每程序 VSZ 上限393216 KiB，timeout 120秒、終止寬限5秒；串列執行。基準V10兩檔及峰值包裝器 Git blob 均與歷史一致。V11兩候選皆語法通過，核心40項（含8項溢位拒絕），小型剖面127/127、1007索引狀態、992合法邊、8輸入拒絕、Catalan15=9694845、邊界2/2。各3個較大剖面的計數、狀態、邊數與既有獨立Python參照記錄逐項相等；此次未重跑已完成的獨立參照。

| 版本 | 12×4 秒 | RSS KiB | VmPeak KiB | 狀態／秒 |
|---|---:|---:|---:|---:|
| V10 緊密 | 6.88 | 16196 | 20792 | 173799 |
| V11 緊密 | 6.20 | 17756 | 22304 | 192860 |
| V10 陣列 | 6.43 | 30800 | 35904 | 185962 |
| V11 陣列 | 5.27 | 32344 | 37424 | 226895 |

相較本次同環境基準，耗時分別降低9.9%及18.0%。緊密版仍較省記憶體；陣列版更快，但兩者均低於269042狀態／秒（12×4需約4.44秒），因此未執行15×4、12×5。單次配對，不宣稱統計顯著；不得將不同環境歷史時間混為本次基準。

## 重現
於 qa/perl-guoyu 執行：
    python3 stage24_v11_generate.py packed stage24_layered_count_v10_packed.pl /tmp/v11_packed.pl
    python3 stage24_v11_generate.py array stage24_layered_count_v10_array.pl /tmp/v11_array.pl
    perl -c /tmp/v11_packed.pl
    perl -c /tmp/v11_array.pl
    (ulimit -v 393216; PEAK_FILE=/tmp/v11_peak /usr/bin/time -f 'ELAPSED=%e RSS_KIB=%M EXIT=%x' timeout -k 5s 120s perl stage24_linux_peak.pl /tmp/v11_packed.pl small)
    (ulimit -v 393216; PEAK_FILE=/tmp/v11_peak /usr/bin/time -f 'ELAPSED=%e RSS_KIB=%M EXIT=%x' timeout -k 5s 120s perl stage24_linux_peak.pl /tmp/v11_packed.pl count 4 4 4 4 4 4 4 4 4 4 4 4)
兩個產生檔不必提交：來源及產生器均鎖定，產物雜湊見證據。

## 裁定及下一步
第24階段仍開放；正式14／56上限及第23階段驗收不變。未執行 GitHub CI、Windows Native、排名／反排名驗收，未合併或發布。下一步研究減少前綴更新中的多層參照與重複係數查找（按群組預先配置係數、開啟／關閉偏移和最大位移）；維持索引稽核、40核心測試、127小型剖面、三剖面差分及同環境配對量測；只有達吞吐及記憶體門檻才擴大。優先速度較佳陣列版，並比較緊密版的記憶體優勢。不得降低驗收門檻。
