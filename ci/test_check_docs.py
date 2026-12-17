#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py (stdlib only).

Run: python3 -m unittest discover -s ci -p 'test_*.py'
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class RootRelativeLinkTest(unittest.TestCase):
    """A link that starts with "/" is resolved from the repository root,
    which is how GitHub renders it."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        os.makedirs(os.path.join(self.root, "docs", "sub"))
        with open(os.path.join(self.root, "README.md"), "w", encoding="utf-8") as fh:
            fh.write("# Readme\n")
        with open(os.path.join(self.root, "docs", "guide.md"), "w", encoding="utf-8") as fh:
            fh.write("# Guide\n")
        self._saved_root = check_docs.REPO_ROOT
        check_docs.REPO_ROOT = self.root

    def tearDown(self):
        check_docs.REPO_ROOT = self._saved_root
        self._tmp.cleanup()

    def _links(self, text, rel=os.path.join("docs", "sub", "page.md")):
        path = os.path.join(self.root, rel)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return check_docs.check_links(path, rel)

    def test_root_relative_link_to_existing_file_passes(self):
        self.assertEqual(self._links("# Page\n\nSee [readme](/README.md).\n"), [])

    def test_root_relative_link_into_subfolder_passes(self):
        self.assertEqual(self._links("# Page\n\n[guide](/docs/guide.md#setup)\n"), [])

    def test_root_relative_extensionless_wiki_link_passes(self):
        self.assertEqual(self._links("# Page\n\n[guide](/docs/guide)\n"), [])

    def test_root_relative_link_to_missing_file_fails(self):
        errors = self._links("# Page\n\n[gone](/docs/missing.md)\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("/docs/missing.md", errors[0])

    def test_plain_relative_link_still_resolves_from_the_file(self):
        self.assertEqual(self._links("# Page\n\n[guide](../guide.md)\n"), [])
        self.assertEqual(len(self._links("# Page\n\n[guide](guide.md)\n")), 1)


class TestOutsideFences(unittest.TestCase):
    """Regression tests for _outside_fences."""

    @staticmethod
    def _outside(text):
        lines = text.splitlines()
        return list(check_docs._outside_fences(lines))

    def test_triple_backtick_fence_hides_content(self):
        text = "before\n```\nhidden\n```\nafter"
        result = self._outside(text)
        texts = [line for _, line in result]
        self.assertIn("before", texts)
        self.assertIn("after", texts)
        self.assertNotIn("hidden", texts)

    def test_four_backtick_fence_not_closed_by_three(self):
        text = "before\n````\n```\n# Not a heading\n````\nafter"
        result = self._outside(text)
        texts = [line for _, line in result]
        self.assertIn("before", texts)
        self.assertIn("after", texts)
        self.assertNotIn("```", texts)
        self.assertNotIn("# Not a heading", texts)


if __name__ == "__main__":
    unittest.main()
