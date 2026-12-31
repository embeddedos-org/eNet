#!/usr/bin/env python3
"""Minimal docs check for the eNet repo (docs-only).

Checks (stdlib only):
  1. Every docs/*.md has exactly one H1. The GitHub-wiki navigation file
     docs/wiki/_Sidebar.md is exempt (it is a link list, not a document).
  2. Every relative link in every doc resolves to an existing file or folder
     in the repo. GitHub-wiki-style extensionless links (e.g. `[Home](Home)`)
     resolve to `<page>.md` next to the linking file. Links that start
     with "/" resolve from the repository root, as on GitHub. Absolute URLs
     (http/https/mailto/...) are skipped.
  3. The README lists every design note directly under docs/.
  4. Every fenced code block is closed. An open one would hide the rest of
     the file from the other checks.
  5. A #fragment in a link to a Markdown file, or to the same file, names a
     heading (or an HTML id) that exists there.
  6. Links in llms.txt resolve, and llms-full.txt holds an exact copy of every
     doc that llms.txt lists.

Exits non-zero with clear messages when anything fails.
"""

import os
import re
import sys
from urllib.parse import unquote

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(REPO_ROOT, "docs")
H1_EXEMPT = {os.path.join("docs", "wiki", "_Sidebar.md")}

# Matches from the "](" on, so that link text with brackets, with an image or
# wrapped from the line before does not hide the destination. A destination
# may be in <angle brackets> and may be followed by a "title".
LINK_RE = re.compile(
    r"""\]\(\s*(<[^<>]*>|[^)\s<>]+)(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)"""
)
HTML_LINK_RE = re.compile(
    r"""<(?:a|img)\b[^>]*?\s(?:href|src)=["']([^"'\s]+)["']""", re.IGNORECASE
)
# [label]: target -- but not a footnote, [^1]: text
REF_DEF_RE = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*<?([^\s>]+)")
ABS_URL_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")  # indented: fences in lists
CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")

H1_RE = re.compile(r"^ {0,3}#(?:[ \t]|$)")
SETEXT_H1_RE = re.compile(r"^ {0,3}=+[ \t]*$")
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
    fence = None  # the full opening fence marker when inside a block
    for n, line in enumerate(lines, 1):
        m = FENCE_RE.match(line)
        if m:
            if fence is None:
                fence = m.group(1)  # remember full marker, e.g. "````"
                continue
            else:
                stripped = line.strip()
                # Closing fence: same character, at least as long, nothing else
                if (stripped[0] == fence[0]
                        and len(stripped) >= len(fence)
                        and stripped == stripped[0] * len(stripped)):
                    fence = None
                    continue
        if fence is None:
            yield n, line


def _visible_lines(lines):
    """_outside_fences() without HTML comments, which GitHub does not render."""
    in_comment = False
    for n, line in _outside_fences(lines):
        shown = ""
        while line:
            if in_comment:
                _, end, line = line.partition("-->")
                in_comment = not end
                continue
            before, start, rest = line.partition("<!--")
            if start and before.count("`") % 2:
                # "<!--" quoted in inline code does not open a comment
                shown, line = shown + before + start, rest
                continue
            shown, line, in_comment = shown + before, rest, bool(start)
        yield n, shown


def _without_code_spans(line):
    """Blank out inline code: a link written inside it is sample text."""
    return CODE_SPAN_RE.sub(lambda m: " " * len(m.group(0)), line)


def _link_matches(line):
    """Matches for inline and HTML links and for a reference definition."""
    yield from LINK_RE.finditer(line)
    yield from HTML_LINK_RE.finditer(line)
    definition = REF_DEF_RE.match(line)
    if definition:
        yield definition


def _exact_case(path):
    """True if every part of an existing path is spelled as it is on disk."""
    parts = os.path.relpath(path, REPO_ROOT).split(os.sep)
    folder = REPO_ROOT
    for part in parts:
        if part not in (os.curdir, os.pardir) and part not in os.listdir(folder):
            return False
        folder = os.path.join(folder, part)
    return True


def _h1_lines(lines):
    """Line numbers of the H1 headings, in "# Title" and in underlined form."""
    found = []
    previous = (0, "")
    for n, line in _visible_lines(lines):
        if H1_RE.match(line):
            found.append(n)
        elif SETEXT_H1_RE.match(line) and previous[0] == n - 1:
            text = previous[1].strip()
            if text and not text.startswith(("#", ">", "|", "=")):
                found.append(n - 1)
        previous = (n, line)
    return found


def check_h1(path, rel):
    errors = []
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    h1s = _h1_lines(lines)
    if rel in H1_EXEMPT:
        return errors
    if len(h1s) != 1:
        errors.append(
            "%s: expected exactly one H1, found %d (%s)"
            % (rel, len(h1s), ", ".join("line %d" % n for n in h1s) or "none")
        )
    return errors


def check_fences(path, rel):
    """A code fence that is never closed hides the rest of the file."""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    end = len(lines) + 1  # an added last line, visible only outside a fence
    if any(n == end for n, _ in _outside_fences(lines + [""])):
        return []
    return ["%s: a code fence is opened but never closed" % rel]


def check_links(path, rel):
    errors = []
    base = os.path.dirname(path)
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for n, line in _visible_lines(lines):
        for match in _link_matches(_without_code_spans(line)):
            target = match.group(1).strip("<>").strip()
            if not target or ABS_URL_RE.match(target) or target.startswith("#"):
                continue
            # A link is a URL: drop the fragment and query, decode %20 and the like
            target = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
            if not target:
                continue
            if target.startswith("/"):
                # Root-relative: GitHub resolves it from the repository root.
                candidate = os.path.normpath(
                    os.path.join(REPO_ROOT, target.lstrip("/"))
                )
            else:
                candidate = os.path.normpath(os.path.join(base, target))
            if os.path.relpath(candidate, REPO_ROOT).split(os.sep)[0] == os.pardir:
                errors.append(
                    "%s:%d: link '%s' points outside the repository"
                    % (rel, n, match.group(1))
                )
                continue
            resolved = candidate if os.path.exists(candidate) else None
            if resolved is None and not os.path.splitext(candidate)[1]:
                # GitHub-wiki convention: extensionless page links mean <page>.md
                with_md = candidate + ".md"
                if os.path.isfile(with_md):
                    resolved = with_md
            if resolved is not None and not _exact_case(resolved):
                errors.append(
                    "%s:%d: link '%s' differs from the file name in upper/lower case"
                    % (rel, n, match.group(1))
                )
                continue
            if resolved is None:
                errors.append(
                    "%s:%d: dangling relative link '%s' (no such file or folder)"
                    % (rel, n, match.group(1))
                )
    return errors


def _anchors(path):
    """The #fragments GitHub offers for a Markdown file."""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    anchors, seen, previous = set(), {}, ""
    for _, line in _visible_lines(lines):
        anchors.update(HTML_ID_RE.findall(line))
        heading = HEADING_RE.match(line)
        # An underlined heading is named by the line before
        title = heading.group(1) if heading else previous
        if heading or (previous.strip() and SETEXT_H1_RE.match(line.replace("-", "="))):
            text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", title.strip())
            slug = re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            anchors.add("%s-%d" % (slug, count) if count else slug)
        previous = line
    return anchors


def check_anchors(path, rel):
    """Every link to a heading of a Markdown file names one that exists."""
    errors = []
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for n, line in _visible_lines(lines):
        for match in _link_matches(_without_code_spans(line)):
            target, _, fragment = match.group(1).strip("<>").strip().partition("#")
            if not fragment or ABS_URL_RE.match(target):
                continue
            target, fragment = unquote(target.partition("?")[0]), unquote(fragment)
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


def check_readme_index():
    """Every design note directly under docs/ is linked from the README."""
    with open(os.path.join(REPO_ROOT, "README.md"), encoding="utf-8") as fh:
        linked = {m.group(1).strip("<>").split("#")[0] for m in LINK_RE.finditer(fh.read())}
    return [
        "README.md: docs/%s is not listed" % name
        for name in sorted(os.listdir(os.path.join(REPO_ROOT, "docs")))
        if name.endswith(".md") and "docs/" + name not in linked
    ]


def check_llms_files():
    """llms.txt links resolve, and llms-full.txt has the listed docs verbatim."""
    index = os.path.join(REPO_ROOT, "llms.txt")
    errors = check_links(index, "llms.txt")
    with open(index, encoding="utf-8") as fh:
        docs = [m.group(1).strip("<>") for m in LINK_RE.finditer(fh.read())]
    with open(os.path.join(REPO_ROOT, "llms-full.txt"), encoding="utf-8") as fh:
        full = fh.read()
    for doc in docs:
        path = os.path.join(REPO_ROOT, doc)
        if not doc.startswith("docs/") or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as fh:
            block = "# === %s ===\n\n%s\n" % (doc, fh.read().strip())
        if block not in full:
            errors.append("llms-full.txt: the copy of %s is missing or out of date" % doc)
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
        errors.extend(check_fences(path, rel))
        errors.extend(check_links(path, rel))
        errors.extend(check_anchors(path, rel))
    errors.extend(check_readme_index())
    errors.extend(check_llms_files())
    if errors:
        print("FAIL: docs check found %d problem(s):" % len(errors))
        for err in errors:
            print("  - %s" % err)
        return 1
    print("OK: %d docs checked, one H1 each, all relative links resolve" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
