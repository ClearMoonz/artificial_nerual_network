# artificial_nerual_network

人工神经网络课程实验：批量反向传播、优化算法可视化，以及Hopfield、TSP和三神经元BM。

| 子项目 | 内容 | 运行入口 |
| --- | --- | --- |
| [batch_backpropagation](batch_backpropagation/) | 三层前馈网络、批量 BP、单极性/双极性 sigmoid、XOR 验证 | `python exercise45.py` |
| [optimization_visualizer](optimization_visualizer/) | 最速下降、牛顿法、Fletcher–Reeves 共轭梯度，二维/三维轨迹 | `python gradient_descent_visualizer/main.py` |
| [hopfield_sandbox](hopfield_sandbox/) | 离散Hopfield、连续Hopfield–Tank的TSP，以及三神经元BM热平衡可视化 | `python main.py`；BM直接入口 `python main.py --bm` |

## 安装与运行

在仓库根目录进入要运行的子项目，按对应 README 安装依赖。建议为每个子项目创建独立的 Python 虚拟环境。

在 Windows 上首次运行 Hopfield 沙箱时，在仓库根目录打开 PowerShell，执行以下命令。

```powershell
cd hopfield_sandbox
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

安装后也可以双击 [启动 Hopfield 沙箱](hopfield_sandbox/启动Hopfield沙箱.cmd)，或用 [启动三神经元 BM](hopfield_sandbox/启动三神经元BM.cmd) 直接打开热平衡实验。

## 实验文档

| 文档 | 内容 |
| --- | --- |
| [沙箱总说明](hopfield_sandbox/README.md) | 三个实验页面、启动方式、代码与结果文件 |
| [完整演示操作指南](hopfield_sandbox/演示操作指南.md) | Hopfield、TSP和BM的连续演示顺序 |
| [BM运行与热平衡说明](hopfield_sandbox/BM运行与热平衡说明.md) | 默认网络、更新公式、8状态热平衡与结果 |
| [BM简短演示稿](hopfield_sandbox/BM演示说明.md) | 约2分钟的操作与配音 |
| [BM可视化说明页](hopfield_sandbox/BM运行说明.html) | 启动、运行流程和热平衡结果 |

## 来源与许可

`batch_backpropagation` 基于 [seanwu1105/neural-network-sandbox](https://github.com/seanwu1105/neural-network-sandbox) 扩展，保留原 MIT [LICENSE](batch_backpropagation/LICENSE) 和 [上游说明](batch_backpropagation/UPSTREAM_README.md)。
仓库中其他自编内容暂未单独指定开源许可证。
