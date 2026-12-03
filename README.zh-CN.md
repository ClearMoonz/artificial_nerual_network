# 经典神经网络与数值优化实验室

[English](README.md) · **简体中文**

用 Python 和 Qt 制作的交互式实验。可以逐步观察反向传播如何更新权重、不同优化算法如何沿各自的路径迭代，以及基于能量的模型如何恢复带噪图案、搜索路线和采样状态。

![三种优化算法的对比演示](optimization_visualizer/results/comparison.gif)

## 实验模块

| 实验 | 可以观察什么 | 运行入口 |
| --- | --- | --- |
| [批量反向传播](batch_backpropagation/README.md) | 在 XOR 任务上训练三层前馈网络，比较单极性与双极性 sigmoid，查看误差曲线并导出实验数据。 | `python exercise45.py` |
| [优化算法可视化](optimization_visualizer/README.md) | 对比最速下降、牛顿法和 Fletcher–Reeves 共轭梯度，单步查看同步更新的二维等高线与三维轨迹。 | `python gradient_descent_visualizer/main.py` |
| [Hopfield 与玻尔兹曼机沙箱](hopfield_sandbox/README.md) | 用离散 Hopfield 网络恢复带噪图案，用连续 Hopfield–Tank 网络探索旅行商问题（TSP），并将三神经元玻尔兹曼机的采样结果与精确平衡分布对照。 | `python main.py` |

先按各实验 README 安装依赖，再进入相应目录执行入口命令。桌面界面使用中文。

## 实验结果

- **优化算法。** 对同一个二次目标函数，使用相同起点，梯度范数阈值设为 `1e-6`。最速下降、牛顿法和 Fletcher–Reeves 共轭梯度分别在 **19、1、2 步**达到停止条件。[结果记录](optimization_visualizer/results/教材验证/验证汇总.md)
- **旅行商问题。** 在仓库记录的 8 城市示例中，找到的最短合法路线与 Held–Karp 精确最优解等长。10 城市示例的最短合法路线比精确最优解长约 **42%**。[8 城市演示](hopfield_sandbox/results/tsp-eight-cities.png) · [实验设置与结果](hopfield_sandbox/README.md#默认验证结果)
- **玻尔兹曼机。** 对比全部 8 种状态的采样频率和精确热平衡概率。[热平衡演示](hopfield_sandbox/results/bm-thermal-equilibrium.png) · [结果数据](hopfield_sandbox/results/bm_verified_experiments.json)

## Windows 快速启动

在仓库根目录打开 PowerShell，执行以下命令启动 Hopfield 沙箱。

~~~powershell
cd hopfield_sandbox
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

最后一条命令加上 `--bm` 可直接打开玻尔兹曼机实验。安装后也可以双击 [启动 Hopfield 沙箱](hopfield_sandbox/启动Hopfield沙箱.cmd) 或 [启动三神经元玻尔兹曼机](hopfield_sandbox/启动三神经元BM.cmd)。

## 来源与许可

批量反向传播实验基于 [seanwu1105/neural-network-sandbox](https://github.com/seanwu1105/neural-network-sandbox) 扩展，保留原 [MIT 许可](batch_backpropagation/LICENSE) 和 [上游说明](batch_backpropagation/UPSTREAM_README.md)。教材和论文参考见各实验 README。
