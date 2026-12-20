# RoboPianist 可复用基准入口

状态：2026-12-12 已完成源码核对、配置保存与 8 项主机测试；**未安装或运行 MuJoCo/JAX 训练，未获得演奏成绩**。这里保存下次实验直接使用的入口，不复制上游整个仓库。

[项目目标](../../README.md) · [评价协议](../../BASELINES.md) · [论文分析与失败经验](https://github.com/Jeffaaay/robotics-research-notes/tree/main/robopianist) · [来源与许可证](NOTICE.md)

## 保留了什么

- 原作者的 MuJoCo 琴键/Shadow Hand 环境与 DroQ/SAC 实现，以 immutable commit 固定。
- 乐谱当前/未来目标、指法引导、按键/错音与能耗奖励、受限动作空间等方法。
- `profiles.json`：可读也可执行的完整主要参数，不依赖口头记忆或 train.py 的隐含默认值。
- `run.py`：默认只打印配置；显式 `--execute` 才训练。支持原示例与自定义 MIDI/NoteSequence 路径。
- baseline 与 smoke 分开；保存解析参数、版本、运行依赖、指标、视频与 agent checkpoint。
- `test_runner.py`：验证入口及训练/评估状态隔离；没有把 fake 环境测试写成真实仿真通过。

这里的“baseline”是**锁定公开源码＋列明运行修正**，不是声称完全重现 2023 论文。

## 固定来源

| 来源 | Commit |
|---|---|
| [RoboPianist 环境](https://github.com/google-research/robopianist/tree/0d9736c64eba5faafdf214ed7d38d648ffbd5c7f) | `0d9736c64eba5faafdf214ed7d38d648ffbd5c7f` |
| [RoboPianist RL](https://github.com/kevinzakka/robopianist-rl/tree/f3b62a91910eceef6d7133b876407e4c962dccbe) | `f3b62a91910eceef6d7133b876407e4c962dccbe` |
| [Shadow Hand Menagerie 资产](https://github.com/google-deepmind/mujoco_menagerie/tree/1afc8be64233dcfe943b2fe0c505ec1e87a0a13e) | `1afc8be64233dcfe943b2fe0c505ec1e87a0a13e`，取自锁定 install_deps.sh |

这不是 Python/CUDA 依赖锁。上游 requirements 包含未固定版本的依赖；首次在目标环境通过 smoke 后，保留生成的 requirements.runtime.txt 与驱动信息，再确定可重装的环境快照。

## 参数起点

| 参数 | baseline | smoke |
|---|---|---|
| 基准环境 | [固定配置](profiles.json)中的内置任务 | 同左 |
| 环境步预算 | 5,000,000 | 6,000 |
| 随机探索 warmup | 5,000 | 5,000 |
| Replay capacity / batch | 1,000,000 / 256 | 10,000 / 256 |
| 评估间隔 | 10,000 步 | 6,000 步 |
| Checkpoint 间隔 | 100,000 步＋最后一步 | 6,000 步 |
| Control timestep / lookahead | 0.05 秒 / 10 步，未来约 0.5 秒 | 同左 |
| γ / 学习率 / 网络 | 0.8 / 三组均 0.0003 / 256×3 | 同左 |
| Critic / temperature | 两个 Q；dropout 0.01、LayerNorm；温度初始 1.0、自动调整 | 同左 |
| 动作与观察 | reduced action space、gravity compensation、primitive fingertip collisions、前一步动作/奖励观察 | 同左 |

source 中物理步长为 0.005 秒。策略 20 Hz 和物理计算 200 Hz 是两层频率。动作、观察维度应由实际环境 spec 记录，换手后不能沿用硬编码维度。

## 下次运行

### 1. 先预览，当前机器无需 RL 依赖

从项目仓库根目录运行：

```bash
python experiments/robopianist/run.py --profile smoke
```

这个命令不创建运行目录、不安装依赖、不启动训练。Windows 可以预览；实际执行限制为 Linux/WSL2 或 macOS，未验证原生 Windows。

两个配置的随机种子默认都是 42。可用 `--seed 0` 等参数覆盖。上游训练入口调用 `np.random.seed`，种子须为 0 到 4294967295 之间的整数，含两端。预览和实际执行都在创建运行目录前检查此范围，越界时退出码为 2。

### 2. 准备独立环境和两个上游 checkout

在已有可用的 Linux/WSL2 或 macOS 上，按[上游安装说明](https://github.com/google-research/robopianist/blob/0d9736c64eba5faafdf214ed7d38d648ffbd5c7f/README.md#installation)准备独立 Python 环境、MuJoCo、音频/视频系统依赖和 Shadow Hand 资产。以下命令只是后续操作说明，本次未执行：

```bash
mkdir -p work/vendor
git clone https://github.com/google-research/robopianist.git work/vendor/robopianist
git -C work/vendor/robopianist checkout 0d9736c64eba5faafdf214ed7d38d648ffbd5c7f
git clone https://github.com/kevinzakka/robopianist-rl.git work/vendor/robopianist-rl
git -C work/vendor/robopianist-rl checkout f3b62a91910eceef6d7133b876407e4c962dccbe
git -C work/vendor/robopianist submodule update --init --recursive
```

在环境仓库目录中运行其 `bash scripts/install_deps.sh`，再进行 editable 安装；该脚本会安装系统包、下载 soundfont 并固定 Menagerie，需要先阅读。使用同一 Python 环境安装 RL requirements，以及与本机驱动匹配的 JAX。JAX/CUDA 组合尚未验证，不把任意最新包组合当作已知可用版本。

```bash
python -m pip install -e work/vendor/robopianist
python -m pip install -r work/vendor/robopianist-rl/requirements.txt
```

上游示例使用 Linux EGL。启动器在 Linux 默认 EGL、macOS 默认 GLFW；可通过 MUJOCO_GL 显式指定。CPU 只在明确添加 `--allow-cpu` 时允许执行，不承诺运行速度。训练前核对 GPU、驱动、系统内存与磁盘；完整 replay buffer 主要占用主机内存，不能只看显存。

### 3. 跑短程 smoke

```bash
python experiments/robopianist/run.py --profile smoke \
  --env-root work/vendor/robopianist \
  --rl-root work/vendor/robopianist-rl \
  --output-dir work/runs/robopianist-smoke-001 \
  --execute
```

smoke 跨过 warmup，执行梯度更新、一次评估及最后 checkpoint。只有实际完成后才能标记 simulation smoke passed。输出目录必须不存在；旧运行不会被覆盖。

### 4. 完整原版示例

smoke 通过并检查产物后，用相同参数路径改为 `--profile baseline` 与一个新的输出目录。建议对 seed 42、43、44 分别运行；一次一个配置，先估计耗时和资源，再安排完整预算。训练过程默认禁用 W&B 云上传，指标写在本地。

### 5. 自定义乐谱

在命令中加入 `--midi /absolute/path/to/score.proto`，也支持 `.mid`。记录所用编曲、来源、速度、截取区间和文件 SHA256。自定义乐谱的结果与内置基准分开报告。

锁定 suite.load 本身支持 midi_file，但原 train.py 未暴露参数；本入口将它接通。原始 MIDI 通常没有指法；has_fingering 是上游启发式检查，不证明指法语义正确。当前环境在缺失指法时使用 OT fingering reward，需要记录并与人工指法基准区分。不是把 `--disable-fingering-reward` 当成真正“无任何指法 shaping”的消融。

## 运行产物与边界

每次实际执行保存：
- request.json、resolved-args.json、profiles.snapshot.json；
- run.snapshot.py、train.adapted.py，便于核对实际运行代码；
- runtime.json、requirements.runtime.txt，记录 Python、设备、关键库与完整 pip freeze；
- metrics.jsonl：训练/评估指标与环境步；eval/：评估视频；
- agent-XXXXXXXXX.msgpack、latest-checkpoint.json：agent 状态、步数与哈希；
- status.json：preflight/running/completed/failed_or_interrupted；
- 自定义曲目额外有 midi.json：路径、哈希、音符数、时长和上游指法判断。

Checkpoint 使用 Flax serialization 保存 agent（含参数、优化器与 agent RNG）；不包含 replay buffer、环境和所有宿主 RNG，**不是精确续训快照**。加载时需相同配置/spec 初始化目标 agent，再使用 `flax.serialization.from_bytes`；独立播放/续训 CLI 尚未实现，不把保存成功等同于实机部署可用。train.adapted.py 是审计产物，通过启动器注入保存回调，不作为独立运行文件。

## 对上游 runner 的明确改动

1. 原 eval 循环覆盖训练循环的 timestep；本入口改成独立 eval_timestep。主机 fake 环境能重现原版错误，并验证修正后训练观察不中断；尚未测量这对真实 RL 分数的影响。
2. 原脚本评估后删除视频；本入口保留视频。
3. 原脚本没有 checkpoint；本入口周期性与结束时保存 agent。
4. 将 Args 的 SACConfig 默认值改为 dataclass default_factory，保持默认数值并兼容 Python 3.11+ 的可变默认值检查。
5. 增加本地 JSONL、运行快照与自定义 MIDI 参数；不修改 sac.py 或环境 reward 函数。

适配时检查预期源码片段只出现一次，来源不符则失败；实际运行也校验 checkout commit 和 tracked 工作区，Menagerie 单独校验。以上是运行维护改动，不能表述成新的 RL 算法。

## 论文、运行脚本与当前环境的差异

- γ：公开 run.sh 为 0.8；论文表为 0.99，消融讨论为另一组范围。这里以锁定 run.sh 为起点。
- 激活：当前 SACConfig 为 GELU，论文附录为 ReLU。
- 物理频率：当前代码为 200 Hz，论文描述低层 PD 500 Hz。
- 当前 reward 还包括 sustain/forearm，缺失指法使用 OT；不能只用论文三项简式描述当前源码。
- 本体是 Shadow Hand 与前臂滑轨，尚无 OpenArm、自研手、外壳或真实琴键标定。

## 验证入口

```bash
ROBOPIANIST_UPSTREAM_TRAIN=work/vendor/robopianist-rl/train.py \
  python -m unittest discover -s experiments/robopianist -p test_runner.py -v
```

若不设该变量，上游循环相关 4 项会明确 skip，只运行其余 4 项。2026-12-12 在 Windows Python 3.12.10 主机，用固定 train.py 运行 **8/8 通过**：无依赖 dry-run、基准/短程配置、源码不匹配拒绝、原版状态错误复现、修正后状态/视频/保存回调、MIDI 参数传递、独立 dataclass 默认配置。未加载 JAX/Flax/MuJoCo，未证明依赖兼容、checkpoint 实际序列化、GPU运行或曲目成绩；这些是下一次 smoke 的必查项。
