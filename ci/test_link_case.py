#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: upper and lower case in links (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class LinkCaseTest(unittest.TestCase):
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

    def test_exact_spelling_is_required(self):
        path = os.path.join(self.root, "docs", "guide.md")
        self.assertTrue(check_docs._exact_case(path))
        self.assertFalse(check_docs._exact_case(os.path.join(self.root, "docs", "Guide.md")))
        self.assertFalse(check_docs._exact_case(os.path.join(self.root, "Docs", "guide.md")))

    def test_link_with_wrong_case_fails_on_every_system(self):
        self.assertEqual(len(self.check("# Page\n\n[a](Guide.md)\n")), 1)
        self.assertEqual(self.check("# Page\n\n[a](guide.md)\n"), [])



if __name__ == "__main__":
    unittest.main()
