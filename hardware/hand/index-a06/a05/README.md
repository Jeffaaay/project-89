# A05 · 左食指的机械与载荷基线

**一根四轴数字食指，优先验证轻按。** 8 Hz、3 N 重复按键超出模型预算。整手、成品外壳、完整 PCB、实物装配与通电均未验证。此处保留 A05 内卷带，后续外走线方案需单独评估。

[WUJI Hand 2.3 公开模型](https://github.com/wuji-technology/wuji-description/tree/21af8a041ede95e8e8c9993db85a2dd7c4646e72/hand2/hand2_3/body) 提供外形、关节轴位、质量与惯量代理，见 [MIT 许可](force/LICENSE-WUJI)。内部传动是 P89 对[公开专利图 4](https://patentimages.storage.googleapis.com/75/32/dd/7343200a99fef1/WO2026162064A1.pdf#page=21) 的推演，未确认量产结构。掌内 Ø14 电机经 104 倍减速、四杆驱动指根屈伸。近节两台 Ø12 相背，带侧摆及中间关节。中节一台 Ø12 带末节。指内均用 12/48 直齿和双头蜗杆、26 齿蜗轮，合计 52 倍。

## 设计判断

| 项目 | 归档结果及边界 |
|---|---|
| [静力](force/force.csv) | 6 姿态 × 3 重力 × 10 工况。重力助压、平伸向下，效率 0.628 / 0.809 时，额定扭矩对应 1.17–1.45 N，瞬时 3.63–4.62 N。中间关节 PIP 先受限。 |
| [按键](force/key.csv) | 2 频率 × 3 重力 × 2 效率 × 2 名义键力。重力助压 0.6 N 的 4 组过扭矩线。8 Hz 重复边界约 1.205–1.631 N，3 N 时 PIP 电机均方根扭矩 2.108–2.715 mN·m，超 1.2。规定轨迹逆动力学未计传动自转惯量、回差、温升与闭环跟踪。 |
| [装配](paths.csv) | [123 对指定界面](contact.csv) 几何相接。19 条局部装入路径 1,232 个位移采样未见非配合阻挡。等径面按滑配处理，工具可达性、胶强度与完整装配顺序未证实。 |
| [摆动](swing.csv) | 16 极限组合 + 512 Sobol + 49 动画姿态，跨运动组候选 215,353 对未检出额外穿入。排除同组、部分同轴配合及变形卷带，不能据此判断排线防夹。 |
| [换向空程](lash.csv) | 简化齿面含止推游隙约 2.53°–2.85°。[175 组扫参](loop.csv) 中 41 组单工况通过，含 18 组零游隙。正游隙方案均未覆盖全部五档轴距偏差。 |
| [电机读头](mag/screen2k.csv) | 假设屏蔽层有效相对磁导率 2000、非磁轴，192 组串扰与偏心角上界最差约 0.734°。[关节磁环](mag/ringcal.csv) 1,152 组沿用标称校准，最差偏差 3.16°。装后需校准。 |

## 复算

在本目录的副本运行。仿真脚本会更新同名 CSV。仅查归档数字用 Python 3 标准库运行 `python verify_results.py`。无须外部模型即可在 `force/` 内执行 `octave-cli --quiet --eval "p89force"` 重算静力、按键、截面和连接承载。已用 GNU Octave 11.3 复算。

独立力学校核需 Python 3.12、NumPy、SciPy、trimesh 和 MuJoCo 4.1。环境变量 `WUJI_BODY` 设为上方固定提交的 `hand2/hand2_3/body` 绝对路径。在 `force/` 执行 `python verify.py`。复核 180 行静力与 38,400 个动态采样，静力最大差 1.93 × 10⁻⁹ N 以内，按键门槛差 1.85 × 10⁻⁸ N 以内。这只说明相同假设下的计算吻合。

完整几何另需 CadQuery 2.8、manifold3d、python-fcl、networkx 和 shapely。将 `LIN_STEP` 设为存放原厂 [Ø12](https://www.linengineering.com/frameless-torque-motors/xtremecore-ultra-compact/XC-T012CN003-06A) 与 [Ø14](https://www.linengineering.com/frameless-torque-motors/xtremecore-ultra-compact/XCP-T014CN003-12A) STEP 的绝对目录，文件分别命名为 `lin12.stp` 和 `lin14.stp`。原厂模型未随仓库分发。先按 [外形清单](base/inputs.sha256) 和 [电机清单](base/motors.sha256) 校验版本。文件或实体顺序变化会影响结果。

```sh
python verify_results.py --inputs
python base/build.py step
python hardware.py
python flex/driver.py
python check.py
python assembly.py export
python mount.py
python paths.py
python swing.py
python lash.py
python loop.py
python mag/detail.py ringcal qualify
python verify_results.py
```
