# 从图意选择构图

先按问题选一种主构图。脚本将图意、连线、配色和构图整理为内置绘图模型的提示词。读一遍最终提示词，按用户输入修订，再实际调用生图工具。核验样图只需输出原生 PNG。成稿继续[可编辑重建](schematic-image-pptx.md)。

| 主问题 | pattern | 阅读路径 |
|---|---|---|
| 在什么边界内怎样移动 | particle | 主体、方向、几何约束 |
| 装置怎样耦合 | apparatus | 依次穿过实际器件 |
| 哪部分发生变化 | mechanism | 同视角的状态或局部细节 |
| 先做什么再做什么 | pipeline | 一条主线 |
| 条件导致何种结果 | branch | 公共起点、分支与出口 |
| 哪些模块共享表示 | architecture | 输入、共享层、并行输出 |
| 谁接收反馈 | loop | 主干、端口、返回通道 |
| 控制器怎样改变真实系统 | hybrid | 画一次物理场景，控制线直接回接 |

`python scripts/diagram_brief.py figure.json` 返回 `prompt`、`palette`、`review`、`precedents` 和目标像素。按物理实体或信息角色匹配 [55 项参考图](diagram-evidence.md)，不要复制论文原画。输入例子如下。

```json
{
  "pattern": "hybrid",
  "scene": "A single bead above a position controller on white. Sense on the right, return on the left.",
  "nodes": {"system":"one bead and a guide rail", "control":"one position controller"},
  "edges": [["system","control","position measurement, charcoal, right lane"],["control","system","command, blue, left lane"]],
  "accents": ["command"],
  "colors": ["#194CB6"],
  "labels": ["Position","Command","Controller"],
  "width_mm": 85,
  "aspect": [2,1]
}
```

节点 ID 仅用于核对连接，画面只写 `labels`。每条线依次写起点、终点及含义和画法。自环只适用于真实自反馈。混合图用环境的 ID 表示与控制器交换信息的整个系统，在线的说明中进一步指定物理端口。没有箭头的物理图可省略 `edges`。`scene` 写必要的空间约束、遮挡和科学例外，关系以所给材料为准。双向作用应写两条独立连接。文字或单位需原样提供。

`accents` 仅列需要靠颜色区分的身份，省略表示纯中性。不给颜色时从已有色卡按角色选色。手动色用 `colors`，固定色卡用 `palette_id`，二者互斥。无特别需求时正文用黑色，抽象节点留白，优先让实体、端口与关键线条承载强调色。用色卡给出的身份基色，底色和明暗派生值仅作备选。

审核顺序为实体与方向、缩小后的第一眼重心、文字与留白、最后是材质。`diagram_balance.py` 可定位边缘过空和重心偏移，无法辨认箭头、文字或物理含义。`diagram_audit.py --native figure.png --mm 85 42.5 --dpi 600` 检查原生像素，毫米高度应随实际宽高比修正。
