#!/usr/bin/env python3
"""Unit tests for ci/check_docs.py: llms.txt and llms-full.txt (stdlib only)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class LlmsFilesTest(unittest.TestCase):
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

    def run_check(self, copy):
        self.write("llms.txt", "# eNet\n\n- [Guide](docs/guide.md)\n")
        self.write("llms-full.txt", "# Full\n\n# === docs/guide.md ===\n\n" + copy)
        return check_docs.check_llms_files()

    def test_exact_copy_passes(self):
        self.assertEqual(self.run_check("# Guide\n\n## Set up\n"), [])

    def test_stale_copy_fails(self):
        errors = self.run_check("# Guide\n\n## Old\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("docs/guide.md", errors[0])

    def test_dangling_link_in_llms_txt_fails(self):
        self.write("llms.txt", "# eNet\n\n- [Gone](docs/gone.md)\n")
        self.write("llms-full.txt", "# Full\n")
        self.assertEqual(len(check_docs.check_llms_files()), 1)



if __name__ == "__main__":
    unittest.main()
