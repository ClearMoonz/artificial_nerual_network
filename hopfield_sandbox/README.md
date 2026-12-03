# Hopfield / TSP / 三神经元BM 沙箱

同一沙箱包含三个实验页面：

| 页面 | 模型 | 展示内容 |
|---|---|---|
| ① 离散网络·吸引子 | 离散Hopfield | 异步更新、能量、吸引子、吸引域与图案恢复 |
| ② 连续网络·TSP | Hopfield–Tank | 路线演化、状态热力图、能量与最优解对照 |
| ③ 三神经元BM·热平衡 | 二值玻尔兹曼机 | 随机异步更新、温度、8状态热平衡及采样统计 |

沿用课程 neural-network-sandbox 的 Python数值后端／Qt桥接／QML界面分层方式，算法和界面在本子项目实现。

文档入口：[完整演示指南](演示操作指南.md) · [BM技术说明](BM运行与热平衡说明.md) · [BM简短演示稿](BM演示说明.md) · [HTML说明页](BM运行说明.html)。

## 启动

首次运行时，在 `hopfield_sandbox` 目录打开 PowerShell，创建独立环境并安装依赖。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

安装后双击 **[启动Hopfield沙箱.cmd](启动Hopfield沙箱.cmd)** 打开第一页，或双击 **[启动三神经元BM.cmd](启动三神经元BM.cmd)** 直接打开第三页。启动脚本会优先使用项目内的 `.venv`。

也可以在 PowerShell 中运行对应命令。

```powershell
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe main.py --bm
```

在 PyCharm 中，选择 `.venv/Scripts/python.exe` 作为解释器并运行 `main.py`。如果要直接打开 BM 页面，在运行参数中填写 `--bm`。

程序将启动日志写入 `results/startup.log`，将可捕获的底层故障写入 `results/native_fault.log`。每次启动都会覆盖这两个文件。

## 实验截图

- [离散 Hopfield 恢复带噪图案](results/pattern-restoration.png)
- [Hopfield–Tank 求解八城市 TSP](results/tsp-eight-cities.png)
- [三神经元 BM 的采样分布与理论热平衡对照](results/bm-thermal-equilibrium.png)

## 页面一：离散 Hopfield

- 状态 s_i∈{-1,+1}，对称权值 W，w_ii=0。
- 净输入 h_i=Σ_j w_ij s_j−θ_i。
- 每次只更新一个节点，下一节点使用更新后的最新状态；h_i>0设为+1，h_i<0设为−1，h_i=0保持不变。
- E(s)=−1/2·sᵀWs+θᵀs。一次节点更新满足 ΔE=−(s_i新−s_i旧)h_i≤0，允许平台。
- 完整一轮没有任何节点变化，才确认稳定。界面显示实际更新次数、完整扫描次数和刚更新节点。
- 固定顺序为1→N；随机模式是每轮随机排列，确保每个节点在该轮被更新一次。
- 修改权值、阈值、状态、顺序和种子后点击“应用设置 / 重置轨迹”。点击右侧状态格可手动翻转，翻转后建立新的初态与轨迹。噪声是对当前状态叠加翻转；独立比较请先重新载入示例。

**吸引域枚举**：N≤12时遍历全部2^N个初态，独立按固定顺序1→N、从节点1开始运行。表中包含吸引子、能量和吸引域大小，点击行可看初态列表（界面最多列出64个，导出JSON保留全部）。随机更新下同一初态可能进入不同固定点，本程序不将其统计为确定性吸引域。

**4节点示例**：两组彼此独立的正耦合节点。共16个初态，得到4个固定点：[-1,-1,-1,-1]、[-1,-1,+1,+1]、[+1,+1,-1,-1]、[+1,+1,+1,+1]。能量均为−2，每个固定顺序吸引域大小为4。

**图案示例**：25节点存储A和X，用Hebb权值 W=(1/N)Σ_μ ξ^μ(ξ^μ)ᵀ，再清零对角线。蓝格代表+1、白格代表−1；固定种子42翻转5/25个节点，两种图案均能恢复。图案模式展示单次恢复，小网络模式展示完整吸引域。

## 页面二：Hopfield–Tank TSP

采用**带二值化惩罚的有限增益连续 Hopfield–Tank 变体**。N个城市对应N×N个神经元，v_xi表示城市x位于访问位置i的连续状态。能量定义为：

E₀(V)=A/2·Σ_x(Σ_i v_xi−1)² + A/2·Σ_i(Σ_x v_xi−1)²

　　+ A·Σ_xi v_xi(1−v_xi)

　　+ D·Σ_i Σ_xy d̄_xy v_xi v_y,i+1

E(V)=E₀(V)+T·Σ_xi[v_xi ln(v_xi)+(1−v_xi)ln(1−v_xi)]。

i+1循环回到首位置，距离按最大城市间距离归一化；显示的路线长度使用原始坐标单位，并包含返回起点的边。二值化项帮助摆脱模糊分数状态，所有项都在界面分开显示。

连续动力学：v=sigmoid(u/T)，du/dt=−u−∂E₀/∂v。

有限增益神经元的熵积分包含在总能量中。连续动力学满足 dE/dt=−Σ{v(1−v)/T}·(u+∂E₀/∂v)²≤0。数值积分采用Euler步加回溯，步长经过回溯后确保总能量不增加。

### 显示和判定

- 城市坐标支持3～20个互不重复的二维点；内置4、8、10城市。
- 橙色虚线表示每列最大值的当前候选，可能重复或遗漏城市，不自动视为合法解。
- 对状态矩阵使用 v>0.5 阈值，**每行和每列恰好一个1**时才记录合法路线；蓝色实线显示所有初始化过程中迄今最佳合法路线。
- 地图保持x/y单位比例，状态热力图深色接近1。鼠标悬停可查看城市、位置和值。
- 每次随机初始化单独记录总能量曲线，重启后重新绘制；最佳合法路线跨重启保留。完成设定迭代数后显示“实验结束”。
- 不做路径修复、匈牙利解码或2-opt后处理。无合法路线时明确显示“尚未找到”。
- “计算精确最优解作对照”只支持3～10城市，使用Held–Karp动态规划，不参与网络更新或初态生成。界面给出最佳合法路线与精确最优长度的百分比差距。
- 神经网络能量（含罚项/归一化距离/熵）不是原坐标路线长度；能量低也不自动证明路线合法或最优。

## 默认验证结果

参数：A=2，D=1，T=0.02，最大积分步长0.1，每次800次积分，8次随机初始化，种子42。

| 城市示例 | 最佳合法长度 | 精确最优长度 | 备注 |
|---|---:|---:|---|
| 单位正方形4城市 | 4.0000 | 4.0000 | 达到最优 |
| 固定8城市 | 338.5338 | 338.5338 | 达到最优 |
| 固定10城市 | 370.1756 | 260.8915 | 合法路线，与最优长度仍有差距 |

弱约束对照：8城市，A=0.1、D=5、T=0.02、步长0.1、400次积分×2次初始化、种子42，没有得到合法路线。

动画默认每帧10次积分，40毫秒更新一次；800×8次约需25秒，适合录屏。速度滑块只改变每帧执行的积分次数，不改变数学模型。

## 页面三：三神经元BM

三个神经元取0/1状态，固定权值和偏置，每次等概率选中一个节点并按条件概率更新：

E(s)=−½sᵀWs−bᵀs。

P(s_i=1 | s_其他)=sigmoid((Σ_j w_ij s_j+b_i)/T)。

页面提供三节点连接图、更新概率和随机数、8状态概率表、解析/采样柱状图、运行能量、理论分布距离及最近12次更新记录。

固定温度下，热平衡为 π(s)=exp(−E(s)/T)/Z。程序枚举全部8种状态求出π，再用8×8转移矩阵跟踪理论分布q_k；以TV(q_k,π)≤0.001标出接近平衡的步数。

默认参数为T=1、初态000、种子42、总更新12000次、预热2000次。结果为：

| 指标 | 结果 |
|---|---|
| 热平衡最高概率状态 | 111，概率32.7198% |
| 理论分布首次达到TV阈值 | 第23步 |
| 预热后样本数 | 10000 |
| 采样频率与热平衡的TV距离 | 约0.016413 |
| 该次运行的末次状态 | 010 |

热平衡结论是8状态概率分布；末次状态是其中一次随机取样。低温T=0.3时，111的概率为77.8878%；高温T=3时为18.0843%。独立等概率示例的8种状态各占12.5%。

默认动画每帧50次更新、间隔40毫秒，12000次更新约10秒。完整输入、概率表和配音见[BM技术说明](BM运行与热平衡说明.md)与[BM演示稿](BM演示说明.md)。

## 文件与验证

| 文件 | 内容 |
|---|---|
| backend/discrete.py | 离散异步更新、Hebb存储、固定顺序吸引域枚举 |
| backend/tsp.py | 连续网络、能量与梯度、合法性检查、精确解对照 |
| backend/boltzmann.py | 三神经元BM、随机更新、精确热平衡与采样统计 |
| bridge.py | 参数验证、动画计时、后台枚举、结果导出 |
| bm_bridge.py | BM参数、动画、暂停及结果导出 |
| frontend/Main.qml | 三页导航及Hopfield、TSP界面 |
| frontend/BMPage.qml | BM参数、状态、概率表及运行记录 |
| frontend/BMNetwork.qml | 三节点连接与更新高亮 |
| frontend/BMProbabilities.qml | 解析概率与采样频率柱状图 |
| frontend/EnergyPlot.qml | 能量曲线 |
| frontend/TourMap.qml | 保持坐标比例的城市与路线绘制 |
| test_models.py | 12项数值测试 |
| test_boltzmann.py | 8项BM数值测试 |
| check_gui.py | 按钮、线程、动画、输入验证和窗口缩放集成检查 |
| run_experiments.py | 固定数据实验及JSON证据 |
| run_bm_experiments.py | BM默认、等概率、低温和高温实验 |

```powershell
.\.venv\Scripts\python.exe -m unittest test_models test_boltzmann -v
.\.venv\Scripts\python.exe run_experiments.py
.\.venv\Scripts\python.exe run_bm_experiments.py
.\.venv\Scripts\python.exe check_gui.py
```

20项数值测试和三个页面的操作、缩放检查已通过。检查覆盖单步、吸引域枚举、图案恢复、TSP、BM采样及结果导出。

| 结果文件 | 来源与内容 |
|---|---|
| results/verified_experiments.json | Hopfield与TSP固定实验 |
| results/bm_verified_experiments.json | BM四组固定实验 |
| results/last_session.json | 在Hopfield或TSP页点击“导出实验结果” |
| results/bm_session.json | 在BM页点击“导出实验结果” |

再次导出会覆盖对应文件。BM导出包含权值、偏置、温度、初态、末次状态、8状态概率、采样计数、转移矩阵和能量记录。

## 理论参考与框架来源

- Hopfield (1982), *Neural networks and physical systems with emergent collective computational abilities*. https://doi.org/10.1073/pnas.79.8.2554
- Hopfield & Tank (1985), *“Neural” computation of decisions in optimization problems*. https://doi.org/10.1007/BF00339943
- Hinton, *Boltzmann Machines*. https://www.cs.toronto.edu/~hinton/csc321/readings/boltz321.pdf
- 课程沙箱架构参考：https://github.com/seanwu1105/neural-network-sandbox 。本仓库原BP扩展目录保留该框架的MIT许可和上游说明。
