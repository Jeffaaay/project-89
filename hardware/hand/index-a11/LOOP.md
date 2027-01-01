# A11 核对与复算

基线为 9a872d88c701f0ec71afc58e5a49c0b85fb55665。研究分支 research/compact-hand-a11 新增 hardware/hand/index-a11，主线同步 README.md 和 hardware/hand/README.md。任务为保留舞肌外形和轴线的单根左食指，固定腕位，无外部设备。本轮没有制作、联系供应商或通电。

## 试了哪些取舍

| 问题 | 本次对照和结果 | 代价与判断 |
|---|---|---|
| 怎么夹读头 | [T2 薄壁支架](sensor/README.md)与延长脚。前者夹爪每侧 0.185 mm²，后者 0.528 mm²。新件 X/Z ±50 µm、Y ±25 µm、两向倾角 ±0.15° 时，重建胶膜的 32 角点无硬碰 | 选延长脚，胶缝波动约 15–105 µm。仍须实测固化偏转、排线拉力。后装端子未跟着这些偏差复核 |
| 怎样减小卷带回弹 | [18 µm 铜](flex/README.md)保留轮廓、改变自然曲率与夹内扇出。回弹矩峰值 0.0832 → 0.0298 mN·m，最靠近弯区的过渡柱由 11 后移至 108.4 µm。F4 两端 ±2° 和 ±2 µm 的 48 组只过 34 组 | F4 全程应变变幅仍约 0.157%。[本轮姿态](flex/actual.csv)准静态回算，含预置 223 帧最大变幅 0.09621%，连击阶段 151 帧最大 0.00660%。未把卷带反力回灌控制模型，疲劳未知 |
| 压降能否接受 | [电源扫描](flex/power.csv)按 3.53 V ±0.5%，两颗关节读头同时转换 72/72，最远 M5 最低 3.0844 V。四颗同时转换压力条件 12/12 最低 3.0093 V。换 12 µm 铜只过 9/12 | 18 µm 仅供试条验证，压降余量小。M5 0.55 A 静止扫描仅过 21/27。控制电流、母线电流与实测温升不能互换 |
| 齿面和反馈 | [三组对照](control/clocksummary.csv)沿用 A10 刚性传动，分别为原理想输入、统一控制时钟的理想输入、模拟读数经 C11 解码。各 112 组各五击，六档轻键各 480/480，3 N 各 0/80 | 轻键最差回位 0.279、0.351、0.382 mm。C11 重键最深 0.06292 mm。最坏轻键力峰 4.115 N。时钟边界也会影响差值，不能只归因于编码器。原[软约束反例](../index-a10/LOOP.md)仍保留 |
| 步骤是否受阻 | [主件](assembly.csv)139 段 30,884 个近邻配对位置，[导体](lines.csv)30 段 301,175 个，间距 ≤0.060 mm，无未解释阻挡。[掌座](../index-a09/palm/README.md)另两步沿用旧证据。[合壳](closure.csv)0/84,802，[临时工具](tool.csv)另查 | [装配接触](fit.csv)有 144 条配合记录。第 58 步同轴弧面网格 66/251 穿入，[原始 STEP](sensor/rail.csv)复核 0/251。名义等径配合仍需公差。各分装工位独立，预组、拆卸和全部工具可达未验证 |
| 指腹受力 | 动画工况共 370,000 步，193,243 步接触。[名义支承](scene.csv)假定胶层模量 1 GPa，键向位移峰值 3.63 µm，法向拉应力峰值 4.46 MPa | [16 种偏位](scene_corners.csv)可到 9.67 MPa。基于分布弹簧和刚性被粘物。接触刚度、粘接强度和寿命未知 |

## 运动冲突分开计数

1. [网格 0](grid0.csv)、[网格 1](grid1.csv)、[网格 2](grid2.csv)合计 705 姿态，每姿态按组筛 34,199 对。另按[闭环实际姿态](exact.csv)检查 223 帧。所检内部相交体积超过 10⁻⁷ mm³ 为 0，开口网格未定项为 0。相对不动件、指定轴孔或同带连接不在此口径，指尖座缝、邻指另列。抽查近邻最小 0.0775 mm，不能解释为整指制造余量。
2. [原壳与琴键](contact.csv)的非指腹触键 0/223。掌座和指尖座在 223/223 帧各有面积很大的微薄相交层。最大体积约 0.00082 与 0.02897 mm³。只在诊断中排除轴座 Y 坐标 −5.2、6.8、6.0 mm 各 ±0.001 mm 的带状区域，示范轨迹带外 0/223。全角按 1° 从 −60° 到 +90° 扫描，[指根](shell/mcp.csv)带外 15/151，[远端](shell/tip.csv)36/151。掌部是参考实心包络。独立安装 STEP 证据在 [A09](../index-a09/origin/independent/README.md)。
3. [座面试切](shell/shim11.py)仅用于判断。只扣除零位共有材料，旋转后两处仍有微量交叠。轴座假设多留 0.04 mm 后，示例残余降至阈值内，极限角仍有冲突。试切会去掉原模型材料，未写入装配和 Blender。
4. [邻指检查](shell/neighbours.py)读同源左手的五指网格。固定其余手指时，705 个终点触碰 55 个，距离不足 0.20 mm 的有 57 个。由伸直到目标的关节线性插值中，触碰升至 61 条，低于 0.20 mm 的有 63 条。先单独改变中指屈伸，再让食指走原路径。每 5° 搜索，最多实际让开 45°。[偶数组](shell/fixed_path0.csv)与[奇数组](shell/fixed_path1.csv)合计 32,913 个采样位置，所检最小距离 0.213 mm。距离值在 1 mm 截断。
5. 新增 [256 个 Sobol 留出点](shell/reserve_path0.csv)，种子 110118。静止中指在终点碰 21 个，途中碰 24 条。让位后 12,402 个采样位置最小 0.204 mm。食指先按最大关节步幅 2° 检查，接近或冲突的路线再按 0.5° 比较。仅查活动两指之间以及与另三指的外表面。未证明连续安全、掌部让位或多指协奏可用。[按键示例](shell/playing.csv)本身无需让位。

## 如何复算

在本目录运行 `python -B verify11.py` 即可核对公开数字和失败。脚本只用标准库。大文件和媒体留在本地，校验值见 [media.sha256](media.sha256)。完整重跑用本地 A11-review.zip 解压后的独立副本，保留 work 下各代相对位置。上游公开外形来自 [WUJI 2.3](https://github.com/wuji-technology/wuji-description/tree/21af8a041ede95e8e8c9993db85a2dd7c4646e72/hand2/hand2_3)。对照原模型前先核安装方向及网格单位。

1. 按 [A10 环境](../index-a10/LOOP.md)准备 Python 3.12、NumPy、SciPy、CadQuery、trimesh、python-fcl、manifold3d、MuJoCo、MinGW、Pillow、Blender 4.5。将 work/A10、work/A09、work/A08、work/A07/modules 及依赖加入 PYTHONPATH。主要脚本按 Windows 路径和字体测试。
2. 按 [支架](sensor/README.md)、[卷带](flex/README.md)、[控制](control/README.md)各自的子目录执行。把 control/poses.csv 和 gear.csv 同名复制到 visual，运行 `python flex/play11.py`。再运行 fit11.py、full11.py、contact11.py、load11.py。sweep11.py 分别传入 exact、grid0、grid1、grid2。
3. 运行 shell/face.py，shell/shim11.py 分别传 mcp 和 tip。运行 shell/neighbours.py 后分别以 `fixed 0 2`、`fixed 1 2`、`reserve` 为参数执行 shell/path11.py，再运行 shell/example.py。
4. 在本目录调用 `blender -b --factory-startup --python-exit-code 3 -P visual/draw11.py -- save plates`。另开进程分别改用 `-- movie inside` 与 `-- detail`。随后以同样后台选项运行 visual/neighbour11.py。用保存的 A11.blend 和 visual/check11.py 回读，再运行 visual/views11.py 及 `python visual/plates11.py gif`。
5. [Blender 回读](visual/readback.json)核对 11,852 项工位位移和 892 组蜗杆状态。1–1269 帧是 141 段工位动作，1270–1365 合壳退夹，1366–1588 是慢放的五连击。03 组可隐藏外壳，08–11 是端子、夹具和零位内部细节，不能同时当成活动件。动画卷带按控制轨迹更新外形。
