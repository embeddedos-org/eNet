#!/usr/bin/env python3
"""Tests for ci/check_docs.py (stdlib unittest).

Run from the repo root: python3 -m unittest discover -s ci -p "test_*.py" -v
"""

import os
import sys
import tempfile
import textwrap
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_docs  # noqa: E402


class DocsCheckTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        with open(os.path.join(self.root, "other.md"), "w", encoding="utf-8") as fh:
            fh.write("# Other\n")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, text):
        path = os.path.join(self.root, "page.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(textwrap.dedent(text))
        return path

    def errors(self, text):
        path = self.write(text)
        return check_docs.check_h1(path, "page.md") + check_docs.check_links(path, "page.md")

    def test_valid_page_passes(self):
        self.assertEqual(self.errors("# Title\n\nSee [other](other.md).\n"), [])

    def test_second_h1_fails(self):
        errs = self.errors("# Title\n\n# Again\n")
        self.assertEqual(len(errs), 1)
        self.assertIn("found 2 (line 1, line 3)", errs[0])

    def test_dangling_link_fails(self):
        errs = self.errors("# Title\n\nSee [gone](gone.md).\n")
        self.assertEqual(len(errs), 1)
        self.assertIn("page.md:3: dangling relative link 'gone.md'", errs[0])

    def test_shell_comment_in_backtick_fence_is_not_an_h1(self):
        page = """\
            # Title

            ```bash
            # clone the repo
            git clone https://github.com/embeddedos-org/eNet.git
            ```
            """
        self.assertEqual(self.errors(page), [])

    def test_config_comment_in_tilde_fence_is_not_an_h1(self):
        page = """\
            # Title

            ~~~conf
            # listener for local clients only
            listener 1883 127.0.0.1
            ~~~
            """
        self.assertEqual(self.errors(page), [])

    def test_link_syntax_in_fence_is_not_checked(self):
        page = """\
            # Title

            ```markdown
            [Development](Development)
            ```
            """
        self.assertEqual(self.errors(page), [])

    def test_shorter_fence_does_not_close_a_longer_one(self):
        page = """\
            # Title

            ````markdown
            ```bash
            # still inside the outer fence
            ```
            ````

            # Real second H1
            """
        errs = self.errors(page)
        self.assertEqual(len(errs), 1)
        self.assertIn("found 2 (line 1, line 9)", errs[0])

    def test_problems_after_a_closed_fence_are_still_reported(self):
        page = """\
            # Title

            ```
            # comment
            ```

            See [gone](gone.md).
            """
        errs = self.errors(page)
        self.assertEqual(len(errs), 1)
        self.assertIn("page.md:7: dangling relative link 'gone.md'", errs[0])


if __name__ == "__main__":
    unittest.main()
