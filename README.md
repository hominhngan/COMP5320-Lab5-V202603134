# Lab 05 student starter: Tasks API

This repository contains intentionally defective code. **Do not submit the initial code as your solution.**

## Before class (environment prerequisites)

- Python 3.11, Git, working GitLab project, and an active GitLab runner.
- The instructor must provide a ready-to-use GitLab group/project or template, with CI enabled.
- If branch protection is part of assessment, the instructor must configure it; `.gitlab-ci.yml` alone does not protect merges.

## Setup

```bash
python3.11 -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
pytest -q
ruff check .
ruff format --check .
mypy src/ --strict
```

To run the API locally:

```bash
uvicorn tasks_api.app:app --app-dir src --reload
# browse http://127.0.0.1:8000/docs
```

## Required changes

1. Make `GET /tasks` paginate with page=1, size=50 by default.
2. Validate page>=1 and 1<=size<=100, returning HTTP 422 otherwise.
3. Return the correct list for page=3&size=50 (IDs 101-120) and [] for out-of-range pages.
4. Add **at least four meaningful test assertions** covering positive and invalid cases.
5. Pass Ruff, mypy --strict, and tests; do not mask failures.
6. Complete the three-stage GitLab CI pipeline with coverage>=80% and a medium+ Bandit security gate.
7. Open your own unmerged MR with What, Why and How to test. Complete REVIEW_RECORD.md, your own tagged review findings, and AI review comparison.
8. Analyze the fictional unsafe AI proposal in incident/. Do not apply it.

## GitLab evidence planning

To capture the initial red pipeline, push the unmodified starter to your own feature branch **before fixing code**; the branch pipeline is expected to fail. Then repair the code and CI configuration and push again to capture the green pipeline. Open the unmerged MR after the fixes. GitLab must be configured to run pipelines for branch pushes. Because stages run sequentially, lint failures can prevent test/security jobs from running in the initial pipeline.

To request an AI review without GitLab integration, run `git diff main...HEAD` after committing changes and provide that diff (not only the PR description) to the assistant. Review its findings and independently verify claims against tests/source. Do not share secrets or private credentials.

This individual lab does not allow self-approval; leave the MR unmerged for inspection.

## Reproducible installation for release 1.0

Run commands from this tasks-api directory. requirements-dev.txt loads
requirements-pinned.txt, which contains the exact direct and transitive versions
verified in QA. Keep both files together and commit them to GitLab. CI installs
the same pins and uses the recorded Python 3.11 container image digest.

For Windows, create the environment with `py -3.11 -m venv .venv` and activate
it with `.venv\Scripts\Activate.ps1` in PowerShell. Windows has not been
independently tested. On macOS/Linux, use `python3.11` as above.

For a prepared clone, capture the first red pipeline before repairs:

```bash
git switch -c lab05-pagination
git push -u origin lab05-pagination
```

Then complete your changes and push again. Save pipeline URLs, commit SHAs
and logs; the first failure can stop later CI stages from running. The
instructor must initialize the repository baseline and configure the runner
and target-branch protections before class. Submit an open, unmerged MR.
