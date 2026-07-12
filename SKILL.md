---
name: paper-slides
description: >-
  输入论文（PDF、LaTeX 源或完整论文源工程目录），自动生成瑞士国际主义（Swiss）极简风格的
  Beamer 幻灯片（.tex + 编译出的 .pdf）。当用户说“把这篇论文做成 slides /
  汇报 PPT”、“生成极简风学术演示”、“paper to slides”、“论文转幻灯片”时触发。
  支持中文与数学公式原生渲染；锁定版式 + 单一锚点色，杜绝“AI 味”土味设计。
  v3 升级：图标（fontawesome5）+ 三类图源（①精确裁切文内图 ②按内容绘制 ③网络实例图）
  + 深挖背景/动机（1–3 帧）。交付物为 Beamer PDF（不输出 PowerPoint）。
---

# Paper → Slides (Swiss Minimal) — v3

把学术论文转化为**瑞士国际主义极简风**的 Beamer 幻灯片。设计哲学：
**锁定版式，禁止自由发挥；单一锚点色；先读懂逻辑，再生成内容；编译即自检。**

## 核心升级（v3 新增）
- **图标（fontawesome5）**：`\mInsIcon{name}` 在锚点色中以小图标作小节/要点标记；`\mInsIcon[mInsMuted]{name}` 用中性灰作非强调标签。严禁其它颜色图标。
- **三类图源，主动组合**：
  - **① 精确裁切文内图表**（`scripts/crop_figure.py`）：从论文已有 PNG/PDF 图中按归一化坐标裁出特定子面板，聚焦关键细节。
  - **② 按内容绘制**（`assets/diagrams/common.tex` + `scripts/make_diagrams.py`）：把论文概念/协议/威胁模型画成独立 TikZ 图 → 编译为 PDF → `\includegraphics`。所有绘制图共用同一 Swiss 设计令牌。
  - **③ 网络实例图**（`scripts/fetch_web_asset.py`）：为背景/动机补充真实世界示例图（IoT 设备、PUF 硅片、RFID 等），**仅限 CC-BY / CC-BY-SA / 公有领域**，且必须写 `CREDITS.md` 署名。
- **深挖背景/动机**：动机丰富的论文允许 **1–3 帧**背景/Context（不再限于 1 帧），并用「动机挖掘」结构化展开（领域为何重要 → 现有方案的具体失败 → 空白）。

## 硬编码约束（绝不可违反）
1. 输出**必须**使用本 skill 主题：`\usetheme{MinSwiss}`（文件在 `assets/theme/`）。不得手写自定义颜色或版式。
2. 全篇**仅 1 个锚点色** `mInsAccent`（朱红），只用于：小节标记、关键数字、强调词（`\alert`）、图标、算法步骤序号、绘制图中唯一被强调的节点/箭头。绝不用于正文段落或大块填充。
3. 每页必须来自**锁定版式**之一（见下）。不得为排版手搓内联 tikz/自定义盒子；**绘制图必须以独立 `*.diag.tex` 文件编译为 PDF 后再 `\includegraphics`**（这是被认可的“绘制”，不破坏锁定版式）。
4. **垂直位置**：普通内容页必须顶部对齐；禁止用 `\vfill`、底部对齐或大段正向 `\vspace` 把文本推到下半区（标题页/致谢页除外）。
5. **编译必须成功**：跑 `scripts/build_deck.sh` 并修复所有错误后再交付；最终交付 `deck.tex` + `deck.pdf`（本 skill 不输出 PowerPoint）。
6. **网络图铁律**：③ 只允许 CC-BY / CC-BY-SA / 公有领域素材；每次抓取都要用 `fetch_web_asset.py` 把作者/许可/来源写入 `CREDITS.md`；不得编造署名。

## 工作流（严格按顺序）
1. **接收输入**：PDF 路径、`.tex` 源路径、完整论文源工程目录，或粘贴文本；可附带 `figures/` / `images/` 文件夹。若用户迁移了论文项目工程，必须优先使用工程中的原始图片资产。
2. **抽取内容与图表资产**（见 `references/extraction-guide.md`）：
   - 若有论文源工程 / `.tex` / `figures/`：先跑 `scripts/collect_assets.py --source <project-or-main.tex> --pdf <paper.pdf> --out assets/paper-assets` 复制原始图。
   - 只有 PDF 时：`scripts/collect_assets.py --pdf <paper.pdf> --out assets/paper-assets` 按图注位置自动精裁（兜底）。
3. **逻辑理解（必做，写 tex 前完成）**：产出「论文逻辑结构摘要」——一句话研究问题；动机与领域空白；方法管线；关键算法清单；图表资产清单（含三类图源可用性评估）；实验与结果要点 + 关键数；结论与展望。
4. **图源决策（v3 核心）**：对每张计划中的图，决定走 ① / ② / ③：
   - 文内已有且只需局部聚焦 → **①** `crop_figure.py` 精确裁切子面板。
   - 文中没有、但概念/协议/模型适合可视化 → **②** 写 `*.diag.tex` 用 `make_diagrams.py` 绘制。
   - 背景/动机需要真实世界佐证 → **③** 用 `fetch_web_asset.py` 抓 CC 图并署名。
   三类图应**主动组合**，让 slides 既有论文原图、也有自制澄清图、也有真实示例。
5. **背景/动机判断（v3 放宽）**：若动机/领域铺垫薄弱或领域对听众陌生 → 规划 **1–3 帧**“`[背景]`”帧，用「动机挖掘」结构化：
   - (a) 领域为何重要（配 ③ 网络实例图）；
   - (b) 现有方案的具体失败点（配 ② 绘制对比图或 ① 裁图）；
   - (c) 由此产生的空白。
   仅用可靠通识，不编造数字/引用；高度领域特定且不确定时少补并提示用户。
6. **生成大纲（先与用户确认）**：18–34 帧（典型 22–30）。结构示例（按论文裁剪）：
   标题 → `[背景]×1–3`（领域/威胁/前置知识，可含 ③ 图）→ 研究问题与动机 → 领域空白/挑战 →
   相关工作(可选) → 方法总览(架构图) → 方法细节1(算法/公式) → 方法细节2 →
   关键算法帧(`\mInsSteps`) → 实验设置 → 主结果(图+大数) → 消融/分析(表) →
   案例/示例图(可含 ①/②/③) → 讨论 → 结论 → 展望 → 致谢。
7. **逐帧选版式并填充**：
   - 标题页：`\maketitle`
   - 分节页：`\mInsSection{标题}`
   - 内容帧：`\begin{frame}{标题} ... \end{frame}`
   - 双栏：`\mInsTwoCol{左}{右}`
   - 图：`\mInsFigure[宽]{路径}{图注}`
   - 关键数：`\mInsBigStat{数值}{说明}`
   - 引述：`\mInsQuote{文本}{出处}`
   - 算法/步骤帧：`\begin{mInsSteps}\mInsStep 步骤…\end{mInsSteps}`
   - 结果表：`booktabs` 三线表帧
   - 图标：`\mInsIcon{fa-name}`（锚点色）或 `\mInsIcon[mInsMuted]{fa-name}`（中性灰）
8. **填充**：文字要点化（勿大段），公式原生写，关键处用 `\alert{}` 强调；主动把“有意义”的图排入对应帧，并用图标点缀小节/要点。
9. **校验**：`python scripts/validate_deck.py deck.tex`，修复任何 FAIL。
10. **编译**：`bash scripts/build_deck.sh deck.tex`（`latexmk -xelatex` 生成 PDF，已修复所有错误）。交付 `deck.tex` + `deck.pdf`。

## 三类图源使用细则
- **① 精确裁切**：`python scripts/crop_figure.py --in <src.png> --out <sub.png> --region x0,y0,x1,y1 [--margin 0.02] [--tight] [--pad-px N]`。坐标是归一化 0–1（左上原点）。`--tight` 剔除抗锯齿白边，`--pad-px` 加精确像素留白，margin 按裁切框比例计算。也可 `--autocrop [--largest] [--tight] [--bg 245]` 自动贴边裁出整图/去白边（忽略 `--region`）；`--largest` 只保留最大连通域，忽略散点。适合从技术细节大图中裁出 RIP-Feistel、CPM-KDF 等子块单独讲解。
- **② 按内容绘制**：在 slides 目录建 `figures/<name>.diag.tex`，首行 `\input{common}`，用 `mavenv` TikZ 构件（`mbox`/`maccent`/`msoft`/`marrow`/`mredarrow`/`mlab`/`mtitle`）画图；跑 `python scripts/make_diagrams.py --dir figures` 生成 `<name>.diag.pdf`，再 `\mInsFigure{figures/<name>.diag.pdf}{…}`。绘制图里**仅一个**节点/箭头可用 `maccent`/`mredarrow`（锚点色），其余用 `mbox`/`marrow`。
- **③ 网络实例图**：先在网上确认许可（Wikimedia Commons 的 CC-BY / CC-BY-SA / Public Domain 最佳），再 `python scripts/fetch_web_asset.py --url <图直链> --name <id> --author <作者> --license <许可> --source <来源页> --out figures/web`，并把署名留在 `figures/web/CREDITS.md`。帧内图注末尾加 `（图源：<作者>，<许可>）`。

## 编译前检查：主题文件必须在搜索路径内
`\usetheme{MinSwiss}` 依赖 `assets/theme/*.sty`。编译前请选择其一：
- 把 `assets/theme/*.sty` 复制到 `deck.tex` 同目录；或
- 设置 Windows 环境变量：`TEXINPUTS="path/to/assets/theme;"`（注意用 `;` 分隔并保留尾部 `;`）。

## 已知坑（编译失败速查）
- **`\mInsTwoCol` 里 `\mInsFigure` 不能做某一栏的「唯一首个」子元素**：若左栏（或右栏）中 `\mInsFigure` 是**该栏第一个也是唯一**的内容，beamer 的 `column`/`minipage` 环境闭合会被吞掉，报错 `begin{minipage} ... ended by end{altenv}`、`Missing }`、`Runaway argument?`，且错误总指到 `\end{frame}`。修复：在该栏先放一个非图占位（`\vspace*{1em}` 或文字/大数），把图放到**第二**个子元素或换到另一栏；或直接把图改为整栏 `\mInsFigure`（不在 TwoCol 内）。已验证：图作为 TwoCol 某栏的「第二个/后续」子元素时正常（如背景帧里先放文字再放图）。
- **`\mInsFigure[w]{path}{` 后不要紧跟 `%`**：避免 `}{%` 这种「图注左花括号后立刻注释」。在 TwoCol 参数里它会触发 `Runaway argument?`（xelatex 把换行吞掉后参数扫不到结尾）。改用 `{` 后直接换行（TeX 把换行当空格），图注仍可多行书写。
- **`\mInsBigStat{$\mathbf{X}$}{...}` 的 `\mathbf{` 必须在本 `$` 内闭合**：写成 `$\mathbf{3.67\times}$`（不要写成 `$\mathbf{3.67\times$` 漏掉 `}`）。
- **本 skill 只交付 Beamer PDF，不输出 PowerPoint**：PPTX 导出（含 `pdf_to_pptx.py` 图像型回退与 `pptx_helpers.py` 原生方案）已移除。若用户明确要求 `.pptx` 再单独评估，不要默认产出。
- **③ 网络图要「准」不要「多」**：用户明确反馈「图找得不准」宁可少放。优先用**与论文语境吻合**的图——真实硬件/场景（如本文评估板 NXP LPC55S69、资源受限 MCU 如 ESP32、smart meter），**不要**拿 Raspberry Pi 4（非资源受限）或某款无关老芯片的裸片照（如 Intel 486 die）冒充 PUF 来源，那属于不准。抓图前在 Commons 用 `ESP32` / `ARM Cortex-M33` / `smart meter` 之类与论文主体一致的关键词搜，确认主体一致再抓；用 TikZ 图（②）或论文自有裁图（①）补足概念，比强行塞不准的网络图更好。
- **`\mInsFigure` 必须同时约束宽和高（防「触底线」）**：原宏只约束 `width=#1\linewidth`，对高宽比 < ~2 的图（如 poster 概览图 3:2、性能图 ~1.6:1），按宽度缩放后高度会超出可用文本区 → 图底贴住/越过脚线（用户反馈「触底线」）。修复：在 `\includegraphics` 中**同时加** `height=0.60\textheight,keepaspectratio`，让 LaTeX 在宽高超限时自动等比缩小。默认 scale 从 0.72 降至 0.68，caption skip 从 0.35em 降至 0.25em。同时可将 frametitle 底部 skip 从 `0.7em` 减到 `0.55em` 以整体上移内容。此修复已写入 v2 版本主题文件；新建 deck 应直接使用带 height 约束的版本。
- **xelatex 沙箱写字节码被拦**：跑任何 python 脚本前设 `PYTHONDONTWRITEBYTECODE=1`，否则 `__pycache__` 写入被拒导致 `Permission Denied`。

## 文件地图
- `assets/theme/beamerthemeMinSwiss.sty`（+ color/font）— 锁定设计系统（含 `\mInsSteps`、`\mInsIcon`）。
- `assets/diagrams/common.tex` — 绘制图共享的 Swiss 设计令牌 + TikZ 构件；被 `*.diag.tex` 的 `\input{common}` 引用。
- `references/academic-deck-rubric.md` — 质量清单（含 v3 图标/三类图/背景检查）。
- `references/extraction-guide.md` — 输入解析 + 逻辑理解 + 图表/算法/背景规范。
- `scripts/validate_deck.py` — 结构/配色检查（帧数默认 16–34，典型 22–30）。
- `scripts/build_deck.sh` — 仅编译 PDF（`latexmk -xelatex`）；不导出 PowerPoint。
- `scripts/make_diagrams.py` — 将 `*.diag.tex` 用 xelatex 编译为 PDF 图。
- `scripts/crop_figure.py` — 归一化坐标精确裁切文内图（①）；支持 `--tight` 白边剔除、`--largest` 最大连通域、`--pad-px` 像素留白、边缘 1px 精修。
- `scripts/fetch_web_asset.py` — 抓取 CC 授权网络图并写 `CREDITS.md`（③）。
- `scripts/collect_assets.py` — 论文源工程 / PDF 图表资产收集器。

## 设计令牌（仅供参照，勿覆盖）
bg `#FFFFFF` · ink `#111111` · muted `#6B6B6B` · rule `#E5E5E5` · accent `#E5484D`

## 示例调用
> “用 paper-slides 把这篇论文做成约 26 页极简汇报 slides，背景深挖、用上图标和真实实例图。”
