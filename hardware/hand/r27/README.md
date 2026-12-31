# R27 · 左食指四轴研究快照

**可询价 0/30，实测 0。** 保留结构较简单的 P01 和侧梁对照 P11。单轴打键可达到目标，原中节厚度、弯指干涉、柔带、止转与装配仍限制整指。

[接手从这里开始](HANDOFF.md) · [十案对照](MORNING.md) · [全部路线](ROUTES.md) · [门槛](FREEZE.md) · [记录与来源](LOG.md)

![P01 的中立位、弯指碰撞和指尖接触试改](R27.png)

## 下载与复核

|文件|内容|SHA-256|
|---|---|---|
|[Claude-R27.zip](https://github.com/Jeffaaay/project-89/releases/download/r27-index-hold-20261231/Claude-R27.zip)|脚本、复算输入、几何缓存、3 版扫描、主要仿真结果和清单| `0c081bfa6eb72e8a8622cb03dc6b4c7fa44b18ccf0a7115ae5c8eb63e578bb0e` |
|[R27-assemblies.zip](https://github.com/Jeffaaay/project-89/releases/download/r27-index-hold-20261231/R27-assemblies.zip)|10 套诊断 STEP、BOM、Blender 图、装入步骤和未发询价草稿| `c5a9ed1d6500ca93214d6ed73a1785192deab91392ad8ccf4708caaf3ba39dec` |

先解压复算包。需要工程文件时再解压工件包至同一位置。进入 work/r27 读 REPLAY.md。首次复核只需 Python 标准库。

```sh
python -B fastcheck.py
```

已在解压副本核查 2063 个证据文件，复跑 R26 F++L 得 8.545840025 / 9.587464809 Hz。重跑 fit27/g4.py、fit27/seat.py 和 rank27.py，联合公差计数及 30 案排序的 CSV 与快照逐字节一致。完整的几何、闭环与渲染结果来自原运行，未在第二环境全量重跑。

## 先看这些数据

- [30 案排序](rank.csv)记录关卡和未放行原因。[柔带](cable.csv)给出端点距离下界。[装配主序](gate.csv)汇总 4019 个运动段。替代顺序和局部改件没有计入主表。
- [闭环载荷](onsetbest_gaps.csv)按回差分组。去掉 F++L 对照，30 案每档共 9720 组。3 N、8 Hz、0.30° 时均完成动作且未超已知载荷上界，0.50° 时只剩 7560 组。仅指根屈伸闭环，其余持位。
- [公差情景](cutoff_joint.csv)中 plus_cut 为加入端面后的联合数量。每组 2000 次，门槛 1900。真实齿厚带和误差分布未知。[STEP 回读](verify.csv)仅检查数模交换。

运动学引用 [WUJI 描述库](https://github.com/wuji-technology/wuji-description/tree/21af8a041ede95e8e8c9993db85a2dd7c4646e72) 的左手模型。所用文件的 MIT 许可及逐项散列随复算包保存。内部传动仅为 Project 89 的研究设计。
