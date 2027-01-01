# 单指 A09 · 装配、全程限制与虚拟按键

- 交付一个可重复检查的左食指数字装配。保持 A08 原始 WUJI 外形、四轴位姿、全部行程、板端和腕口映射。先确认外部参考，保留 A08 原始数据。不可用换轮廓或限角掩盖干涉。
- 以主线 56a45fd 的 A08 为基准。最重要的三件事为外壳在全范围的可行性、指腹到掌部的传力、端接能否在公差下装入。只采用对照与实算有证据的局部改动。每轴仍按 0.25 A，琴键仍按 9.70–10.50 mm、底部至少 5 ms、末段回到 0.5 mm 内。需记录腕部布置与预置动作，不能混算换条件的结果。
- 复核供应模型交叠与一体摇臂的力传递。保留改变精度、装入次序和按键载荷后的反例，使用实算轨迹和几何生成图片。动力学、静态、装入与环境各自列分母。
- 边界为数字实验。无自动扩展费用和预算，不联系、不采购、不通电。仅按已授权项目规则提交本轮自产技术结果，保留所有历史和用户文件。实际接头强度、磁场与温升无实测不能写作通过。

## 结果与当前建议

研究基线 56a45fd8b45d1e8ccb77dd3619ad4486c7df7440。本轮只增加 hardware/hand/index-a09，集成另更新根目录与手部两个导航。A08 及更早研究保持原样。没有设置时限或定时任务。单指目标的数字证据已整理，整体验收仍有失败，未进入实物或五指制作。

| 顺序 | 实验与结论 | 如何处理 |
|---|---|---|
| 1 | 原参考网格和独立安装 STEP 在极限角都出现冲突。整件求交在 +90° 给零，射线与分层截面积分均找到重叠 | 保留轴线、轮廓及全范围。零位薄层和极限撞壳分别披露 |
| 2 | 末端线尾离面量、肩面与一体轴件在整根食指复查。托面受偏载，筒面贴合减小，轴套胶接未实测 | 采用局部退槽、双肩、新掌座顺序。保留 120 项预组假设和负例 |
| 3 | 等传动比几何扫姿态通过不能证明带回差受载时啮合。初版轨迹把整段空程给蜗轮。复核同时纠正侧摆转子母架，重算后主要冲突仍在另外三轴 | 直齿和蜗杆分别计算。原控制先在分轴模型重试，再配对冻结第 7 号回程参数 |
| 4 | 逐齿距扫 96 个位置，相位插值驱动等效间隙。测时序、键高和 2.5 µs 步长，固定两档模型的轻键出现末窗提前接触 | 6 ms 原始设置保留作动画；单独把命令提前量减到 4 ms，见 lategrid.csv 和 key/late.csv。控制参数还没有部署 |
| 5 | 对同一动画的直齿和蜗杆做逐帧求解。直齿按瞬时接触从游隙中心逼近齿侧；蜗杆轴向位置在两止推面之间，保留超出部分 | 41 帧仍有实体正交叠。不能在渲染时隐藏或裁剪冲突角，也不能凭体积小推断真机过关 |

计算过程中旧版模块导入覆盖工作目录导致首次整体验证找不到 arm9.npz。已复位路径，重新跑合壳与扫姿态。侧摆齿轮固定在父节，首次独立相位测试用反方向，以零偏差仍相撞的断言识别并纠正。电阻表无 30/55 ℃ 实测点，未做外插，改按表内 20/60 ℃。试算失败和软件错误分开，未记入有效分母。

## 怎么复查

- 仅核已保存的成功及失败记录，在本目录运行 `python -B verify9.py`，只依赖标准库。完整数据和装配图在本地复核包内。公开仓库不放模型二进制、供应资料、超大明细或运行环境。media.sha256 记录 Blender、GIF 和三图哈希。
- 完整重建在新副本中进行。沿用 A08、A07 环境，含 Python 3.12、NumPy、SciPy、CadQuery/OCP、Shapely、trimesh、python-fcl、manifold3d、MuJoCo、MinGW、Pillow 和 Blender 4.5。各代目录并列为 work/A04 至 work/A09，准备 A08 之前的数据见 [A08](../index-a08/README.md)。将 work/A08、work/A07/modules 及本机依赖目录加入 PYTHONPATH，运行后续命令时不要切到原始项目。
- [独立安装模型](origin/source.py) 用 README 中的左手 STEP 文件，SHA-256 为 2e7221e3eb4e5f844bdc17d6fe946afeba75fc458881c5b239b8a4352fb715f7，放在 origin/left.step 或通过 WUJI_STEP 指定。运行 source.py、alignment.py、checkstep.py 0 full 至 checkstep.py 3 full，再按 [独立截面](origin/independent/README.md) 重算。现有 CSV 可离线核数，原厂 STEP 不随本轮新增文件分发。
- 先按 [末端](end/README.md)、[掌座](palm/README.md)、[指尖](anchor/README.md) 准备替换体。运行 hub9.py、install9.py、full9.py、mass9.py。内件顺序为 stages.json 追加 palm/steps.json，外壳单独编号 s255 至 s258。运行 `python sweep9.py grid0` 至 grid2，可并行。
- [控制初筛](key/README.md)、[分轴试验](key/gear.md)和[单因素](key/lead.md)在 key 目录执行。最小重建流程先运行 `python key/key9.py build`，生成本机 DLL，禁止直接使用陌生二进制。运行 `python key/late9.py` 复核 4 ms 固定档。用 alt.csv 的参数与 key/gearverify.py 的 best 交叉核对。
- 在 A09 运行 limits9.py。分别运行 envelope9.py 0 至 3，再运行 `python phase9.py build sample grid`、`python phase9.py alt sample grid`、stress9.py、refine9.py 和 lategrid9.py。相位表的加载使用真实角用于仿真环境，反馈控制只读两个编码器，不读外载或实际相位。初筛轨迹用 `python sweep9.py play`。动画用 `python replay9.py phasealt`、`python sweep9.py real phasealt`、mesh9.py 0 至 3、`python mesh9.py join`、`python sweep9.py exact phasealt`、contact9.py、anchor/press9.py。真实模拟步长 100 µs，动画取 240 Hz，以每秒 24 帧播放。用 2.5 µs 复核的另一组表不作为动画输入。
- Blender 分三次后台执行 `blender -b --factory-startup --python-exit-code 3 -P visual/draw9.py -- save plates`，后两次把 `save plates` 分别替换为 `movie` 和 `inside`。再打开 outputs/P89-A09/A09.blend 执行 visual/check9.py，最后 `python visual/plates9.py plates gif`。1–1269 分工位看 141 段装入动作，1270–1365 看合壳和退夹，1366–1588 看预置与五次按键。第 03 组切换壳体，第 01、02、04 组分别切换原始外形、掌部、桌面板。独立工位间用切换表示，夹具上料、成形过程及胶接固化不作物理动画。
- 停在数字研究。影响判断的下一项证据是双向止推、负载啮合、软键回弹与微装公差实测。没有实测时保留未决项，不放宽几何判据、不把未知写成量产通过。
