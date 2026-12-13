# 双块乘法编译文件名修正（2026-12-13）

[运行 49104453125](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104453125/job/151049746458) 对应隔离提交 83a34dbb5810993802e3d4041175716c0b94e8bc，首次失败，退出 1。名称锁 49104453048 通过。[工件 16672615679](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104453125/artifacts/16672615679) 共 196686 字节，独立 SHA256 为 9689c06418561950bbc74a07fb18f100269402754a5b1407dee6e7a117a1bd98，35 项 CRC 和 34 项清单全部通过。

静态模型、生成源和冻结输入摘要通过。GnuCOBOL 3.1.2.0 的翻译日志明确指出文件基名 double 与 C 关键字冲突，尚未产生 C 文件、可执行文件或原生结果。日志 SHA256 为 a7c986a1fb094e5d5b86dc76bd7af9505c28221ea0225ac9847df787f84fb685。失败作业已停止，保留现场，不重试。

新工作流仅在独立路径和固定父提交首次推送时运行。保留原生成器和源文件，增加逐字节相等的 pairwide.cob 编译副本。翻译、编译、二进制及其收据使用新基名。先核对源摘要 0021827cd81d14c583f658dd4ffd4a25b6f768b238eaa207286555b3447cf9cf，再用 cmp 比较副本。标记副本、数值模型、编译选项、原生门槛、资源限制及失败停止规则沿用[双块验证合同](../int02-index-double/README.md)。未改生产、历史工作流或授权标记。
