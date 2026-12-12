# 从模型 PNG 到可编辑 PPT

默认先让当前 agent 的内置绘图模型完成视觉设计，再参照定稿重建 PowerPoint。模型负责构图与美感，PPT 原生对象负责后续修改。用户明确要求代码绘制时才使用原有 Matplotlib 路线。

## 选择生图指南

方法、分支与信息反馈用[流程图提示词](prl-flowcharts.md)，物理对象与空间约束用[示意图提示词](prl-schematics.md)。混合图优先让控制线直接接到真实场景，独立问题再分面。同一实体复用颜色。使用宿主内置生图模型生成原生 PNG 并检查，按需定向修改。定量数据必须来自真实计算或测量。原图定稿后记录各关键对象的像素范围、方向与准确文本，再建立 scene。

## 重建：把像素中的含义恢复成对象

PNG 没有可恢复的原始图层，不能可靠地“一键转成完全可编辑 PPT”。agent 需要看图、识别对象、建立对应关系，再调用导出工具。

1. 保留定稿 PNG；以相同宽高比建立 PPT 画布。
2. 按实际视觉边界划分对象：科学主体、容器与边界、箭头、轨迹、文字、放大引线、局部视图。为对象命名并按语义分组，便于在 PowerPoint 的选择窗格中修改。
3. 圆与盒子使用原生形状；复杂轮廓和曲线用可编辑自由曲线；箭头用连接线／路径的端点箭头，记录方向与含义；文字用真正的文本框。线与标签分开，字体与颜色可直接改。
4. 以生成 PNG 的布局为参照，保持主体比例、间距、颜色身份和曲线走向。必要的科学修正要明确说明。保留轮廓、排线、接触阴影与高光的尺度。用原生渐变或分组曲线表示基础明暗。复杂纹理单列为可替换素材。逐一对照原图、PPT 渲染和缩小后的版面，若材质消失或路径被直线替代，修正重建稿。保留模型原图供视觉验收。
5. 照片、复杂材质、体渲染可作为单独位图对象保留，列出哪些部分不能编辑内部结构。主要科学几何与所有标签仍要尽量重建；不要通过大量像素小方块制造“可编辑”的假象。
6. 第一页放重建图；第二页单独保留原始 PNG 并命名为视觉参照。完整 PNG 不铺在第一页底下冒充可编辑内容。

## 本包的导出器

依赖 `python-pptx`（已列入根目录 requirements）。读取[完整示例 scene](../assets/examples/model-first-schematic/fig1.scene.json)了解对象结构。它是 agent 看图之后写出的重建描述，导出器本身不做视觉识别。

```bash
python scripts/schematic_to_pptx.py assets/examples/model-first-schematic/fig1.scene.json --output figures/fig1.pptx
python scripts/schematic_to_pptx.py assets/examples/model-first-schematic/fig1.scene.json --output figures/fig1.pptx --office libreoffice
```

`--office` 指定现有 LibreOffice／soffice 可执行文件，实际打开 PPTX，并将第一页渲染为 `fig1.preview.png`（默认 600 dpi）；中间 PDF 位于临时目录，不作为默认交付格式。未提供此参数时只完成 PPTX 结构检查，不能宣称已验证打开后的视觉效果。

scene 的主要字段：

| 字段 | 含义 |
| --- | --- |
| `schema_version: 1` | 当前格式 |
| `width_mm`, `height_mm` | 最终物理尺寸，与源图宽高比一致 |
| `source_png.path`, `source_png.sha256` | 相对 scene 的源 PNG 路径与文件哈希 |
| `objects` | 从后往前的绘制顺序；每个对象有唯一 `id` 和 `kind` |
| `box: [x,y,w,h]` | 毫米坐标，左上角为原点，向右／向下为正 |
| `kind` | `rect`、`roundrect`、`ellipse`、`text`、`path`、`connector`、`group`、`raster` |
| `commands` | path 的 `M`、`L`、`C`（三次曲线）、`Z` 命令，使用同一毫米坐标 |
| `start`, `end` | 直线连接器端点；箭头由 `arrow_end`／`arrow_start` 指定 |
| `meaning`, `from`, `to` | 箭头含义与对象关系；不等同于 PowerPoint 的自动吸附 |
| `fill`, `stroke`, `line_pt`, `dash` | 填色、线色、磅值与虚线 |
| `text`, `font_pt`, `bold`, `align` | 真正的文本框内容与排版；默认英文 Times New Roman，东亚文字 SimSun |
| `objects`（group 内） | 分组对象，仍使用画布绝对坐标 |
| `path`, `raster_reason`（raster 内） | 保留位图的路径与原因 |

导出器检查源 PNG 哈希、画布比例、无效几何、重复 ID 和关系端点，保存后重新读取 PPTX 统计文本、原生对象和位图。它不自动识别遮挡、文字溢出或科学错误。连接器端点与路径可编辑，但移动节点后可能需要手动调整连线。

## 最终核对与分辨率

用可用的 PowerPoint／LibreOffice 打开或渲染 PPTX，检查实际文字换行、字体、箭头、图层和留白，再与源 PNG 并排查看。至少改一次文字、移动一个对象并保存重开，以确认内容不是扁平截图。没有渲染引擎时交代尚未完成的视觉检查，不用另一个绘图库的图冒充 PPT 截图。

600 dpi 是最终出版尺寸下的目标。178 mm 宽对应约 4205 像素。模型若只输出 1774 像素，则在该宽度下约为 253 dpi；改元数据或插值放大都不增加真实细节。保留模型原始 PNG 并记录这一事实。重建的原生 PPT 对象可以另行渲染为实际 600 dpi PNG；两份图需清楚区分。对保留的位图仍按其放置尺寸检查有效分辨率。

默认交付：**模型 PNG、可编辑 PPTX、图注**，同时保留 scene JSON。有渲染能力时附 PPT 预览。其他图像格式按需输出。若宿主没有内置图像工具，简短说明能力缺口，让用户选择可用绘图工具、提供定稿 PNG 或指定代码绘制；不要私自转用需要密钥或额外付费的接口。

## 逐对象验收

1. 用原生像素在定稿原图上标记关键对象。保存[独立标记文件](../assets/examples/model-first-schematic/fig1.landmarks.json)，`source_sha256` 对应 PNG。`objects` 以对象 ID 为键。`box_px` 为左、上、右、下四个像素坐标，文字再写 `text`。直箭头用 `edge_px` 记录起点和终点，另写 `from`、`to` 和 `arrow_end` 或 `arrow_start`。曲线另查控制点及遮挡。先看原图再标记，不能直接复制 scene 坐标充当独立证据。
2. 先查原图，再导出并实际渲染。命令相对于技能根目录，`--office` 传入可用的 LibreOffice / soffice 路径。

```sh
python scripts/diagram_audit.py --native assets/examples/model-first-schematic/fig1-model.png --mm 178 89 --dpi 600
python scripts/schematic_to_pptx.py assets/examples/model-first-schematic/fig1.scene.json --landmarks assets/examples/model-first-schematic/fig1.landmarks.json --output figures/fig1.pptx --office libreoffice --require-export
```

示例第一条会返回非零，原图像素不足。仍可执行第二条重建。只要求原图达到目标时可在导出命令中加 `--require-native`。`--require-export` 要求实际渲染、有效像素、页面尺寸、矢量路径、保留位图和结构检查均合格。`*.preview.png` 即第一页单独渲染的高清 PNG。不能用它覆盖原图。

3. 查看 `*.export.json` 中的 `native_resolution`、`embedded_resolution`、`preview.resolution` 和 `comparison`。按两轴所需像素向上取整，两轴都满足才通过。此检查不能识别输入图片此前是否经过插值。若位图不足，换原始素材、减小物理尺寸或重建矢量。
4. `comparison.objects` 对照对象 ID、分组、层次、坐标变换、路径、线端箭头、填色、文本和语义描述。独立锚点还检查源图位置、标签和箭头起止关系。`flagged_regions` 指出原图与真实渲染的局部颜色或重心偏差。区域重叠、字体变化及抗锯齿都可能触发提示，逐项看图后另记结论。未标锚点的对象只有结构与局部像素对照。没有渲染时标记 `unrendered`。导出通过不能代替人对科学内容的确认。
5. 修改 PPTX 后重新渲染，再运行 `python scripts/diagram_audit.py scene.json edited.pptx --rendered edited.png --landmarks landmarks.json`。使用本次渲染文件，核对输出哈希。手动修改导致的结构差异也会被标出。正式修订要同步 scene 和原图标注，保留原始版本。
