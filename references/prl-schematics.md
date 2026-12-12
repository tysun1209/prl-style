# 科学示意图与实验装置

先用一句话说清楚读者应看见哪种相互作用。记录主体、边界、接触点、视角、比例和矢量起点。给运动方向留余量，文字只标识读者无法从轮廓直接判断的部件。

## 选择几何

- [粒子和轨迹](diagram-evidence.md)。先放质心与边界，再画路径。对圆形障碍，沿整条路径检查中心距大于两半径之和，接触问题按实际条件处理。用短实箭头画瞬时方向，虚线只在需要时表示示意路径。轨迹不能穿过障碍或墙面。目标可用单个空心环。参看 N23-1、N24-1A、X13-1。
- 光路与器件。先沿主视图逐件追踪光路，再决定是否需要剖面。透明元件只画必要背面。薄边界可在切面内部用细排线表达厚度。参看 N18-1、N12-2、G0441b。
- 机制与状态。保持同一投影、尺度和手性，只突出改变的局部。球体用小面积宽高光和暗侧轮廓，圆柱顶面与侧面用明度区分，平整金属侧面可用密度渐变的细排线。参看 N19-1、N20-2。
- 若场景还接收控制信号，调用[混合图](prl-flowcharts.md)的 hybrid 规则。若原始证据是定量数据，沿用[数据图规范](figure-design.md)。

## 起稿与光影

- 白底、深灰细轮廓、局部强调色。物体有体积时统一为左上方柔光，接地处只留窄而轻的暗部，悬浮物保留真实间隙。效果应在缩小后仍能分出正面、侧面和接触关系。纯二维模型保持正投影，禁止用虚构厚度或表面阴影误导物理含义。
- 边界和引线可从 0.45–0.65 pt 起稿，运动矢量 0.8–1.1 pt，实心箭头长度约为线宽 4–6 倍。引线无箭头且只指一次，重复物体只标一个代表。色场单独归一化，不叠加光照。以上尺寸是可调起点。
- 用 [diagram_brief](diagram-brief.md) 的 particle、apparatus 或 mechanism。示意体的颜色不必按数量递增。将背景、器件、矢量、文字分层，避免用大块底色划分区域。

## 生图提示词

> 用白底精密科学插图表现{物理关系}。视角为{视角}，按{位置、比例、遮挡}放置{实体}。在{材料}的真实侧面加入细排线，{曲面}统一受光。沿{方向}从{作用点}画{矢量}。颜色仅用于{物理身份}。严格保留{短标签}，其余解释留在图注。输出原生高清 PNG。

> Draw a precise scientific plate on white. Preserve {projection, contacts and clearance}. Give {solid surfaces} fine section lines and {curved bodies} broad, subtle tonal modeling. Place {vectors} at {origins}. Restrict accents to {roles}. Typeset only {labels}. Keep quantitative fields free of illustrative shading.

## 验收

先遮住文字，看能否辨认主体和作用方向。再查数目、质心、箭头切线、完整轮廓、间隙、阴影和标签。局部错误只改对应区域。对照[来源记录](diagram-evidence.md)，按[重建检查](schematic-image-pptx.md)保留空间层次。
