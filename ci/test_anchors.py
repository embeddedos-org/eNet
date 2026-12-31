#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: links to headings (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class AnchorTest(unittest.TestCase):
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

    def anchors(self, text):
        path = self.write("docs/page.md", text)
        return check_docs.check_anchors(path, "docs/page.md")

    def test_existing_headings_pass(self):
        self.assertEqual(self.anchors("# Page\n\n[a](guide.md#set-up) [b](#page) [c](/docs/guide#guide)\n"), [])

    def test_missing_headings_fail(self):
        self.assertEqual(len(self.anchors("# Page\n\n[a](guide.md#gone) [b](#gone)\n")), 2)

    def test_slug_rules(self):
        text = ("# Page\n\n## 8.1 Matter clusters \u2014 `pinned` IDs\n\n## Twice\n\n## Twice\n\n"
                "<a id=\"own\"></a>\n\n"
                "[a](#81-matter-clusters--pinned-ids) [b](#twice-1) [c](#own)\n")
        self.assertEqual(self.anchors(text), [])

    def test_heading_inside_a_fence_is_no_target(self):
        self.assertEqual(len(self.anchors("# Page\n\n```\n# no\n```\n\n[a](#no)\n")), 1)


    def test_underlined_headings_count(self):
        self.write("docs/old.md", "Old style\n=========\n\nSecond part\n---\n")
        path = self.write("docs/page.md", "[a](old.md#old-style) [b](old.md#second-part) [c](old.md#third)\n")
        errors = check_docs.check_anchors(path, "docs/page.md")
        self.assertEqual(len(errors), 1)
        self.assertIn("#third", errors[0])

    def test_only_links_that_github_shows_count(self):
        path = self.write("docs/page.md", "`[a](#gone)` <!-- [b](#gone) --> [c](<guide.md#set%2Dup> \"Title\")\n")
        self.assertEqual(check_docs.check_anchors(path, "docs/page.md"), [])


if __name__ == "__main__":
    unittest.main()
