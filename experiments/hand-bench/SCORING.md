# 琴键轨迹复核

用 `--key` 复核 1 kHz 单键连击的时序和接触，用 `--sequence` 核对连续一段键盘上的按键顺序和释放。两种模式都只需 Python 和 NumPy。在仓库根目录运行测试。

```sh
python -m unittest discover -s experiments/hand-bench -p "test_score_trace.py" -v
```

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
- `tip_contact` 是长度 T 的布尔数组。对每个配对触发检查起音当毫秒及之前 70 ms 内的目标指尖接触。音符、接触分开报告。该工具不验证限扭、关节越界、数值稳定性或实机能力。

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
