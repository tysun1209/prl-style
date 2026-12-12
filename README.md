<div align="center">

<p><img src="assets/showcase/readme-hero.png" width="1440" alt="PRL Style — 科研绘图与中英文写作"></p>

<p><strong>从实验数据到论文插图，从中文初稿到英文定稿。</strong></p>

<p>把数据、模型说明或论文草稿交给 AI agent，生成科研图、可编辑示意图和中英文稿件。</p>

<p><code>Codex</code> · <code>Claude Code</code> · <code>OpenCode</code> · <code>DeepSeek Harness</code></p>

<p>
  <a href="#一句话安装"><strong>一句话安装</strong></a> &nbsp;·&nbsp;
  <a href="#效果预览">效果预览</a> &nbsp;·&nbsp;
  <a href="#怎么使用">使用示例</a> &nbsp;·&nbsp;
  <a href="https://github.com/tysun1209/prl-style/releases/latest">下载最新版</a>
</p>

</div>

| <img src="assets/showcase/readme-stat-figures.png" width="180" alt="36 类图型"> | <img src="assets/showcase/readme-stat-palettes.png" width="180" alt="555 组配色"> | <img src="assets/showcase/readme-stat-visual-papers.png" width="180" alt="291 篇图形参考"> | <img src="assets/showcase/readme-stat-writing-papers.png" width="180" alt="100 篇写作参考"> |
| :---: | :---: | :---: | :---: |
| 数据图、场图与多面板组合 | 按数据含义选色，附文献来源 | 1,022 幅图件的构图与用色观察 | 英文表达与中文写作规则 |

PRL Style 从 *Physical Review Letters* 论文中提炼数据绘图、配色和写作方法。示意图与流程图还参考了 *Nature Physics*、*Physical Review X*、ICML、NeurIPS 等期刊与会议的图件。[查看构图依据](references/diagram-evidence.md)

## 效果预览

### Fig. 1 · 科学示意图与算法架构图

| 物理示意图 · `$prl-schematics` | 算法架构图 · `$prl-flowcharts` |
| :---: | :---: |
| [<img src="assets/showcase/janus-wall.png" width="440" alt="近壁 Janus 粒子的速度方向与夹角">](assets/showcase/janus-wall.png) | [<img src="assets/showcase/actor-critic.png" width="440" alt="共享编码器分别连接 Actor 动作分支和 Critic 价值分支">](assets/showcase/actor-critic.png) |
| 表达物体、边界和运动方向 | 展示共享模块、信息流和并行分支 |

**物理场景与控制闭环 · `$prl-style`**

[![主动粒子从右侧出发，绕过两个障碍物抵达左侧目标。控制器接收观测和奖励，向环境输出动作。](assets/showcase/navigation-loop.png)](assets/showcase/navigation-loop.png)

蓝色虚线表示粒子的示意路径，蓝色实线表示控制动作。观测和奖励沿不同路径进入控制器。

> `$prl-style 根据 model.md 画主动粒子避障示意图，把观测、奖励和动作接到同一个场景。先给我看 PNG，确认后再做可编辑 PPT。`

上面三张是内置生图模型生成的概念图。[8 种构图方法](references/diagram-brief.md)涵盖粒子运动、实验装置、物理机制、顺序流程、条件分支、网络架构、反馈回路和物理场景与控制闭环。

<details>
<summary>查看从原生 PNG 到可编辑 PowerPoint 的完整示例</summary>

下方另一个避障示例展示如何把图中的文字、箭头和几何对象重建为可编辑元素，并对照渲染结果检查位置、连线和分辨率。

[原生 PNG](assets/examples/model-first-schematic/fig1-model.png) · [下载可编辑 PPTX](assets/examples/model-first-schematic/fig1.pptx) · [查看重建后的 PNG](assets/examples/model-first-schematic/fig1.preview.png) · [重建方法](references/schematic-image-pptx.md)

</details>

### 相同数据，使用前后

左右两组使用相同数据和基础提示词。按相同位置对照直方图、箱线图、热图、离散相图、曲线图和散点图，观察配色、图例、坐标轴与留白的变化。前四类使用合成数据，后两类使用 NOAA 和 Palmer Penguins 公开数据。

[![没用 skill 与用了 PRL Style 的六类图型对比](assets/showcase/skill-comparison.png)](assets/showcase/skill-comparison.png)

### 555 组 PRL 配色

每组色卡均附论文出处。绘图时按图型与数据含义自动选色，也可指定色卡编号。下面展示其中 9 组。

[![PRL 配色节选，编号 prl-025 至 prl-033](assets/showcase/palette-preview.png)](reports/prl-colors-2025-2026/palette-atlas.pdf)

[下载完整色卡 PDF](https://raw.githubusercontent.com/tysun1209/prl-style/main/reports/prl-colors-2025-2026/palette-atlas.pdf) · [按编号选色](references/prl-color-palettes.md) · [查看 291 篇论文的图件索引说明](references/visual-corpus.md)

[![配色应用于误差带、离散相图、连续场、正负场、填色等高线与参数扫描曲线](reports/prl-colors-2025-2026/usage-examples.png)](reports/prl-colors-2025-2026/usage-examples.png)

<details>
<summary>更多图型与绘图示例</summary>

| 误差带 | 流线场 | 粒子轨迹 |
| :---: | :---: | :---: |
| [<img src="assets/showcase/uncertainty-band.png" width="240" alt="误差带图示例">](assets/showcase/uncertainty-band.png) | [<img src="assets/showcase/streamlines.png" width="240" alt="流线场示例">](assets/showcase/streamlines.png) | [<img src="assets/showcase/trajectory.png" width="240" alt="粒子轨迹示例">](assets/showcase/trajectory.png) |

| 时空图 | 三维曲面 | 网络图 |
| :---: | :---: | :---: |
| [<img src="assets/showcase/space-time.png" width="240" alt="时空图示例">](assets/showcase/space-time.png) | [<img src="assets/showcase/surface-3d.png" width="240" alt="三维曲面示例">](assets/showcase/surface-3d.png) | [<img src="assets/showcase/network.png" width="240" alt="网络图示例">](assets/showcase/network.png) |

[查看全部 36 类图型与生成方法](references/figure-families.md)

</details>

## 安装与接入

### 一句话安装

把下面这句话发给能联网并执行本地命令的 agent。

```text
请从 https://github.com/tysun1209/prl-style/releases/latest 下载最新版 prl-style 发布包和 SHA256SUMS，核对校验值后按 README 安装或更新主技能和全部 9 个子技能到当前 agent 的用户级目录，检查安装结果并列出可用入口。
```

| Agent | 安装参数 `--agent` | 调用主入口 |
| --- | --- | --- |
| Codex | `codex` | `$prl-style` |
| Claude Code | `claude-code` | `/prl-style` |
| OpenCode | `opencode` | `@prl-style` |
| DeepSeek Harness | `deepseek-harness` | `/prl-style` |

子技能沿用相同前缀，例如 `$prl-flowcharts` 或 `/prl-writing-en`。使用完整名称 `prl-style`。若入口未显示，请重启 agent，确认技能安装在运行该 agent 的机器和用户目录中。

<details>
<summary>手动安装、更新与运行环境</summary>

解压[最新发布包](https://github.com/tysun1209/prl-style/releases/latest)后，在含 `install.py` 的目录运行以下命令。需要 Python 3.10 或更高版本。其他 agent 请替换 `codex` 参数。

```bash
python3 scripts/verify_package.py
python3 install.py --agent codex
python3 install.py --agent codex --check
```

- 安装器一次安装主入口和 9 个子技能。共享资源放在发布包根目录，请从根目录安装。更新时重复执行，新版会备份由安装器管理的旧版。
- 默认安装目录为 Codex `~/.agents/skills`、Claude Code `~/.claude/skills`、OpenCode `~/.config/opencode/skills`、DeepSeek Harness `~/.dsh/skills`。可用 `--destination PATH` 指定技能父目录。
- OpenCode 支持 `XDG_CONFIG_HOME`，DeepSeek Harness 支持 `DSH_HOME`。缺少技能发现功能的 agent 可直接读取包内 `SKILL.md`。

绘图和检查脚本需要以下 Python 环境。让 agent 使用这个环境运行脚本。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows 可把 `python3` 换成 `python -X utf8`，虚拟环境中的解释器为 `.venv\Scripts\python.exe`。纯文字任务无需绘图库。示意图和流程图使用宿主内置生图工具，可编辑重建需要 `python-pptx`，渲染需 PowerPoint 或 LibreOffice。编译论文 PDF 需要 LaTeX。

</details>

完整流程主要在 Codex 中验证。其他 agent 已验证安装目录，模型调用效果取决于宿主能力。[版本](VERSION) · [分发说明](NOTICE.md)

## 怎么使用

直接用 `$prl-style` 描述任务，或按下表指定子技能。示例使用 Codex 的调用方式。

| 任务 | 可复制的提示词 |
| --- | --- |
| 数据图 | `$prl-figures 读取 results.csv 和 data-notes.md，画单栏误差带图，自动选色并保留代码。` |
| 物理示意图 | `$prl-schematics 根据 model.md 画近壁 Janus 粒子，标出速度方向和它与壁面的夹角。` |
| 流程与架构 | `$prl-flowcharts 根据 method.md 画 Actor–Critic 架构，突出共享编码器和两条输出分支。` |
| 英文写作 | `$prl-writing-en 压缩 draft.tex 的摘要，保留关键数值、引用和适用条件。` |
| 中文写作 | `$prl-writing-zh 结合 results.md 和 figures/ 撰写中文结果部分，围绕物理发现组织段落。` |
| 中英核对 | `$prl-bilingual 核对两版稿件中的术语、数值和结论，润色英文。` |
| 图注 | `$prl-captions 根据 figure1.pdf 和 methods.md 写中英文图注，列出缺失的信息。` |
| 审校 | `$prl-review 检查论文中各图的符号、单位和结论是否与正文一致。` |
| 文献依据 | `$prl-evidence 查找光学反馈图的参考构图，列出论文出处和图号。` |

## 默认设置

- **输出**　数据图默认只导出 600 dpi PNG，可指定 PDF、SVG 或 EPS。示意图与流程图先生成原生 PNG，再重建可编辑 PPTX。模型原图按实际像素检查，重建图可单独渲染为 600 dpi PNG。
- **排版**　英文和数字优先用 Times New Roman，中文用宋体。模型生成的字形需复核，原生文本字体取决于本机环境。
- **布局**　图例优先放在图内空白处，刻度朝内，上轴和右轴按需显示刻度。多面板对齐，解释文字放进图注。
- **写作**　基于 100 篇 PRL 论文提炼表达方法，保留实验条件、证据强度和结论边界。中文指南为科研写作适配。

[绘图与配色](references/automatic-palette-selection.md) · [英文写作](references/writing-en.md) · [中文写作](references/writing-zh.md) · [图注](references/caption-writing.md) · [完整技能说明](SKILL.md)

本项目为独立工具，投稿要求以 PRL 官方指南为准。
