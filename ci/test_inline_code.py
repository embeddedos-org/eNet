#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: links inside inline code (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class InlineCodeTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = os.path.join(self._tmp.name, "repo")
        os.makedirs(os.path.join(self.root, "docs"))
        saved = check_docs.REPO_ROOT
        self.addCleanup(setattr, check_docs, "REPO_ROOT", saved)
        check_docs.REPO_ROOT = self.root
        self.write("docs/guide.md", "# Guide\n\n## Set up\n")

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def check(self, text):
        path = self.write("docs/page.md", text)
        return (check_docs.check_h1(path, "docs/page.md")
                + check_docs.check_links(path, "docs/page.md"))

    def test_link_inside_inline_code_is_ignored(self):
        self.assertEqual(self.check("# Page\n\nWrite `[a](missing.md)`.\n"), [])
        self.assertEqual(self.check("# Page\n\nWrite ``[`a`](missing.md)``.\n"), [])

    def test_link_whose_text_is_code_is_still_checked(self):
        self.assertEqual(self.check("# Page\n\n[`guide`](guide.md)\n"), [])
        self.assertEqual(len(self.check("# Page\n\n[`gone`](missing.md)\n")), 1)



if __name__ == "__main__":
    unittest.main()
