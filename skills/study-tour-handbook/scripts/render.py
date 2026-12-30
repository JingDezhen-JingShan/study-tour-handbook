"""Generate two standalone HTML files from a local UTF-8 lesson plan."""
import argparse
import base64
import html
import json
from pathlib import Path
from string import Template
import xml.etree.ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets"
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".webp": "image/webp", ".svg": "image/svg+xml"}


def require(test, message):
    if not test:
        raise ValueError(message)


def field(obj, name):
    require(isinstance(obj, dict), "应为 JSON 对象")
    value = obj.get(name)
    require(isinstance(value, str) and value.strip(), f"缺少非空文字字段 {name}")
    return html.escape(value.strip()).replace("\n", "<br>")


def integer(obj, key, low, high):
    n = obj.get(key)
    require(type(n) is int and low <= n <= high, f"{key} 应为 {low} 至 {high} 的整数")
    return n


def picture(page, root):
    if "image" not in page:
        return ""
    value = page["image"]
    require(isinstance(value, str) and value, "image 需要相对路径")
    path = Path(value)
    require(not path.is_absolute() and not path.drive and ".." not in path.parts,
            "图片应位于 JSON 所在目录或其子目录")
    path = (root / path).resolve()
    require(path.is_relative_to(root) and path.is_file(), f"图片不可用 {value}")
    mime = MIME.get(path.suffix.lower())
    require(mime, f"不支持的图片格式 {value}")
    raw = path.read_bytes()
    require(raw, "图片内容为空")
    if mime == "image/svg+xml":
        require(ET.fromstring(raw).tag.split("}")[-1] == "svg", "SVG 缺少根节点")
    data = base64.b64encode(raw).decode("ascii")
    return (f'<figure><img src="data:{mime};base64,{data}" alt="{field(page,"alt")}">'
            f'<figcaption>{field(page,"caption")}</figcaption></figure>')


def task(block):
    kind = field(block, "type")
    label = field(block, "label")
    if kind == "choices":
        options = block.get("options")
        require(isinstance(options, list) and len(options) >= 2, "choices 至少要有两个选项")
        cells = "".join('<span>' + field({"value": x}, "value") + '</span>' for x in options)
        return f'<div><h2>{label}</h2><div class="choices">{cells}</div></div>'
    if kind == "draw":
        height = integer(block, "mm", 15, 130)
        return f'<div><h2>{label}</h2><div class="draw" style="height:{height}mm"></div></div>'
    if kind == "lines":
        lines = '<div class="line"></div>' * integer(block, "count", 1, 12)
        return f'<div><h2>{label}</h2>{lines}</div>'
    raise ValueError(f"未知任务类型 {kind}")


def build(source):
    data = json.loads(source.read_text(encoding="utf-8-sig"))
    title, audience, question = (field(data, k) for k in ("title", "audience", "question"))
    pages = data.get("pages")
    require(isinstance(pages, list) and pages, "pages 需要至少一页")
    student, teacher, total = [], [], 0
    names = [field(page, "station") for page in pages]
    for i, page in enumerate(pages, 1):
        try:
            heading, intro, carry = (field(page, k) for k in ("title", "intro", "next"))
            blocks = page.get("blocks")
            require(isinstance(blocks, list) and blocks, "blocks 缺少任务")
            tasks = "".join(task(b) for b in blocks)
            art = picture(page, source.resolve().parent)
            if len(pages) <= 5:
                track = "".join(f'<span class="{"active" if j == i else ""}">{j} {name}</span>'
                                for j, name in enumerate(names, 1))
            else:
                track = f'<span class="active">{i} {names[i-1]}</span>共 {len(pages)} 页'
            tip = "下一步" if i < len(pages) else "分享"
            student.append(f"""<section class="sheet c{(i-1)%4}">
<header><strong>{title}</strong><b>{i:02d} / {len(pages):02d}</b></header>
<nav>{track}</nav><main><h1>{heading}</h1><p>{intro}</p>{art}{tasks}</main>
<footer><b>{tip}</b><span>{carry}</span></footer></section>""")
            guide = page.get("teacher")
            require(isinstance(guide, dict), "缺少 teacher")
            mins = integer(guide, "minutes", 1, 1440)
            total += mins
            details = "".join(f"<dt>{name}</dt><dd>{field(guide,key)}</dd>"
                              for key, name in (("materials","物料"), ("ask","提问"),
                                                ("check","判据"), ("backup","备用")))
            teacher.append(f"""<article class="c{(i-1)%4}"><h2>{i:02d}　{names[i-1]} · {heading}</h2>
<p>{field(guide,'place')}　/　{mins} 分钟</p>
<dl>{details}<dt>{tip}</dt><dd>{carry}</dd></dl></article>""")
        except (ValueError, OSError, ET.ParseError) as err:
            raise ValueError(f"第 {i} 页 · {err}") from err
    lead = (f"<h1>{title} · 带队说明</h1><p>{audience}</p><p>{question}</p>"
            f"<p>任务共 {total} 分钟，另计移动、等候和物料收发。</p>")
    template = Template((ASSETS / "layout.html").read_text(encoding="utf-8"))
    return {name + ".html": template.substitute(
        mode=name, title=title, content="\n".join(body),
        paper="148mm 210mm" if name == "student" else "A4",
        margin="0" if name == "student" else "15mm")
        for name, body in (("student", student), ("teacher", [lead] + teacher))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--overwrite", action="store_true", help="覆盖同名输出")
    args = ap.parse_args()
    try:
        files = build(args.plan)
        args.out.mkdir(parents=True, exist_ok=True)
        for name in files:
            target = args.out / name
            require(not target.is_symlink() and target.resolve() != args.plan.resolve(), "输出路径冲突")
            require(args.overwrite or not target.exists(), f"{target} 已存在，请换目录或用 --overwrite")
        for name, contents in files.items():
            (args.out / name).write_text(contents, encoding="utf-8")
            print(args.out / name)
    except (OSError, ValueError, ET.ParseError) as err:
        ap.error(str(err))


if __name__ == "__main__":
    main()
