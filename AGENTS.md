# AGENTS.md — eNet

Networking subsystem placeholder for the EmbeddedOS platform (link technologies, protocols, discovery). Status: **Planned — no implementation in this repository yet**. Working code lives in [`eos`](https://github.com/embeddedos-org/eos) at `net/`.

## Repo contents

- `README.md` — project overview, scope, and code-location pointers (authoritative).
- `docs/` — design notes, plans, audits and studies (protocol hardening, bridge evaluations, home-systems and eHub-Pro work). `docs/wiki/` is the wiki mirror (see Contributions).
- `llms.txt` (docs index for LLM tools) and `llms-full.txt` (hand-maintained concatenation of the source docs it lists; update it in the same commit as a source doc).
- `ci/check_docs.py` — the docs check that CI runs (see below).
- `ci/test_check_docs.py` — standard-library unit tests for the docs check (see below).
- `.github/workflows/ci.yml` (docs check on pushes to `master` and on pull requests to `master` once they have an approving review, plus the workflow guard on every push and pull request), `.github/workflows/pr-policy.yml` (org linked-issue policy on pull requests), and `.github/CODEOWNERS`. The pull request template is inherited from `embeddedos-org/.github`.
- `LICENSE` — MIT.
- `.gitignore` — build/dist/object/lib/Python/venv/OS ignores.
- No root `CONTRIBUTING.md`, no `SECURITY.md`, no build/dependency manifest (`package.json`, `pyproject.toml`, `CMakeLists.txt`, `Makefile`, `pom.xml`, `Cargo.toml`, `go.mod`), no source code, no tests directory (the only tests are the docs check's unit tests in `ci/`). Re-check with `git ls-files` before relying on this list.

## Build / Test / Lint

There is no build. CI runs the docs check and its unit tests (`.github/workflows/ci.yml`, job "Docs check"):

```sh
python3 ci/check_docs.py
```

It needs only the Python standard library. It checks that every Markdown file under `docs/` and the root `README.md` has exactly one H1 (`docs/wiki/_Sidebar.md` is exempt) and that every relative link in them resolves (a link that starts with `/` resolves from the repository root, as on GitHub). It also checks that the links in `llms.txt` resolve and that `llms-full.txt` holds an exact copy of every doc listed there. It does not check this file. The docs check has unit tests, which CI runs in the same job; run them after changing `ci/check_docs.py`:

```sh
python3 -m unittest discover -s ci -p 'test_*.py'
```

They also need only the standard library. Do not invent other commands (no `make`, `cmake`, `npm`, `pytest`, etc.). Work on eNet behavior happens in `eos/net/` until the split condition (README "When code moves here") is met.

## Contributions

- No root contributing guide exists. Before proposing a change, read `README.md` (especially scope and "When code moves here"), keep changes scoped, and follow current automation/review requirements.
- Wiki mirror (navigation layer only, not authoritative): `docs/wiki/` (copies of Home, Getting-Started, Development, Security, FAQ, _Sidebar).
- Do not add GitHub Actions workflow files. This repository may only have the workflow files listed in governance/workflows.json in embeddedos-org/.github (ci.yml, pr-policy.yml, codeql.yml, scorecard.yml, scheduled.yml, release.yml, docs.yml). Add a job to one of those files; CI's workflow-guard job fails on any other file.

## Security

- No root `SECURITY.md` exists. Do not disclose suspected vulnerabilities in public issues. Use GitHub's private security advisory workflow when available, or a private maintainer channel. See `docs/wiki/Security.md`.
