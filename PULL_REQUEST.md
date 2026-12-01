## What
Fix pagination for `GET /tasks` (1-based pages, defaults `page=1`, `size=50`), reject invalid `page`/`size` with HTTP 422, add 15 edge-case tests, and complete the three-stage CI (lint + strict mypy, tests with coverage >= 80%, Bandit medium+ gate).
Files: `src/tasks_api/app.py`, `tests/test_tasks.py`, `.gitlab-ci.yml`, `.github/workflows/ci.yml` (GitHub mirror of the GitLab pipeline), plus the report files (`README.md`, `REVIEW_RECORD.md`, `evidence/`).

## Why
- `start = page * size` skipped a whole page: `GET /tasks` returned IDs 51-100 instead of 1-50, so the first 50 tasks were unreachable on page 1.
- `select_page` returned `None` for `page < 1` although it is typed `-> list[Task]`; mypy `--strict` rejects it and at runtime `GET /tasks?page=0` crashed with HTTP 500 (`ResponseValidationError`) instead of a client error.
- `page`/`size` had no bounds, so `size=101` (or larger) was accepted.
- The starter CI never ran mypy, never enforced coverage and had no security stage, so a green pipeline proved little.

## How to test
```bash
python -m pip install -r requirements-dev.txt
ruff check . && ruff format --check . && mypy src/ --strict
pytest -q --cov=src --cov-fail-under=80      # 15 passed, coverage 100%
bandit -r src/ -ll                            # no medium/high issues
uvicorn tasks_api.app:app --app-dir src
```
| Request | Expected |
|---|---|
| `/tasks` | 200, IDs 1-50 |
| `/tasks?page=1&size=20` | 200, IDs 1-20 |
| `/tasks?page=2&size=20` | 200, IDs 21-40 |
| `/tasks?page=3&size=50` | 200, IDs 101-120 |
| `/tasks?page=4&size=50` | 200, `[]` |
| `/tasks?page=0`, `?size=0`, `?size=101` | 422 |

## Evidence
- Initial failed pipeline (unmodified starter, commit `5226399`): https://github.com/hominhngan/COMP5320-Lab5-V202603134/actions/runs/46621913601
- Final passing pipeline (commit `09858de`): https://github.com/hominhngan/COMP5320-Lab5-V202603134/actions/runs/46622078595
- Local logs: `evidence/local_initial_checks.txt`, `evidence/local_final_checks.txt`
- Self-review, AI review comparison and unsafe-agent analysis: `REVIEW_RECORD.md`

Self-review only; please do not treat this as approved. This PR is intentionally left open and unmerged.
