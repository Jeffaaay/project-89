# Project 89 — Bimanual Piano Robotics

Two OpenArm 2.0 arms and dexterous hands at the piano. This project studies how wrist position, actuator response and keystroke timing affect synchronization in simulation. Hardware validation is still ahead.

Project 89 研究如何让两条 OpenArm 2.0 机械臂配合自研灵巧手，在钢琴上按谱演奏。我们用琴键反馈检查每个音何时响起、何时松开，以及双手能否在换位后保持同步。

**当前主线在 P2，验证一根左食指。** [A11 数字样机](hardware/hand/index-a11/README.md)沿用舞肌 2.3 外形，集成四轴驱动、三段卷带和八块编码器读头板。固定腕位每秒 8 击，模拟读数闭环下六档轻键通过 480/480，3 N 重键通过 0/80。大转角会撞壳。实物手和双臂还未集成。

[演奏基准](BASELINES.md) · [装配与标定](BUILD.md) · [协作约定](AGENTS.md) · [来源和版本](upstreams.lock.json)

## 系统怎么连

双臂负责把手腕送到目标琴键上方。手指负责按下、保持和松开。演奏是否成功，要看琴键实际响应和乐谱的差异。

```mermaid
flowchart TD
    score["乐谱、指法和节拍"] --> motion["双手动作与时序"]
    motion --> arm["OpenArm 2.0 左右臂 · 每臂 7 轴"]
    motion --> hand["自研手 · 每手目标 5 指共 20 轴"]
    arm --> wrist["腕部接口 · 位姿、载荷、供电与通信"]
    wrist --> hand
    hand --> keys["琴键接触与回弹"]
    keys --> check["对照乐谱检查音符、力度与时序"]
```

| 想了解什么 | 从哪里读 |
|---|---|
| 机械臂怎样换位，腕部能带多重 | [双臂负载](design/arm-load/README.md) · [手臂驱动研究](hardware/arm-drive/README.md) · [接口与装配](BUILD.md) |
| 哪个版本代表当前手指 | [A11 左食指](hardware/hand/index-a11/README.md) · [支架和装配](hardware/hand/index-a11/sensor/README.md) · [走线与供电](hardware/hand/index-a11/flex/README.md) · [按键闭环](hardware/hand/index-a11/control/README.md) · [版本索引](hardware/hand/README.md) |
| 哪些数据可以比较 | [演奏基准](BASELINES.md) · [试按校准](experiments/two-probe-calibration/README.md) · [手部台架工具](experiments/hand-bench/) |
| 怎样运行训练基准 | [RoboPianist 入口](experiments/robopianist/README.md) · [固定的上游版本](upstreams.lock.json) |

图中是目标系统。**分清机械臂底座、末端手和验收程序，就能看懂各目录的关系。**

| 层次 | 仓库里的职责 | 现阶段能说明什么 |
|---|---|---|
| OpenArm 上游 | [固定来源与版本](upstreams.lock.json)记录 `openarm_hardware` 的机械图与物料、`openarm_description` 的连杆和关节、`openarm_mujoco` 的仿真模型、`openarm_teleop` 的遥操作参考 | 项目按这些来源对照尺寸和接口，来源记录不代表四套软件已经联调 |
| 整机机械接口 | [腕部和琴台](BUILD.md)连接手臂与手。[臂负载](design/arm-load/README.md)检查质量、力臂和关节负荷。[臂关节驱动](hardware/arm-drive/README.md)另做候选研究 | 早期 [ORCA v2 装臂](experiments/orca-openarm/README.md)用于布局和负载对照。换成自研手后还要重新核算 |
| 自研手 | [手部版本](hardware/hand/README.md)管理驱动、编码器、板卡、走线、装配和单指仿真。[台架工具](experiments/hand-bench/)负责采集与核对 | A11 只让一根食指闭环按键。其余手指作为邻近障碍参与几何检查 |
| 钢琴任务 | [演奏基准](BASELINES.md)规定如何评分。[RoboPianist](experiments/robopianist/README.md)管理训练对照，[试按校准](experiments/two-probe-calibration/README.md)连接按键动作与观测 | STS 用于早期校准，Shadow 用于训练对照。各硬件版本单独记分 |

日常从 `main` 阅读当前集成状态。手部每轮在 `hardware/hand/` 下新增版本目录，保留过去的测量和失败。最新单指复算入口为 `python -B hardware/hand/index-a11/verify11.py`，仅用标准库核表。完整三维文件和仿真原始轨迹单独归档，仓库保留[复算步骤和校验值](hardware/hand/index-a11/LOOP.md)。

## 现在做什么

**当前优先 P2，先校准手与琴键的模型。** 自研手对标 [WUJI Hand 2.3 Beta 的公开性能](hardware/hand/README.md)，每手五指、每指四个独立控制轴。用厂商数据和台架实测确定关节指标，再用钢琴验收。保留 OpenArm 2.0，ORCA、STS、Shadow 等历史结果继续用作对照。

| 工作 | 先回答这个问题 | 第一份交付 |
|---|---|---|
| [关节驱动器](hardware/arm-drive/README.md) | 谐波减速器能否在实际持载和换向中改善关节精度，代价多重？ | J4 现有驱动与候选关节的剖面、扭矩转速表和带载误差预算 |
| [自研灵巧手](hardware/hand/README.md) | 四个独立旋转轴怎样放进一根食指，带载性能和散热如何验证？ | 等比例剖面、驱动器候选、质量预算和单指台架方案 |
| [主线验收](BASELINES.md#piano-next) | 慢响应的手重调控制后能否准时松键，RL 还能提升多少？ | 常规控制与小幅动作修正策略同条件对照，复测未调参的片段 |

**近期顺序**　实物校准与复核 → 四轴食指设计与台架验证 → 五指与腕部集成 → 双臂琴位标定 → 同条件比较常规控制和 RL。P0 训练流程检查与 P1 首曲准备可并行。先核对琴位、负载和轨迹，再判断是否需要更换臂关节。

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
| P2 自研手 | 四轴食指台架、20 轴整手与腕部接口，复核音阶、和弦、复奏及首曲片段 | 已有[四轴食指候选](hardware/hand/index-a11/README.md)，待[实物配对校准](BUILD.md#hand-calibration) |
| P3 OpenArm 联合仿真 | 手臂与手联合模型、琴台布局、质量、限位和碰撞，双手跨键与完整首曲 | 已试 STS 和弦校准、ORCA v2 与 WUJI Beta 1 双手片段。自研手及完整首曲待验证 |
| P4 真实演奏 | 从单键到片段、整曲；同步记录命令、关节反馈、实际 MIDI/音符与视频 | 平台未验收，未执行 |
| P5 回归与泛化 | 硬件改动后复测相同片段，逐项登记完整演奏结果，再用未参与调参的片段评估统一模型 | 整机回归和跨任务评估待完成 |

除了按谱弹准音高和时值，还要检验力度层次、连奏与断奏。按编曲版本统计曲目覆盖。片段、降速和人工接管分别标记。验收阈值在正式评估前冻结。

<a id="p2-hand-milestones"></a>

### P2 自研手的六个里程碑

**当前处于第 1 步，实物校准待执行。** 已有固定腕部的五指 20 轴运动模型和虚拟琴键测试。两种模型能完成同一动作，只能说明该动作在给定假设下可行。还没有同一套硬件与模型的配对记录来判断预测误差。[A11](hardware/hand/index-a11/README.md) 是并行推进的单指研究。[A10](hardware/hand/index-a10/README.md) 保留端子、指腹和齿面接触的原始对照。[A09](hardware/hand/index-a09/README.md) 保留原装入路径和极限角复核。[A08](hardware/hand/index-a08/README.md) 保留分壳和原按键数据。[A05 和 A06](hardware/hand/index-a06/README.md) 保留作传动与走线对照。第 2 步正式验收流程仍待第 1 步通过后启动。

| 步骤 | 当前证据 | 进入下一步前要验证什么 |
|---|---|---|
| 1　整手架构与运动模型 | 已做单指复击和五指同按仿真，缺实物对照 | 按[实物校准方案](BUILD.md#hand-calibration)核对未用于调参的工况，记录误差、失败和适用范围。复核通过后再决定是否启动第 2 步 |
| 2　完整关节机械设计 | A05 已画出四轴传力路径，尚缺全套公差和实测 | 从四轴食指选一个关节，画出从电机到指节的传力路径，核对减速级、轴支承、输出轴承、锁紧、反驱和装配公差 |
| 3　驱动板、反馈与线束 | A11 的 23 个网络在零位几何连通。八块读头板有支承路径，主机和实物尚未接通。前版故障锁止 122/127，余下五例仍未解决 | 核对原理图、引脚复用、供电和保护。把板卡、编码器、接头及局部线装进同一份 CAD，检查全行程弯折和夹线 |
| 4　完整手指数字样机 | A11 重查 139 段进给并沿用两段掌座动作，120 项预组或成形仍有假设。固定中指时 705 条路径中 61 条碰到中指。让位能避开采样冲突，食指自身极限角仍撞壳 | 四轴食指能按顺序装拆，扫过全行程无干涉。将零件质量、惯量、回差和损耗写回模型，复测带载动作 |
| 5　整手工程仿真与对标 | 已有动作试验，缺完整结构与热验证 | 核对五指并发供电、温升、腕部负载和碰撞。用固定动作和未调参负载与舞肌同题比较，保留退步和失败工况 |
| 6　采购、加工与装配 | 未放行 | 核对物料清单、加工图、公差、线束图、装配顺序和台架方案。另行决定试制，单轴和单指实测合格后再扩大到整手 |

以上编号只用于 P2 内部。整手的运动回放可以提前筛选方案，不能替代第 4、5 步的工程验证。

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
