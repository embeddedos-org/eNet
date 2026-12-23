#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: code fences that are never closed (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class UnclosedFenceTest(unittest.TestCase):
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

    def fences(self, text):
        return check_docs.check_fences(self.write("docs/page.md", text), "docs/page.md")

    def test_unclosed_fence_fails(self):
        self.assertEqual(len(self.fences("# Page\n\n```sh\nls\n\n[a](missing.md)\n")), 1)

    def test_closed_fences_pass(self):
        self.assertEqual(self.fences("# Page\n\n```sh\nls\n```\n\n~~~\nx\n~~~\n"), [])



if __name__ == "__main__":
    unittest.main()
