# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "mistune==3.2.1",
#     "beautifulsoup4==4.14.3",
# ]
# ///
"""Regression tests for the independent documentation website builder."""

import json
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup
from build import build


class DocumentationTests(unittest.TestCase):
    def test_build(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "nested").mkdir()
            (root / "LICENSE").write_text("License")
            (root / "README.md").write_text(
                "# Project\n\n"
                "[Guide](docs/nested/guide.md#detail-1)\n\n"
                "[License](LICENSE)\n\n"
                "[Missing](docs/missing.md)\n"
            )
            (docs / "nested/guide.md").write_text(
                "# Guide\n\n## Section\n\n#### Detail\n\n"
                "```markdown\n# Not a heading\n```\n\n"
                "### Detail\n\n"
                "[Home](../../README.md)\n\n"
                "$x_1^2$\n\n$$\n\\sum_i x_i\n$$\n\n"
                "```mermaid\ngraph TD\nA --> B\n```\n\n"
                "| a | b |\n|---|---|\n| 1 | 2 |\n"
            )
            output = root / "site"
            warnings = build(root, output, "test-sha")
            home = BeautifulSoup(
                (output / "index.html").read_text(), "html.parser",
            )
            guide = BeautifulSoup(
                (output / "docs/nested/guide.html").read_text(),
                "html.parser",
            )
            self.assertEqual(len(warnings), 1)
            self.assertIn("docs/missing.md", warnings[0])
            self.assertIsNotNone(home.select_one(
                'article a[href="docs/nested/guide.html#detail-1"]'
            ))
            self.assertTrue(home.select_one(
                'article a[href$="/blob/test-sha/LICENSE"]'
            ))
            self.assertTrue(guide.select_one(
                'article a[href="../../index.html"]'
            ))
            self.assertTrue(guide.select_one(
                'link[href="../../style.css"]'
            ))
            self.assertEqual(
                [
                    tag["id"]
                    for tag in guide.select(
                        "article h1, article h2, article h3, article h4"
                    )
                ],
                ["guide", "section", "detail", "detail-1"],
            )
            self.assertEqual(
                [tag.get_text() for tag in guide.select("nav .outline a")],
                ["Section", "Detail", "Detail"],
            )
            self.assertEqual(len(home.select("nav .outline a")), 0)
            self.assertEqual(len(guide.select("article .math")), 2)
            self.assertTrue(guide.select_one("code.language-mermaid"))
            self.assertTrue(guide.select_one("article table"))
            self.assertTrue((output / ".nojekyll").is_file())
            index = json.loads((output / "search.json").read_text())
            self.assertEqual(
                [doc["url"] for doc in index],
                ["index.html", "docs/nested/guide.html"],
            )
            self.assertIn("Not a heading", index[1]["text"])
            self.assertTrue(guide.select_one(
                'nav .outline .outline a[href="#detail"]'
            ))

            with self.assertRaisesRegex(ValueError, "must be empty"):
                build(root, output, "test-sha")


if __name__ == "__main__":
    unittest.main()
