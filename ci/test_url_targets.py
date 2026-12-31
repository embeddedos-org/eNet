#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: percent-encoded targets and queries (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class UrlTargetTest(unittest.TestCase):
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

    def test_percent_encoded_target_resolves(self):
        self.write("docs/my file.md", "# My file\n")
        self.assertEqual(self.check("# Page\n\n[a](my%20file.md)\n"), [])

    def test_query_is_not_part_of_the_file_name(self):
        self.assertEqual(self.check("# Page\n\n[a](guide.md?plain=1#L3)\n"), [])

    def test_missing_target_is_still_reported(self):
        self.assertEqual(len(self.check("# Page\n\n[a](my%20file.md?plain=1)\n")), 1)



if __name__ == "__main__":
    unittest.main()
