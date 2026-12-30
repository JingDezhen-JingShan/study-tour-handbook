"""Impose portrait A5 pages on landscape A4 sheets for a single folded booklet."""
import argparse
import math
from pathlib import Path

MM = 72 / 25.4


def pairs(count):
    if count < 4 or count % 4:
        raise ValueError("总页数须为 4 的倍数。请先设计补页或显式添加空白页。")
    for lo in range(0, count // 2, 2):
        hi = count - lo - 1
        yield hi, lo
        yield lo + 1, hi - 1


def impose(source, target):
    from pypdf import PdfReader, PdfWriter, Transformation
    if source.resolve() == target.resolve() or target.exists() or target.is_symlink():
        raise ValueError("请指定未占用的新输出文件名")
    reader = PdfReader(source)
    if reader.is_encrypted:
        raise ValueError("请先提供可直接读取的 PDF")
    order = list(pairs(len(reader.pages)))
    writer = PdfWriter()
    width, height = 297 * MM, 210 * MM
    for pair in order:
        sheet = writer.add_blank_page(width, height)
        for side, index in enumerate(pair):
            page = reader.pages[index]
            box = page.cropbox
            w, h = float(box.width), float(box.height)
            if (page.rotation or page.user_unit != 1 or not math.isclose(w/MM, 148, abs_tol=1.5)
                    or not math.isclose(h/MM, 210, abs_tol=1.5)):
                raise ValueError(f"第 {index+1} 页应为无旋转的 A5 竖版")
            scale = min(width/2/w, height/h)
            matrix = (Transformation().translate(-float(box.left), -float(box.bottom))
                      .scale(scale).translate(side*width/2+(width/2-w*scale)/2, (height-h*scale)/2))
            sheet.merge_transformed_page(page, matrix)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as output:
        writer.write(output)
    print(f"{len(order)//2} 张 A4，横向双面短边翻转。")
    for a, b in order:
        print(f"{a+1} | {b+1}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    try:
        impose(args.source, args.target)
    except ImportError:
        parser.error('请先运行 python -m pip install "pypdf>=6,<7"')
    except (OSError, ValueError) as error:
        parser.error(str(error))
