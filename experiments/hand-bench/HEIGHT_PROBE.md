# 离线复核白键平面高度

手与键面的相对高度改变时，即使按键顺序正确，键程也可能不足。用食指、中指、无名指各自的接触读数，估算相对已知零位的共同偏移。正值表示手相对键面更高。全程使用毫米，输入须来自同一模型、同一零点和相同的探测动作。

## 已有三指读数

从仓库根目录运行，需要 Python 和 NumPy 1.20 或更新版本。

```sh
python experiments/hand-bench/height_probe.py --reference-mm 0.10 0.12 0.08 --readings-mm 1.10 1.12 1.08
```

这组合成数据的 `offset_mm` 为 1.0。先求两组三指读数各自的中位数，再用待测值减去零位值。每组的三个原始值都须有限且绝对值小于 2.8 mm，组内最大值与最小值之差不得超过 0.35 mm。任一组不合格就停止计算。直接输入读数时，输出的 `detected_ms` 为 `null`。

## 从跟踪误差找到接触时刻

可用 `--trace` 代替 `--readings-mm`。NPZ 中两个数组共用从 0 ms 开始的 1 kHz 时间轴，至少 171 帧。手指顺序均为食指、中指、无名指。

| 数组 | 形状 | 每帧含义 |
| --- | --- | --- |
| `error_deg` | (T, 3, 3) | 每指的目标角减编码器读数，单位为度。依次为 MCP 屈伸、PIP、DIP |
| `height_mm` | (T, 3) | 由外部正运动学计算的每指带符号高度读数，尚未扣除零位 |

按此模型的关节正方向，每指取 `MCP - (PIP + DIP)`。用第 90 至 159 ms 的中位数作为自由运动基线。在 170 至 1100 ms 内，最近 7 帧（含当前帧）的均值高出基线至少 0.055° 时，记录该指首次触发的时间及该帧的高度。缺少任一指的触发就报错。示例数据可用以下 Python 代码生成。

```python
import numpy as np

errors = np.zeros((220, 3, 3))
heights = np.zeros((220, 3))
for i, start in enumerate((180, 190, 200)):
    errors[start:, i, 0] = 0.07
    heights[start:, i] = (1.10, 1.12, 1.08)[i]
np.savez("example.npz", error_deg=errors, height_mm=heights)
```

```sh
python experiments/hand-bench/height_probe.py --reference-mm 0.10 0.12 0.08 --trace example.npz
python -m unittest discover -s experiments/hand-bench -p "test_height_probe.py"
```

预期三指分别在 185、195、205 ms 触发，偏移为 +1.0 mm。此例只检验离线计算。更换采样周期、关节方向或模型时需重新验证阈值。共同偏移无法说明键面倾斜或单键高度，也无法独立验证实际接触、指尖力或绝对位置。工具不发送控制指令。
