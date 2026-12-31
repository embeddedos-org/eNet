#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: forms of H1 headings (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class H1FormTest(unittest.TestCase):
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

    def test_every_form_counts_as_an_h1(self):
        for second in ("Other\n=====", "  # Other", "#\tOther", "#"):
            self.assertEqual(len(self.check("# Page\n\n%s\n" % second)), 1, second)

    def test_underlined_title_is_a_valid_only_h1(self):
        self.assertEqual(self.check("Page\n====\n\nText.\n"), [])

    def test_other_lines_are_not_headings(self):
        self.assertEqual(self.check("# Page\n\n====\n\n#hashtag\n\n## Part\n"), [])



if __name__ == "__main__":
    unittest.main()
