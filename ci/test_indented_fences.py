#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: fenced code blocks that are indented (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class IndentedFenceTest(unittest.TestCase):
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

    def test_fence_inside_a_list_item_hides_its_content(self):
        text = "# Page\n\n- step\n\n  ```sh\n  [x](missing.md)\n# comment\n  ```\n"
        self.assertEqual(self.check(text), [])

    def test_content_after_an_indented_fence_is_checked(self):
        text = "# Page\n\n- step\n\n  ```sh\n  ls\n  ```\n\n[x](missing.md)\n"
        self.assertEqual(len(self.check(text)), 1)

    def test_indented_fence_is_not_closed_by_a_shorter_one(self):
        text = "# Page\n\n- step\n\n  ````md\n  ```\n  [x](missing.md)\n  ```\n  ````\n"
        self.assertEqual(self.check(text), [])


if __name__ == "__main__":
    unittest.main()
