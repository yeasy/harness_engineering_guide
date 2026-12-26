"""Check cross-page chapter and section links in the offline reader."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote

from tools.build_html_reader import localize_gitbook_links, process_file


ROOT = Path(__file__).resolve().parents[1]
PAGES = {"a.md": "p0", "sub/b.md": "p1"}
ANCHOR = "642-autodream-管道详解"


class ReaderLinkTests(unittest.TestCase):
    def test_links_keep_section_and_destination_page(self):
        source = f"[chapter](sub/b.md) [section](sub/b.md#{ANCHOR}) [external](https://example.org/b.md#h)"
        output = process_file(source, "", [], PAGES)
        self.assertIn("[chapter](#p1)", output)
        self.assertIn(f'[section](#{ANCHOR}){{data-page="p1"}}', output)
        self.assertIn("[external](https://example.org/b.md#h)", output)

    def test_gitbook_section_also_keeps_the_destination_page(self):
        source = f'<a href="https://yeasy.gitbook.io/book/sub/b#{ANCHOR}">section</a>'
        output = localize_gitbook_links(source, PAGES, "book")
        self.assertEqual(output, f'<a href="#{ANCHOR}" data-page="p1">section</a>')

    @unittest.skipUnless(shutil.which("pandoc"), "requires pandoc")
    def test_numeric_heading_matches_final_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sub").mkdir()
            (root / "SUMMARY.md").write_text("- [A](a.md)\n- [B](sub/b.md)\n", encoding="utf-8")
            (root / "a.md").write_text(f"# A\n\n[section](sub/b.md#{ANCHOR})\n", encoding="utf-8")
            (root / "sub/b.md").write_text("# B\n\n### 6.4.2 autoDream 管道详解\n", encoding="utf-8")
            html = root / "book.html"
            subprocess.run([sys.executable, str(ROOT / "tools/build_html_reader.py"),
                            "--book-dir", tmp, "--out", str(html), "--title", "A", "--svg-dir", tmp],
                           check=True, capture_output=True)
            output = unquote(html.read_text(encoding="utf-8"))
            link = re.search(r'<a [^>]+>section</a>', output).group()
            self.assertIn(f'href="#{ANCHOR}"', link)
            self.assertIn('data-page="p1"', link)
            self.assertIn(f'<h3 id="{ANCHOR}">', output)
