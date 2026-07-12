# paper-slides · 论文秒变瑞士极简风 Slides

> 一个 [WorkBuddy](https://www.codebuddy.cn) Skill：把学术论文（PDF / LaTeX 源 / 论文工程目录）自动转化为**瑞士国际主义（Swiss）极简风格**的 Beamer 幻灯片（`.tex` + 编译出的 `.pdf`）。

设计哲学只有一句话：**锁定版式，禁止自由发挥；单一锚点色；先读懂逻辑，再生成内容；编译即自检。**
杜绝“AI 味”土味设计——不堆渐变、不撒彩虹色、不手搓花哨盒子。

---

## 特性（v3）

- **Swiss 锁定设计系统**：`assets/theme/` 内置 MinSwiss 主题（颜色、字体、版式、图标、步骤环境全部锁定）。全篇仅 **1 个锚点色**（朱红 `#E5484D`）用于强调，其余皆黑/灰/白。
- **图标（fontawesome5）**：`\mInsIcon{name}` 在锚点色中以小图标作小节/要点标记；`\mInsIcon[mInsMuted]{name}` 用中性灰作非强调标签。
- **三类图源，主动组合**（这是 v3 的核心）：
  1. **精确裁切文内图**（`scripts/crop_figure.py`）——从论文已有 PNG/PDF 图中按归一化坐标裁出特定子面板，聚焦关键细节；支持 `--tight` 白边剔除、`--largest` 最大连通域、`--pad-px` 像素留白、边缘 1px 精修。
  2. **按内容绘制**（`assets/diagrams/common.tex` + `scripts/make_diagrams.py`）——把论文概念/协议/威胁模型画成独立 TikZ 图，编译为 PDF 后再 `\includegraphics`；所有绘制图共用同一 Swiss 设计令牌。
  3. **网络实例图**（`scripts/fetch_web_asset.py`）——为背景/动机补充真实世界示例图（IoT 设备、PUF 硅片、RFID 等），**仅限 CC-BY / CC-BY-SA / 公有领域**，且必须写 `CREDITS.md` 署名。
- **深挖背景/动机**：动机丰富的论文允许 **1–3 帧**背景/Context，并用「动机挖掘」结构化展开（领域为何重要 → 现有方案的具体失败 → 空白）。
- **原生中文 + 数学公式**：基于 XeLaTeX，中文字体与公式原生渲染。
- **严格自检**：`validate_deck.py` 做结构/配色检查，`build_deck.sh` 编译即验证。

> ⚠️ 本 Skill **只交付 Beamer PDF，不输出 PowerPoint**。PPTX 导出（图像型回退与原生方案）已移除——若你需要 `.pptx` 请另行说明。

---

## 安装（WorkBuddy Skill）

把本仓库作为用户级 Skill 放入 WorkBuddy 的技能目录即可：

```bash
# 方式一：直接克隆到技能目录
git clone https://github.com/asiponline/paper2slides_skill.git \
  ~/.workbuddy/skills/paper-slides

# 方式二：下载 ZIP 后解压到 ~/.workbuddy/skills/paper-slides/
```

目录结构需保持 `SKILL.md` 在根、`assets/`、`scripts/`、`references/`、`examples/` 同级的布局。

---

## 快速开始

在 WorkBuddy 对话框里直接说：

> “用 paper-slides 把这篇论文做成约 26 页极简汇报 slides，背景深挖、用上图标和真实实例图。”

或给出论文路径 / 工程目录 / 粘贴文本，Skill 会按以下顺序工作：

1. **接收输入**：PDF、`.tex` 源、论文工程目录，或粘贴文本；可附带 `figures/` 文件夹。
2. **抽取内容与图表资产**：`collect_assets.py` 复制原始图，或按图注位置自动精裁（仅有 PDF 时兜底）。
3. **逻辑理解（必做）**：产出论文逻辑结构摘要——研究问题、动机与空白、方法管线、关键算法、图表资产清单、实验要点与关键数。
4. **图源决策**：对每张图选择 ① 裁切 / ② 绘制 / ③ 网络实例，三类主动组合。
5. **大纲确认**：18–34 帧（典型 22–30），先与用户确认再生成。
6. **逐帧填充**：用锁定版式（标题页 / 分节页 / 内容帧 / 双栏 / 图 / 关键数 / 引述 / 步骤 / 三线表）。
7. **校验 + 编译**：`validate_deck.py` 检查 → `build_deck.sh deck.tex` 编译出 `deck.pdf`。

编译前请确保护主题文件在 TeX 搜索路径内：把 `assets/theme/*.sty` 复制到 `deck.tex` 同目录，或设置环境变量 `TEXINPUTS="path/to/assets/theme;"`。

---

## 三类图源使用细则

```bash
# ① 精确裁切：归一化坐标 (x0,y0,x1,y1 ∈ [0,1])
python scripts/crop_figure.py --in fig.png --out sub.png \
  --region 0.30,0.10,0.70,0.55 --tight --pad-px 6

# 自动贴边 + 去白边 + 只留最大连通域
python scripts/crop_figure.py --in poster.png --out poster.png \
  --autocrop --tight --largest

# ② 按内容绘制：写 figures/<name>.diag.tex（首行 \input{common}），再
python scripts/make_diagrams.py --dir figures

# ③ 网络实例图：仅 CC 授权，并自动写 CREDITS.md
python scripts/fetch_web_asset.py --url <直链> --name <id> \
  --author <作者> --license <许可> --source <来源页> --out figures/web
```

---

## 设计令牌（仅供参照，勿覆盖）

| 角色 | 值 |
|------|-----|
| 背景 bg | `#FFFFFF` |
| 墨色 ink | `#111111` |
| 中性 muted | `#6B6B6B` |
| 分隔线 rule | `#E5E5E5` |
| 锚点色 accent | `#E5484D`（朱红） |

---

## 目录结构

```
paper-slides/
├── SKILL.md                 # Skill 定义（触发词、约束、工作流、已知坑）
├── assets/
│   ├── theme/              # 锁定设计系统：MinSwiss beamer 主题
│   └── diagrams/
│       └── common.tex     # 绘制图共享的 Swiss 设计令牌 + TikZ 构件
├── scripts/
│   ├── build_deck.sh       # 仅编译 PDF（latexmk -xelatex）
│   ├── validate_deck.py    # 结构/配色检查
│   ├── crop_figure.py      # ① 精确裁切文内图
│   ├── make_diagrams.py    # ② 编译 *.diag.tex → PDF
│   ├── fetch_web_asset.py  # ③ 抓取 CC 网络图 + 写 CREDITS.md
│   ├── collect_assets.py   # 论文源/PDF 图表资产收集
│   └── extract.py         # 论文内容抽取
├── references/
│   ├── academic-deck-rubric.md   # 质量清单
│   └── extraction-guide.md       # 解析 + 逻辑理解规范
└── examples/              # 示例 deck（tex + 编译产物）
```

---

## 许可

- **Skill 代码与主题**：见仓库 [`LICENSE`](./LICENSE)（MIT）。
- **③ 网络实例图**：每张图必须遵循其原始 CC 许可，署名信息记录在 `CREDITS.md` 中；本仓库不附带任何非自有版权的图片素材。
- **① / ② 图源**：来自论文原图裁切或自绘，版权归原论文作者，引用时请遵循原论文许可。

---

> 由 [asiponline](https://github.com/asiponline) 维护 · 基于 WorkBuddy Skill 框架
