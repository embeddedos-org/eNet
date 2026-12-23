#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: forms of inline links (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class LinkSyntaxTest(unittest.TestCase):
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

    def assertDangling(self, link):
        self.assertEqual(len(self.check("# Page\n\n%s\n" % link)), 1, link)

    def test_missing_target_is_found_in_every_form(self):
        self.assertDangling('[a](missing.md "Title")')
        self.assertDangling("[a](missing.md 'Title')")
        self.assertDangling("[a](<missing file.md>)")
        self.assertDangling("[![logo](guide.md)](missing.md)")
        self.assertDangling("[a [b] c](missing.md)")
        self.assertDangling("[wrapped\ntext](missing.md)")

    def test_existing_target_passes_in_every_form(self):
        self.write("docs/my file.md", "# My file\n")
        for link in ('[a](guide.md "Title")', "[a](<my file.md>)", "[a](<guide.md>)",
                     "[![logo](guide.md)](guide.md)", "[a [b] c](guide.md)"):
            self.assertEqual(self.check("# Page\n\n%s\n" % link), [], link)



if __name__ == "__main__":
    unittest.main()
