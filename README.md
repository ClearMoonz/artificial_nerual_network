# Classical Neural Networks Lab

**English** · [简体中文](README.zh-CN.md)

Interactive Python and Qt experiments for exploring classical neural networks and numerical optimization. Step through weight updates, compare optimization paths, and see how energy-based models recover noisy patterns, find routes, and sample states.

![Side-by-side comparison of three optimization algorithms](optimization_visualizer/results/comparison.gif)

## Experiments

| Experiment | What you can explore | Entry point |
| --- | --- | --- |
| [Batch backpropagation](batch_backpropagation/README.md) | Train a three-layer network on XOR with unipolar or bipolar sigmoid activations. Inspect the loss curves and export experiment data. | `python exercise45.py` |
| [Optimization visualizer](optimization_visualizer/README.md) | Compare steepest descent, Newton's method, and Fletcher–Reeves conjugate gradient. Step through synchronized 2D contours and 3D trajectories. | `python gradient_descent_visualizer/main.py` |
| [Hopfield and Boltzmann sandbox](hopfield_sandbox/README.md) | Restore noisy patterns with a discrete Hopfield network, explore the traveling salesman problem (TSP) with a continuous Hopfield–Tank network, and compare samples from a three-neuron Boltzmann machine with its exact equilibrium distribution. | `python main.py` |

Run each entry point from its experiment directory after installing the dependencies listed in that experiment's README. The desktop interfaces use Chinese labels.

## Experiment results

- **Optimization.** On the same quadratic objective, from the same starting point and with a gradient-norm threshold of `1e-6`, steepest descent, Newton's method, and Fletcher–Reeves conjugate gradient reached the stopping criterion in **19, 1, and 2 iterations**, respectively. [Recorded results](optimization_visualizer/results/教材验证/验证汇总.md)
- **Traveling salesman problem.** In the recorded 8-city example, the best valid route matched the exact Held–Karp optimum. In the 10-city example, the best valid route was about **42% longer** than the optimum. [8-city preview](hopfield_sandbox/results/tsp-eight-cities.png) · [Experiment settings and results](hopfield_sandbox/README.md#默认验证结果)
- **Boltzmann machine.** Compare the sampled frequencies of all eight states with the exact thermal equilibrium probabilities. [Equilibrium preview](hopfield_sandbox/results/bm-thermal-equilibrium.png) · [Recorded data](hopfield_sandbox/results/bm_verified_experiments.json)

## Quick start on Windows

From the repository root, open PowerShell and launch the Hopfield sandbox.

~~~powershell
cd hopfield_sandbox
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

Add `--bm` to the last command to open the Boltzmann machine directly. After setup, you can also double-click [Launch Hopfield Sandbox](hopfield_sandbox/启动Hopfield沙箱.cmd) or [Launch Three-Neuron Boltzmann Machine](hopfield_sandbox/启动三神经元BM.cmd).

## Credits and license

The batch backpropagation experiment extends [seanwu1105/neural-network-sandbox](https://github.com/seanwu1105/neural-network-sandbox). Its original [MIT license](batch_backpropagation/LICENSE) and [upstream README](batch_backpropagation/UPSTREAM_README.md) are included. The experiment READMEs list their textbook and paper references.
