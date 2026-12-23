#!/usr/bin/env python3
"""Minimal docs check for the eNet repo (docs-only).

Checks (stdlib only):
  1. Every docs/*.md has exactly one H1. The GitHub-wiki navigation file
     docs/wiki/_Sidebar.md is exempt (it is a link list, not a document).
  2. Every relative link in every doc resolves to an existing file in the
     repo. GitHub-wiki-style extensionless links (e.g. `[Home](Home)`)
     resolve to `<page>.md` next to the linking file. Links that start
     with "/" resolve from the repository root, as on GitHub. Absolute URLs
     (http/https/mailto/...) are skipped.
  3. A #fragment in a link to a Markdown file, or to the same file, names a
     heading (or an HTML id) that exists there.

Exits non-zero with clear messages when anything fails.
"""

import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(REPO_ROOT, "docs")
H1_EXEMPT = {os.path.join("docs", "wiki", "_Sidebar.md")}

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
ABS_URL_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
FENCE_RE = re.compile(r"^(`{3,}|~{3,})")

HEADING_RE = re.compile(r"^ {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")
HTML_ID_RE = re.compile(r"""<[a-zA-Z][^>]*\b(?:id|name)=["']([^"']+)["']""")


def doc_files():
    """All markdown docs: docs/**.md plus the root README.md."""
    found = []
    for dirpath, dirnames, filenames in os.walk(DOCS_DIR):
        dirnames.sort()
        for name in sorted(filenames):
            if name.endswith(".md"):
                found.append(os.path.join(dirpath, name))
    readme = os.path.join(REPO_ROOT, "README.md")
    if os.path.isfile(readme):
        found.append(readme)
    return found


def _outside_fences(lines):
    """Yield (line_number_1based, line) for lines not inside fenced code blocks."""
    fence = None  # the fence marker (``` or ~~~) when inside a block
    for n, line in enumerate(lines, 1):
        m = FENCE_RE.match(line)
        if m:
            if fence is None:
                fence = m.group(1)[0]  # remember whether ` or ~
                continue
            elif line.rstrip().startswith(fence):
                fence = None
                continue
        if fence is None:
            yield n, line


def _anchors(path):
    """The #fragments GitHub offers for a Markdown file."""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    anchors, seen = set(), {}
    for _, line in _outside_fences(lines):
        anchors.update(HTML_ID_RE.findall(line))
        heading = HEADING_RE.match(line)
        if not heading:
            continue
        text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading.group(1))
        slug = re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchors.add("%s-%d" % (slug, count) if count else slug)
    return anchors


def check_anchors(path, rel):
    """Every link to a heading of a Markdown file names one that exists."""
    errors = []
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for n, line in _outside_fences(lines):
        for match in LINK_RE.finditer(line):
            target, _, fragment = match.group(1).partition("#")
            if not fragment or ABS_URL_RE.match(target):
                continue
            base = REPO_ROOT if target.startswith("/") else os.path.dirname(path)
            linked = os.path.join(base, target.lstrip("/")) if target else path
            if not os.path.isfile(linked) and os.path.isfile(linked + ".md"):
                linked += ".md"
            if not linked.endswith(".md") or not os.path.isfile(linked):
                continue  # not Markdown, or already reported by check_links()
            if fragment not in _anchors(linked):
                errors.append(
                    "%s:%d: link '%s' names a heading that does not exist"
                    % (rel, n, match.group(1))
                )
    return errors


def check_h1(path, rel):
    errors = []
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    h1s = [n for n, line in _outside_fences(lines) if line.startswith("# ")]
    if rel in H1_EXEMPT:
        return errors
    if len(h1s) != 1:
        errors.append(
            "%s: expected exactly one H1, found %d (%s)"
            % (rel, len(h1s), ", ".join("line %d" % n for n in h1s) or "none")
        )
    return errors


def check_links(path, rel):
    errors = []
    base = os.path.dirname(path)
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for n, line in _outside_fences(lines):
        for match in LINK_RE.finditer(line):
            target = match.group(1).strip()
            if not target or ABS_URL_RE.match(target) or target.startswith("#"):
                continue
            target = target.split("#", 1)[0]  # strip anchor fragment
            if not target:
                continue
            if target.startswith("/"):
                # Root-relative: GitHub resolves it from the repository root.
                candidate = os.path.normpath(
                    os.path.join(REPO_ROOT, target.lstrip("/"))
                )
            else:
                candidate = os.path.normpath(os.path.join(base, target))
            resolved = candidate if os.path.isfile(candidate) else None
            if resolved is None and not os.path.splitext(candidate)[1]:
                # GitHub-wiki convention: extensionless page links mean <page>.md
                with_md = candidate + ".md"
                if os.path.isfile(with_md):
                    resolved = with_md
            if resolved is None:
                errors.append(
                    "%s:%d: dangling relative link '%s' (no such file)"
                    % (rel, n, match.group(1))
                )
    return errors


def main():
    files = doc_files()
    if not files:
        print("FAIL: no markdown docs found under docs/", file=sys.stderr)
        return 1
    errors = []
    for path in files:
        rel = os.path.relpath(path, REPO_ROOT)
        errors.extend(check_h1(path, rel))
        errors.extend(check_links(path, rel))
        errors.extend(check_anchors(path, rel))
    if errors:
        print("FAIL: docs check found %d problem(s):" % len(errors))
        for err in errors:
            print("  - %s" % err)
        return 1
    print("OK: %d docs checked, one H1 each, all relative links resolve" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
