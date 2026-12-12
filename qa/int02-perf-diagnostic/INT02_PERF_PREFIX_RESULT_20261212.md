# INT02 PREFIX 单次诊断结果 — 2026-12-12

所有者决定11：技术实验无需逐项请示；保持既有隔离、资源上限和验收条件。仅为性能诊断，不是完整排名验收。

- 隔离QA测试提交 508c8c350bca5eb01123601e622f71550ec86835；生产分支原HEAD b1b44fd41701df0c4d1a862ac30f14a44646003e 不变。
- [运行48966734179](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48966734179)，作业150608093970，attempt1，completed/success；名称锁48966734161 success。全部步骤成功。
- [原始工件16613656493](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48966734179/artifacts/16613656493)，148188字节，SHA256 0aa92d402792f7e4be0cccae5c4a620268cfc037dbc7cc3bc935aa14ca4f575c，独立下载复算一致，CRC16/16，清单15/15。固定二进制SHA256 4d2ee6bf304c4ac0e23fb6433cc5362ea2af5e7a372e69313d74c0a043bbe3cd；模型SHA256 eb2a1060c6c854e49e4b4f2ad1623ab6647b3b4142c83c8c023f777bc13cfdfe。
- 独立Python逐项解析原始日志，48/48阶段与每个操作的五个计数及模型全部相同；行收据一致。主动停止46/128，内部状态98，原生退出0，无排名输出，输入保留，最终live=arena=0。CPU 1.77秒，墙钟1.78秒，RSS 214288 KiB；全部低于既有上限，峰值live134857。
- 日志将阶段/月份内采样累计值按检查点输出，不能把273条计时行直接相加。按(阶段,月份,操作)选取最后累计值，15组，组内时间单调；总计1615206184ns。FREE-A 1355869427ns（83.944%采样服务时间，约76.6%进程CPU）；23078次调用，393388个A块，登记扫描步数0。MUL 62813861ns，5741次调用，134769基本乘积对；ADD 62010702ns；MUL-SMALL-N 53960791ns；DIV-SMALL-N 52205408ns；EXPORT-CHUNKS 17962400ns；COPY 10383595ns。早期PREFIX中FREE-A占主导，后期的大块乘法未测量；不能外推完整5778天计算时间。登记扫描为0不等于已证明释放链的具体耗时机制。

下一步：在隔离QA分支静态检查FREE-A的登记定位、反向链重建、逐节点释放及分配器开销；用同一独立模型和固定输入设计更细粒度的有界诊断或候选优化，先校验语义、输入所有权、异常释放及资源边界，再运行必要的一次性独立实验。不盲目重跑原PREFIX或SMALL，不扩大既有资源限制，不声称full_rank_accepted，不修改生产/main，不合并或发布。
