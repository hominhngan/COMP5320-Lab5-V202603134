# COMP5320 Lab 05 Report: Can You Trust a Green Pipeline?

**Student:** Ho Minh Ngan · **Student ID:** V202603134 · **GitHub:** [hominhngan](https://github.com/hominhngan)
**Course:** COMP5320 Advanced Software Engineering, Chapter 5 (Automated Code Review, Quality & CI/CD)
**Submission date:** 1 December 2026

Dear Professor,

This repository is my individual submission for Lab 05. Below I report what was wrong in the starter Tasks API, how I repaired it, how the quality gates are enforced in CI, and where to find the review evidence. All commits were made by me under the single account `hominhngan`.

## 1. Submission at a glance

| Item | Where |
|---|---|
| Open, unmerged pull request (the GitHub equivalent of a GitLab MR) | https://github.com/hominhngan/COMP5320-Lab5-V202603134/pull/1 |
| Initial **red** pipeline (unmodified starter code) | https://github.com/hominhngan/COMP5320-Lab5-V202603134/actions/runs/46621913601 · commit `5226399` |
| Final **green** pipeline (after the fix) | https://github.com/hominhngan/COMP5320-Lab5-V202603134/actions/runs/46622078595 · commit `09858de` |
| Self-review (8 categories), my tagged findings, AI review comparison, unsafe-agent analysis, reflection | [`REVIEW_RECORD.md`](REVIEW_RECORD.md) |
| PR description (What / Why / How to test / Evidence) | [`PULL_REQUEST.md`](PULL_REQUEST.md) |
| Local check logs, before and after | [`evidence/local_initial_checks.txt`](evidence/local_initial_checks.txt), [`evidence/local_final_checks.txt`](evidence/local_final_checks.txt) |
| Original lab instructions from the starter | [`docs/LAB_INSTRUCTIONS.md`](docs/LAB_INSTRUCTIONS.md) |

**A note on the platform.** The handout assumes GitLab. I hosted the project on GitHub, so I mapped each GitLab concept to its GitHub counterpart and kept the gates identical:

| GitLab (handout) | This repository |
|---|---|
| `.gitlab-ci.yml` with lint / test / security stages | Completed `.gitlab-ci.yml` **and** an equivalent `.github/workflows/ci.yml` that actually runs. Both use the same pinned `python:3.11-slim@sha256:7032…` image, the same `requirements-pinned.txt` and the same commands; jobs run in sequence (`needs:`) |
| Merge request | Pull request from `lab05-pagination` into `main`, left **open and unmerged** |
| Branch pipeline | GitHub Actions run on every push to the feature branch |

## 2. Workflow I followed

1. Imported the starter unchanged as the baseline on `main`.
2. Created the feature branch `lab05-pagination`, added a CI workflow that mirrors the *incomplete* starter pipeline, and pushed **before fixing anything**. The run failed as expected (red evidence).
3. Repaired the code, added tests, completed the CI gates, ran everything locally, then pushed again (green evidence).
4. Opened the pull request, completed the self-review, requested an AI review of the real diff and verified its findings.
5. Analysed the unsafe AI proposal in `incident/` without applying it.

## 3. Defects found in the starter

| # | Location (starter) | Defect | Observed evidence |
|---|---|---|---|
| 1 | `app.py:18` | `start = page * size` is off by one page | `GET /tasks` returned IDs 51-100; `page=2&size=20` returned 41-60 |
| 2 | `app.py:17` | `return None` from a function declared `-> list[Task]` | mypy `--strict`: *Incompatible return value type (got "None", expected "list[Task]")* |
| 3 | `app.py:23` | No `Query` bounds on `page`/`size` | `GET /tasks?page=0` raised `ResponseValidationError` (HTTP 500) instead of 422; `size=101` was accepted |
| 4 | `app.py:3` | Unused, deprecated `from typing import List` | Ruff F401 and UP035; this alone fails the first CI stage |
| 5 | `.gitlab-ci.yml` | No mypy step, no coverage threshold, no security stage | Pipeline could be green while types, coverage and security were never checked |

Initial local result: **3 of 3 tests failed**, Ruff **2 errors**, mypy **1 error** (full log in `evidence/local_initial_checks.txt`).

## 4. What I changed

**`src/tasks_api/app.py`**
- Correct 1-based offset: `start = (page - 1) * size`.
- `page: Annotated[int, Query(ge=1)]` and `size: Annotated[int, Query(ge=1, le=100)]`, defaults `page=1`, `size=50`, so invalid values return **HTTP 422**.
- `select_page` raises `ValueError` for invalid arguments instead of returning `None`, which makes the `list[Task]` type honest without any `# type: ignore`.
- Named constants (`DEFAULT_PAGE`, `DEFAULT_SIZE`, `MAX_SIZE`) and docstrings.

**`tests/test_tasks.py`**: 15 test cases (well above the required four assertions), none skipped:

| Request | Expected | Test |
|---|---|---|
| `GET /tasks` | IDs 1-50 | `test_default_page_returns_first_50` |
| `?page=1&size=20` | IDs 1-20 | `test_first_page_with_size_20_returns_1_to_20` |
| `?page=2&size=20` | IDs 21-40 | `test_second_page_returns_21_to_40` |
| `?page=3&size=50` | IDs 101-120 | `test_last_partial_page_returns_101_to_120` |
| `?page=4&size=50` | `[]` | `test_out_of_range_page_returns_empty_list` |
| `?size=100` | IDs 1-100 (upper boundary allowed) | `test_max_size_boundary_is_accepted` |
| `?page=0` | 422 | `test_page_zero_rejected` |
| `page=-1`, `size=0`, `size=101`, `page=abc`, `size=1.5` | 422 | `test_invalid_query_rejected` (5 cases) |
| `select_page(..., 0, 10)` / `(..., 1, 0)` | `ValueError` | `test_select_page_rejects_invalid_arguments` |

**CI (`.gitlab-ci.yml` and `.github/workflows/ci.yml`)**

| Stage | Commands | Fails the pipeline when |
|---|---|---|
| lint | `ruff check .` · `ruff format --check .` · `mypy src/ --strict` | any lint, format or type error |
| test | `pytest -q --cov=src --cov-report=term-missing --cov-fail-under=80` | any test fails or coverage < 80% |
| security | `bandit -r src/ -ll` | any medium- or high-severity finding |

No job uses `allow_failure` / `continue-on-error`, no test is skipped and no threshold was lowered. I also confirmed the security gate is real: a throw-away file calling `pickle.loads` made `bandit -ll` exit with code 1.

## 5. Results

| Check | Starter | Final |
|---|---|---|
| `ruff check .` | ❌ 2 errors | ✅ pass |
| `ruff format --check .` | ✅ pass | ✅ pass |
| `mypy src/ --strict` | ❌ 1 error | ✅ no issues in 3 files |
| `pytest` | ❌ 3 failed | ✅ 15 passed |
| Coverage | not enforced | ✅ **100%** (gate 80%) |
| `bandit -r src/ -ll` | not in CI | ✅ no medium/high issues |
| CI run | ❌ https://github.com/hominhngan/COMP5320-Lab5-V202603134/actions/runs/46621913601 | ✅ https://github.com/hominhngan/COMP5320-Lab5-V202603134/actions/runs/46622078595 |

## 6. Review and the unsafe-agent incident

Details are in [`REVIEW_RECORD.md`](REVIEW_RECORD.md). In short:
- **Self-review:** all eight checklist categories pass, each with a file/test/log reference. My own findings: one `[must]` (off-by-one page, `None` return, missing bounds), one `[question]` (should past-the-end pages return `[]` or 404, and should we expose a total count?) and one `[nit]` (unused import).
- **AI review:** I gave the real `git diff main...HEAD` and the provided prompt to Claude Code (Claude Opus 5.5). I agreed with its total-count question and disagreed, with evidence, that the `ValueError` guard is redundant.
- **Unsafe agent:** skipping the `page=0` test, lowering coverage to 60% and adding a blanket `# type: ignore` would all turn CI green while shipping the 500 error. I did not apply the patch; the record explains the correct fix and a preventive control for each.

## 7. How to reproduce

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1   |   macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
ruff check . && ruff format --check .
mypy src/ --strict
pytest -q --cov=src --cov-report=term-missing --cov-fail-under=80
bandit -r src/ -ll
uvicorn tasks_api.app:app --app-dir src     # then open http://127.0.0.1:8000/tasks?page=3&size=50
```

## 8. Limitations

- The pipeline runs on GitHub Actions rather than a GitLab runner; `.gitlab-ci.yml` is completed with the same gates but was not executed on GitLab.
- Branch protection on `main` is a repository setting, not something CI enforces; the pull request is intentionally left unmerged and I did not approve my own change, because self-review is not independent approval.
- Local checks ran on Windows with Python 3.11.9; CI runs on the pinned Linux image.

Thank you for reviewing my work.

Respectfully,
Ho Minh Ngan (V202603134)
