# Project 89 — Bimanual Piano Robotics

Two OpenArm 2.0 arms and dexterous hands at the piano. This project studies how wrist position, actuator response and keystroke timing affect synchronization in simulation. Hardware validation is still ahead.

Project 89 研究如何让两条 OpenArm 2.0 机械臂配合自研灵巧手，在钢琴上按谱演奏。我们用琴键反馈检查每个音何时响起、何时松开，以及双手能否在换位后保持同步。

**当前进度**　双臂触键、校准与关节负载已完成初步仿真。自研手从四轴食指的结构设计和带载测试开始。整曲演奏和实机性能仍待验证。

[演奏基准](BASELINES.md) · [装配与标定](BUILD.md) · [协作约定](AGENTS.md) · [来源和版本](upstreams.lock.json)

## 现在做什么

**当前优先 P2，先设计一根四轴食指。** 自研手对标 [WUJI Hand 2.3 Beta 的公开性能](hardware/hand/README.md)，每手五指、每指四个独立控制轴。用厂商数据和台架实测确定关节指标，再用钢琴验收。保留 OpenArm 2.0，ORCA、STS、Shadow 等历史结果继续用作对照。

| 工作 | 先回答这个问题 | 第一份交付 |
|---|---|---|
| [关节驱动器](hardware/arm-drive/README.md) | 谐波减速器能否在实际持载和换向中改善关节精度，代价多重？ | J4 现有驱动与候选关节的剖面、扭矩转速表和带载误差预算 |
| [自研灵巧手](hardware/hand/README.md) | 四个独立旋转轴怎样放进一根食指，带载性能和散热如何验证？ | 等比例剖面、驱动器候选、质量预算和单指台架方案 |
| [主线验收](BASELINES.md#piano-next) | 慢响应的手重调控制后能否准时松键，RL 还能提升多少？ | 常规控制与小幅动作修正策略同条件对照，复测未调参的片段 |

**近期顺序**　单指台架与模型核对 → 五指与腕部集成 → 双臂琴位标定 → 同条件比较常规控制和 RL。P0 训练流程检查与 P1 首曲准备可并行。先核对琴位、负载和轨迹，再判断是否需要更换臂关节。

## 已经知道什么

| 证据 | 结果与限制 |
|---|---|
| [WUJI 早期模型](BASELINES.md#wuji-reference) | 双手片段命中 34/34，逐帧 F1 为 0.936。琴低 2 mm 降至 23/34，输入已知偏移并只修正双臂后回到 34/34。使用 Beta 1 模型，尚未实测 |
| [双臂演奏与负载](design/arm-load/fairing/README.md) | ORCA v2 加原臂用预规划动作弹中 34/34。换回早期 STS 手部响应后，沿用同一指令降到 21/34，单改 J4 仍是 21/34。两种响应都还没有实测标定 |
| [双手试按校准](experiments/two-probe-calibration/README.md) | 社区 STS 模型中，两次换按法通过 156/160，重复相同按法通过 135/160。改变琴键回弹后有[误放行案例](experiments/two-probe-calibration/LESSONS.md) |
| [Shadow 短任务策略](BASELINES.md#piano-next) | 三个种子都通过 6 击练习，延长至 30 击只有一个仍满足时序。完整 RoboPianist 训练还没跑通 |
| [转接件复核](design/orca-adapter/VERIFICATION.md) | 早期 STS 安装概念有夹爪干涉和腕部超限。ORCA v2 的后续布局不能替代该接口的实物验证 |

## 演奏里程碑

| 阶段 | 交付与验收 | 当前状态 |
|---|---|---|
| P0 原版基准 | 固定版本与配置，验证训练流程，保留示例训练、权重、视频与逐次评价 | 官方示例动作已回放，入口 8 项主机测试通过，真实训练流程待跑 |
| P1 整曲仿真 | 固定乐谱、MIDI、指法和速度，从片段扩展到整曲，记录错音、漏音和时序偏差 | 测试文件与实验配置待确定 |
| P2 自研手 | 四轴食指台架、20 轴整手与腕部接口，复核音阶、和弦、复奏及首曲片段 | 已整理 WUJI 公开指标，待做单指结构和带载验证 |
| P3 OpenArm 联合仿真 | 手臂与手联合模型、琴台布局、质量、限位和碰撞，双手跨键与完整首曲 | 已试 STS 和弦校准、ORCA v2 与 WUJI Beta 1 双手片段。自研手及完整首曲待验证 |
| P4 真实演奏 | 从单键到片段、整曲；同步记录命令、关节反馈、实际 MIDI/音符与视频 | 平台未验收，未执行 |
| P5 回归与泛化 | 硬件改动后复测相同片段，逐项登记完整演奏结果，再用未参与调参的片段评估统一模型 | 整机回归和跨任务评估待完成 |

除了按谱弹准音高和时值，还要检验力度层次、连奏与断奏。按编曲版本统计曲目覆盖。片段、降速和人工接管分别标记。验收阈值在正式评估前冻结。

## 实验与技术档案

- [ORCA STS 右手仿真](experiments/orca-openarm/README.md) · [双臂负载筛选](design/arm-load/README.md)
- [可复用 RoboPianist 运行入口](experiments/robopianist/README.md)
- [RoboPianist 原论文](https://arxiv.org/abs/2304.04150) · [复现版本与适配说明](experiments/robopianist/NOTICE.md)
- [已有材料与 CAD 证据](design/material-review/README.md)
- [已有离线模型实验](experiments/offline-inference/README.md)

## 既有成果与保留边界

原 CAD、标准接口与材料/结构结果保留。原 J4/J6 同外形换 PLA 未通过既定筛查；外壳设计不改变这个结果，刚体弹琴仿真也不能证明结构刚度或制造可行性。制造方案仍依据实际接口和验证决定。

原 Fault Injection 问题仍可在稳定的弹琴平台上研究：动作扰动是否预测真实延迟、力矩限制等条件下的演奏失败。它不再是当前主线的必经阶段；旧研究协议保留在 BASELINES，其他历史技术记录保留在版本历史，尚无该研究的实机结果。论文贡献须由具体对照实验支撑，不能把集成、换壳或引用开源项目直接算作新方法。

OpenArm 机构来自 Enactic；RoboPianist 环境和训练方法来自原作者。自研手、外壳、适配代码与实验结果分别注明来源和完成状态。引用、许可证与原作者署名保留。
