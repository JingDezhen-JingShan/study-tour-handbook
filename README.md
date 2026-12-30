# 研学手册设计 · Study Tour Handbook

把一份行程、一套讲解 PPT 或一本旧手册，变成孩子在现场能看、能画、能带走的任务册。面向带队老师、博物馆教育人员和研学产品设计者。

**[看四页学生样例](examples/student.pdf) · [看教师带队说明](examples/teacher.pdf) · [下载 A4 双面折页](examples/booklet.pdf) · [阅读技能入口](skills/study-tour-handbook/SKILL.md)**

![四页样例，认器物、留记号、挑形状、做设计](examples/preview.jpg)

示例《小窑工的点心会》适合小学二至四年级，任务约 27 分钟，另留移动和收发材料时间。孩子先找壶嘴，借它的曲线画自己的记号，再比较盘碗，最后为喜欢的人设计一只点心盘。搭档要从画里找回记号。图为原创器形示意，不对应特定馆藏。

## 在 Codex 中使用

下载本仓库并解压。复制 [skills/study-tour-handbook](skills/study-tour-handbook) 整个目录到以下任意一个位置。安装完成后，SKILL.md 应直接位于 study-tour-handbook 文件夹内。

| 使用范围 | 放置位置 |
|---|---|
| 当前项目 | 项目根目录下的 `.agents/skills/study-tour-handbook/` |
| 当前用户 | 用户主目录下的 `.agents/skills/study-tour-handbook/` |

也可以在 GitHub 打开上面的技能目录，复制该目录网址，告诉 Codex “请用 $skill-installer 从这个 GitHub 目录安装技能”，随后附上网址。未显示时重启 Codex。可参看 [Codex 技能说明](https://developers.openai.com/codex/skills/)。

**复制下面任意一段就能试用。**

> 用 $study-tour-handbook 把附上的博物馆讲解 PPT 改成四页 A5 手册。对象是三年级学生，只有最后一站有桌子。先给逐页文案和课件页码对照表。

> 用 $study-tour-handbook 改造这本太像试卷的手册。保留原题和图，减少抄写，加入贯穿首尾的记号。请交付可编辑源稿、学生 PDF 和教师说明。

> 用 $study-tour-handbook 设计一份校园植物观察册。六年级，两人一组，35 分钟，不采摘。最后让同伴只凭叶脉速写认出是哪棵树。

## 不装技能也能试做

在仓库根目录运行以下命令。使用 Python 3.10 或更高版本，生成 HTML 不需要网络、第三方库或 API 密钥。部分环境使用 python3 或 py 代替 python。

~~~sh
python skills/study-tour-handbook/scripts/render.py skills/study-tour-handbook/assets/example.json output
~~~

打开 output/student.html 和 output/teacher.html。想要换主题，复制 [示例 JSON](skills/study-tour-handbook/assets/example.json) 和同目录的 vessels.svg 到自己的项目，改文字和图片后把上方路径替换成新 JSON 的路径。输出到新的目录以保留原稿。

- **内容设计**　[儿童任务、年龄调整与多日衔接](skills/study-tour-handbook/references/learning.md)
- **版式改进**　[视觉、可写空间和印前检查](skills/study-tour-handbook/references/layout.md)
- **制作文件**　[字段、浏览器打印、可选 PDF 拼版与排错](skills/study-tour-handbook/references/production.md)

想直接试印，打开 examples/booklet.pdf，选 A4 横向、双面、短边翻转，居中对折。文件已经拼版。请先试印一张。

## 适用边界与验证

技能可设计不同主题、页数和交付格式。附带的轻量模板专用于每页一站的 A5 活动册，支持选择题、手写线、绘画区及每页一张可选图。课件解析、史料核验、创作插画和复杂版式需要结合实际工具处理。脚本不会代替教师判断。

在仓库根目录执行 `python -m unittest discover -s tests -v` 运行自测。安装 pypdf 6.x 后还会验证 PDF 页面配对与输出顺序。

发布自己的改编项目时，检查姓名、联系方式、照片元数据、馆藏图片使用范围和内部链接。仓库示例不包含原项目的客户资料、课件、品牌角色或私人文件。
