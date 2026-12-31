#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: links that leave the repository (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class OutsideRepoTest(unittest.TestCase):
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

    def test_link_to_an_existing_file_outside_the_repository_fails(self):
        self.write("../sibling/README.md", "# Sibling\n")
        errors = self.check("# Page\n\n[s](../../sibling/README.md)\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("outside the repository", errors[0])

    def test_link_to_the_parent_folder_inside_the_repository_passes(self):
        self.write("README.md", "# Readme\n")
        self.assertEqual(self.check("# Page\n\n[r](../README.md)\n"), [])



if __name__ == "__main__":
    unittest.main()
