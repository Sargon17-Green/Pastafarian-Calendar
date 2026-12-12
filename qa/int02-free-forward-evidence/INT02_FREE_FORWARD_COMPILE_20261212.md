# INT02 单遍正向释放候选仅编译核验 — 2026-12-12

- 固定候选提交 97a389f70d538571fd021aa6e2f0296933f5fb69，生产HEAD b1b44fd41701df0c4d1a862ac30f14a44646003e 未变；原始候选优化隔离于生成覆盖层。名称锁48977619799成功；仅编译[运行48977619841](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977619841)、作业150642640037全部步骤成功。
- [工件16618058101](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977619841/artifacts/16618058101)，168893字节；下载原始ZIP复算SHA256 c39f17c4be26ba6cbb03efbda7f0510126022bc51aa2c05b2ef67d37e77a746d，与API及上传日志一致。CRC13/13；清单中包内6项实际字节逐项匹配，9项仓库源文件从固定提交读取并复算匹配，合计15/15。首次手工转录profile.c的预期值比较为不等，随后以ZIP内实际清单字符串与独立复算值直接核对一致。
- GnuCOBOL 3.1.2.0严格编译成功，日志仅见_FORTIFY_SOURCE重复定义警告；25350组抽象释放模型一致，生成器反变换及唯一锚点通过。候选覆盖层SHA256 214214ab23f0e6a970d505c4fec3d1c12d7eb76edaa3455c25b14d5c076e0d7f；候选二进制SHA256 aacd4b43d4fb3a166e2ada3b07c6ca169328e60a51c9062bcfb82a6a40a36364；独立几何模型SHA256 eb2a1060c6c854e49e4b4f2ad1623ab6647b3b4142c83c8c023f777bc13cfdfe，与先前固定模型一致。
- 工件native-state.txt明确NATIVE=NOT_RUN；仅编译通过。未获得释放语义的COBOL原生结果、实测性能提升或完整排名验收。
- 下一步：设计独立有限原生释放语义与所有权差异测试，以原服务及候选服务相同输入对照固定预期收据；规范零、单块/多块（含1074块）、负值、登记与非登记、多活句柄、嵌套作用域及可安全构造的短链状态49。验证注销、清零、其他所有者描述符和数值不变、最终live/arena归零；保留CPU55/60秒、AS805306368字节、墙钟85+5秒、峰值200万节点。不重复原SMALL/PREFIX，不修改生产、不运行完整最大几何、不合并发布。
