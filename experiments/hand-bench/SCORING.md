# 琴键轨迹复核

用 `--key` 复核 1 kHz 单键连击的时序和接触，用 `--sequence` 核对跨键顺序和释放，用 `--chord` 测量一个和弦的起音时间差。三种模式都只需 Python 和 NumPy。在仓库根目录运行测试。

```sh
python -m unittest discover -s experiments/hand-bench -p "test_*.py" -v
```

输入需要包含命名数组的 NPZ 文件。可用 `np.savez` 或 `np.savez_compressed` 保存。单个 `np.save` 生成的 NPY 数组即使改名为 `.npz` 也无法使用。遇到空文件、压缩包截断或误传 NPY 时，命令行会将错误写到标准错误流，以状态码 2 退出，不输出评分 JSON。

## 按相同工况比较两种方法

总通过数增加时，哪些原来通过的工况反而失败了？用 `compare_cases.py` 复核仓库已有的[双探针标定结果](../two-probe-calibration/scores.csv)。在仓库根目录运行以下命令，仅需 Python 标准库。

```sh
python experiments/hand-bench/compare_cases.py experiments/two-probe-calibration/scores.csv --stage fresh --reference B --candidate AB --expected-cases 160
```

在这 160 组仿真中，B 通过 134 组，AB 通过 156 组。两者共同通过 132 组，共同失败 2 组。AB 挽回 24 组，但在工况 `19` 和 `70` 上退步。输出中的 `gained_cases` 和 `lost_cases` 分别列出这两类工况，方便回查轨迹。

新实验可按下表保存为 UTF-8 CSV。先固定工况、判据和重复试验的汇总方式。每个阶段内，每种方法对每个工况只写一行，`passed` 用 1 表示通过，0 表示失败。

```csv
stage,case,method,passed,min_speed_m_s
test,soft,A,1,0.30
test,hard,A,1,0.50
test,hard,B,0,
test,soft,B,1,0.28
```

选择 `--stage test --reference A --candidate B --expected-cases 2`。工具按工况编号配对，忽略其他阶段和方法。编号去掉首尾空白后按文本区分，重复、空白或两方编号集合不一致都会报错。建议填写 `--expected-cases`，这样即使双方都漏记同一行也能发现。编号和数量相符仍需另查负载、动作和采样条件是否一致。

可选列 `min_speed_m_s` 记录同一键程位置处各次击键中最低的下行速率，单位 m/s，缺测留空。仅在双方都通过且均有读数时比较。示例中 `soft` 的 B 较慢，`hard` 计入退步工况，不参与速度比较。`speed.compared` 是可比组数，`at_least_reference` 含相等，`slower_cases` 和 `missing_cases` 列出较慢和缺测的共同通过工况。省略整列时不报告速度。键速不改变原有通过判定，不能据此推断指尖力或音量。

### 逐组比较最低键速

两种方法都能完成击键时，可以再看候选方法的最低键速达到参考方法的几成。将上面的 CSV 保存为 `speeds.csv`，运行以下命令。

```sh
python experiments/hand-bench/compare_cases.py speeds.csv --stage test --reference A --candidate B --expected-cases 2 --speed-ratios
```

工具先在每个可比工况内计算候选最低键速除以参考最低键速，再对这些比值取中位数。示例中仅 `soft` 满足条件，`speed.ratios.compared` 为 1，`median` 和 `minimum` 均约为 0.9333，即参考值的 93.33%。`minimum_cases` 列出所有并列最低的工况编号。

只有双方都通过、均有读数且参考键速大于零的工况才计入比值。参考值为零的已测工况列入 `zero_reference_cases`，仍参加原有的快慢比较。参考值为正、候选值为零时比值为零。没有可用比值时，中位数和最小值均为 `null`。此选项要求提供 `min_speed_m_s` 列，省略选项时输出保持不变。

## 试算两次 E3

在空目录用 Python 生成一份示例 NPZ。第 32 列对应 MIDI 52，其他键保持静止。

```python
import numpy as np

stroke = np.zeros((400, 88))
stroke[99:149, 31] = 1
stroke[299:349, 31] = 1
tip = np.zeros(400, dtype=bool)
tip[[98, 298]] = True
np.savez("example.npz", stroke=stroke, targets=[[100, 150], [300, 350]], tip_contact=tip)
```

在仓库根目录运行下列命令，把文件名换成示例文件的路径。

```sh
python experiments/hand-bench/score_trace.py example.npz --key 52
```

结果应包含 `events=[[100, 52, 150], [300, 52, 350]]`、`matched=2`、`notes_ok=true` 和 `tip_verified=2`。仅凭目标指尖记录无法排除其他部位的误碰，故 `contact_ok=null`。有独立接触记录时，可传入 `--unexpected-count N`。此时只有所有目标均有指尖接触证据且 N 为零才通过接触检查。

## 单键模式的数据和判据

- `stroke` 是 T × 88 的有限实数数组，按 MIDI 21 到 108 排列，行程以满行程为 1。第 0 行对应第 1 ms 末。每个键独立在行程达到 0.9 时触发，低于 0.2 时释放。事件依次记录起音毫秒、键号和释放毫秒，未释放记为 `null`。
- `targets` 是按起音严格递增的整数毫秒对，每行给出同一目标键的起音和释放。按时间顺序一对一配对，起音相差须严格小于 400 ms。过早的触发算额外音，过期的目标算漏音。相邻窗口重叠时优先匹配最早可用的目标。
- `notes_ok` 沿用[短段时序门槛](../../BASELINES.md)。起音和松键最大绝对误差分别不超过 50 和 100 ms，且没有漏音、额外音或悬键。相邻键触发也算额外音。
- `tip_contact` 是长度 T 的布尔数组。对每个配对触发检查起音当毫秒及之前 70 ms 内的目标指尖接触。音符、接触分开报告。该工具不验证关节越界、数值稳定性或实机能力。

## 复核跨键顺序

假设只记录了 MIDI 58 到 60 三个连续琴键，每 500 微秒采样一次。下面的合成数据先触发第一键，再触发第三键，最后回到第一键。

```python
import numpy as np

strokes = np.zeros((6, 3))
strokes[0, 0] = strokes[2, 2] = strokes[4, 0] = 1
np.savez("sequence.npz", strokes=strokes)
```

```sh
python experiments/hand-bench/score_trace.py sequence.npz --first-key 58 --step-us 500 --sequence 58 60 58
```

序列模式读取 NPZ 中名为 `strokes` 的归一化键程矩阵，形状为采样数 × 键数，每项必须是有限实数。第一列是 `--first-key`，其余按半音递增，范围限于 MIDI 21 到 108。必须提供正整数采样周期 `--step-us`。第 0 行对应第一个采样周期末。起音和释放使用与单键模式相同的行程阈值。

示例的 `events_us` 为 `[[500, 58, 1000], [1500, 60, 2000], [2500, 58, 3000]]`。每项依次是起音微秒、MIDI 键号、释放微秒。没有释放的键记为 `null`，计入 `held`。

只有记录区间内所有触发的键号与目标顺序完全一致、起音时刻互不相同且所有键最终释放时，`sequence_ok` 才为真。允许前一键延续到后一键起音之后。该模式无法判断记录区间之外的误触，也不评估节奏、指尖接触或演奏力度。

## 测量一个和弦的起音时间差

截取一次合按的完整记录，保留按下前和释放后的采样。和弦模式沿用序列模式的 `strokes`、键号范围和采样周期。目标至少包含两个互不重复的键，顺序任意，允许同时起音。下面用合成轨迹演示如何检查 MIDI 60、64、67 构成的和弦。

```python
import numpy as np

strokes = np.zeros((30, 8))
strokes[1:25, 0] = 1
strokes[9:26, 4] = 1
strokes[21:27, 7] = 1
np.savez("chord.npz", strokes=strokes)
```

```sh
python experiments/hand-bench/score_trace.py chord.npz --first-key 60 --step-us 1000 --chord 60 64 67
```

第 0 行是第 1 毫秒末，此例实际起音为 2、10、22 ms。`onset_spread_us` 为最晚减最早起音，即 20,000 微秒，正好满足[同拍上限](../../BASELINES.md)。将第三键的起始行改为 22，时间差增至 21,000 微秒，`chord_ok` 变为 `false`。

每个目标须恰好触发一次，记录中没有额外触发或悬键，且时间差不超过上限，`chord_ok` 才为真。`missing` 统计漏掉的目标，`extra` 统计非目标触发和目标重触。漏音或目标重触时，时间差记为 `null`。此项只检查记录范围内的音符和相对起音时间，不检查按住的时段是否重叠、对谱误差、指尖接触或实际发声。

## 单独核对限扭时长

即使所有音符都命中，关节也可能长时间受限。三种模式都可以在 NPZ 中加入 `torque_clipped`，或向 `score`、`score_sequence`、`score_chord` 传入同名关键字参数。它是与键程逐行同步的 T × A 布尔矩阵，每列代表一个记录轴，至少一列。某轴在该采样周期内发生限扭时填 `True`。单键模式每行 1 ms，序列和和弦模式每行使用 `--step-us` 指定的时长。

在上面的跨键示例中，用以下代码替换保存文件的一行，然后运行同一条评分命令。

```python
flags = np.zeros((6, 2), dtype=bool)
flags[0:2, 0] = True
flags[1:3, 1] = True
np.savez("sequence.npz", strokes=strokes, torque_clipped=flags)
```

输出增加 `torque_clipping`。在这段 3,000 微秒的记录里，两轴各限扭 1,000 微秒，其中 500 微秒重叠。任一轴受限的累计时长为 1,500 微秒。

```json
{"duration_us": 3000, "any_axis_us": 1500, "per_axis_us": [1000, 1000]}
```

统计覆盖整段记录，包括音符之间的空隙。`per_axis_us` 沿用输入列序。缺少矩阵时省略整个字段，提供全假矩阵时才报告零限扭。该统计独立于音符、接触和顺序判定。它只汇总已记录的标记，无法推断未记录轴的状态、实际输出力矩或温升。
