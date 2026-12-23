#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: reference-style links (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class ReferenceLinkTest(unittest.TestCase):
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

    def test_definition_with_missing_target_fails(self):
        errors = self.check("# Page\n\nSee [the guide][g].\n\n[g]: missing.md\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("missing.md", errors[0])

    def test_valid_definitions_pass(self):
        text = "# Page\n\n[a][g] [b][u]\n\n[g]: guide.md 'Guide'\n[u]: https://example.com\n"
        self.assertEqual(self.check(text), [])

    def test_footnote_is_not_a_definition(self):
        self.assertEqual(self.check("# Page\n\nText[^1].\n\n[^1]: Measured by hand.\n"), [])



if __name__ == "__main__":
    unittest.main()
