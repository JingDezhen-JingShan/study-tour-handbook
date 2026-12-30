# 从内容到纸面

## 选择制作方式

已有 Word、PPT 或排版源稿且用户要求保留格式时，在副本上改，文字和作答区保持可编辑。多图对比、特定印章尺寸、地图标记和跨页插图用适合的专门版式。以下轻量模板面向“一页一个站点、一张可选插图、若干作答区”。多日项目可按天分册。

## 制作示例

定位本技能中与 SKILL.md 同级的 scripts 和 assets。命令以技能文件夹为当前目录。请把输出放在用户项目，避免把本次作业写进共享技能。脚本使用 Python 3.10 以上，渲染 HTML 只需标准库。

~~~sh
python scripts/render.py assets/example.json output
~~~

会产生独立的 student.html 和 teacher.html。两份文件均内嵌样式，学生插图以数据形式嵌入，支持离线浏览。先复制 JSON 及相应插图到项目再改。JSON 为可编辑内容源，布局源为 assets/layout.html。重复生成请用新目录，确认替换时才加 --overwrite。

## 输入字段

按 [example.json](../assets/example.json) 修改 UTF-8 JSON。输入文本按纯文字处理，换行用 JSON 转义。增加页时复制完整页对象，更新衔接语和答案。页序和活动总分钟数自动计算，**正文中的页码、甲乙丙和答案不会自动改写**。

| 范围 | 必填 | 说明 |
|---|---|---|
| 整册 | title、audience、question、pages | 标题、适用对象、核心问题、非空页数组。对象和问题在教师版显示 |
| 每页 | station、title、intro、blocks、next、teacher | 短站名、学生标题、开场白、任务数组、页脚提示、教师对象。最后一页的 next 为分享提示 |
| 教师 | place、minutes、materials、ask、check、backup | 位置、正整数分钟、物料、口令、答案或评价依据、替代做法 |
| 选择 | type 为 choices、label、options | 选项为至少两个非空字符串。注明圈一个或多个 |
| 记录 | type 为 lines、label、count | 1 至 12 行。站立记录用一行或口答 |
| 绘画 | type 为 draw、label、mm | 整数 15 至 130 毫米。总高度取决于本页其他内容 |

可选的 image 是 JSON 同目录或其子目录中的 PNG、JPEG、WebP 或自包含 SVG 相对路径。配图时另填 alt 和 caption。仅使用可信、获准分发的本地图片，先去除不应发布的元数据。图中有多处微小证据时，调整 CSS 的图片高度或为该页单独排版。示例的 SVG 是原创教学示意图，不能当作馆藏证据。

## 输出 PDF

1. 打开 student.html。若顶部出现红色页码提示，检查图片或删减内容、拆页。提示只做初筛。模板不自动缩字。教师页可在手机上直接看。
2. 用支持 CSS 分页的浏览器打印。学生选 A5 竖向、无额外页边距、100% 缩放，教师选 A4 竖向。开启背景图形，关闭网页页眉页脚。可用本机浏览器自动化导出，启用 printBackground 和 preferCSSPageSize。若用户要文件且环境支持，直接导出并渲染检查。
3. 先核对学生 PDF 为自然顺序、每个站点一页。需要 A4 双面折页时再执行下列可选步骤。安装依赖时优先使用已有环境或项目虚拟环境。

~~~sh
python -m pip install "pypdf>=6,<7"
python scripts/booklet.py output/student.pdf output/booklet.pdf
~~~

只接收页数为 4 的倍数、未加密、无旋转的 A5 竖版静态 PDF。先在源稿补足需要的页，勿偷偷补白。输出位置必须未被占用。折页脚本不转换交互表单，也不处理专业印刷的多帖与爬移。按[印前检查](layout.md)验收。

## 快速排错

- 导出多页或页底溢出时，先检查字体回退、浏览器页眉页脚与纸张尺寸，然后删掉学生页上多余的讲解，最后再调整作答区。
- 从外部材料复制文字后如出现空白方块，换用本地支持简体中文的字体并检查导出的 PDF。
- 没有 Python 时，仍可依据任务结构手动排版。没有 PDF 工具时，说明交付的是 HTML 及其打印方式。
