#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: the list of design notes in the README (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class ReadmeIndexTest(unittest.TestCase):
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

    def test_unlisted_note_fails(self):
        self.write("README.md", "# Readme\n")
        errors = check_docs.check_readme_index()
        self.assertEqual(errors, ["README.md: docs/guide.md is not listed"])

    def test_listed_notes_pass(self):
        self.write("README.md", "# Readme\n\n- [Guide](docs/guide.md)\n")
        self.write("docs/wiki/Home.md", "# Home\n")
        self.assertEqual(check_docs.check_readme_index(), [])



if __name__ == "__main__":
    unittest.main()
