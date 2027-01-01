#!/usr/bin/env python3
"""Gate for docs/home-stack-version-pins.md (stdlib only).

The pins doc is a target contract, not a support claim. This test keeps
its machine-readable block, its prose, and its indexes in sync, and fails
on wording that presents Matter 1.7 (draft-only) as a supported target.

Run: python3 -m unittest discover -s ci -p 'test_*.py'
"""

import json
import os
import re
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINS_DOC = os.path.join(REPO_ROOT, "docs", "home-stack-version-pins.md")

EXPECTED = {
    "matter_spec": "1.6.1",
    "matter_sdk": "v1.6.1.0",
    "thread": "1.4",
    "matter_next": {"version": "1.7", "status": "draft-only", "claim": "none"},
    "certification_prerequisites_status": "UNVERIFIED-secondary",
}

# Wording that would turn the draft-only 1.7 note into a support claim.
# "no claim" / "draft-only" phrasing must not trip this.
FORBIDDEN = [
    re.compile(r"\b1\.7\b[^\n]{0,40}\bsupported\b", re.IGNORECASE),
    re.compile(r"\bsupports?\b[^\n]{0,40}\b1\.7\b", re.IGNORECASE),
    re.compile(r"\b1\.7\b[^\n]{0,20}\bis (?:the |our )?target\b", re.IGNORECASE),
    re.compile(r"\btargets?\b[^\n]{0,20}\b1\.7\b", re.IGNORECASE),
]


def read(rel):
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


class HomeStackPinsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = read(os.path.join("docs", "home-stack-version-pins.md"))

    def test_machine_readable_block_parses_and_matches_pins(self):
        blocks = re.findall(r"```json\n(.*?)```", self.doc, re.DOTALL)
        self.assertEqual(len(blocks), 1, "expected exactly one json block")
        self.assertEqual(json.loads(blocks[0]), EXPECTED)

    def test_prose_names_pinned_versions_and_flows(self):
        for needle in (
            "1.6.1", "v1.6.1.0", "Thread 1.4", "NFC commissioning",
            "Joint Fabric", "ePSKc", "DTLS", "operational dataset",
            "passcode is deleted", "UNVERIFIED",
        ):
            self.assertIn(needle, self.doc)

    def test_no_matter_1_7_support_claim(self):
        for pattern in FORBIDDEN:
            self.assertIsNone(pattern.search(self.doc), pattern.pattern)

    def test_indexed_in_readme_llms_and_llms_full(self):
        self.assertIn("docs/home-stack-version-pins.md", read("README.md"))
        self.assertIn("docs/home-stack-version-pins.md", read("llms.txt"))
        # llms-full.txt is a hand-maintained concatenation: the doc must
        # appear verbatim, so a pin bump cannot skip the sync.
        self.assertIn(self.doc, read("llms-full.txt"))


if __name__ == "__main__":
    unittest.main()
