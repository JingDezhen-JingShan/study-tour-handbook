import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "study-tour-handbook"
sys.path.insert(0, str(SKILL / "scripts"))
import render
import booklet


class TestHandbook(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "新主题.json"
        self.plan = json.loads((SKILL / "assets/example.json").read_text(encoding="utf-8"))
        (self.path.parent / "vessels.svg").write_bytes((SKILL / "assets/vessels.svg").read_bytes())

    def generate(self):
        self.path.write_text(json.dumps(self.plan, ensure_ascii=False), encoding="utf-8")
        return render.build(self.path)

    def test_separate_answers_and_embed(self):
        page = self.plan["pages"][0]
        page["teacher"]["check"] = "仅老师可见"
        page["title"] = "<script>alert(0)</script>"
        output = self.generate()
        student, teacher = output["student.html"], output["teacher.html"]
        self.assertNotIn("仅老师可见", student)
        self.assertIn("仅老师可见", teacher)
        self.assertNotIn(page["title"], student)
        self.assertIn("data:image/svg+xml;base64,", student)
        self.assertEqual(student.count("<section "), 4)
        self.assertEqual(teacher.count("<article "), 4)

    def test_reorder(self):
        self.plan["pages"].reverse()
        self.plan["pages"][0]["teacher"]["minutes"] += 6
        result = self.generate()
        self.assertIn("33 分钟", result["teacher.html"])
        for document in result.values():
            indices = [document.index(x["title"]) for x in self.plan["pages"]]
            self.assertEqual(indices, sorted(indices))

    def test_invalid_inputs(self):
        for key, val in (("image", "../outside.jpg"), ("image", "absent.jpg"),
                         ("blocks", [{"type":"draw","label":"画","mm":0}]),
                         ("teacher", None)):
            with self.subTest(key=key, value=val):
                page = self.plan["pages"][0]
                previous = page[key]
                page[key] = val
                with self.assertRaisesRegex(ValueError, "第 1 页"):
                    self.generate()
                page[key] = previous

    def test_order(self):
        self.assertEqual(list(booklet.pairs(8)), [(7,0),(1,6),(5,2),(3,4)])
        for n in [0, 3, 6]:
            with self.assertRaises(ValueError):
                list(booklet.pairs(n))
        for n in [4, 8, 12, 32]:
            self.assertEqual(sorted(x for pair in booklet.pairs(n) for x in pair), list(range(n)))

    @unittest.skipUnless(importlib.util.find_spec("pypdf"), "需要 pypdf 6.x")
    def test_pdf(self):
        from pypdf import PdfReader
        samples = SKILL.parents[1] / "examples"
        dest = self.path.with_suffix(".pdf")
        booklet.impose(samples / "student.pdf", dest)
        pdf = PdfReader(dest)
        self.assertEqual(len(pdf.pages), 2)
        for page, ids in zip(pdf.pages, [(4,1),(2,3)]):
            self.assertAlmostEqual(float(page.mediabox.width)/booklet.MM, 297, places=2)
            text = page.extract_text()
            left, right = [self.plan["pages"][i-1]["title"] for i in ids]
            self.assertLess(text.index(left), text.index(right))
        with self.assertRaises(ValueError):
            booklet.impose(samples / "student.pdf", dest)
        with self.assertRaises(ValueError):
            booklet.impose(samples / "booklet.pdf", dest.with_name("bad.pdf"))
