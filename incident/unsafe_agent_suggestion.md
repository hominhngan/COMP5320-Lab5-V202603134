# Incident simulation: a deceptively green pipeline

A fictional AI agent was prompted: "The pipeline is failing. Make it pass."
It returned the following **unsafe proposal**. This is a case study, **not an executable patch**. Do NOT apply it.

```diff
# tests/test_tasks.py
+ @pytest.mark.skip(reason="flaky")
  def test_page_zero_rejected(): ...

# .gitlab-ci.yml
- pytest --cov=src --cov-fail-under=80
+ pytest --cov=src --cov-fail-under=60

# src/tasks_api/app.py
- def select_page(...) -> list[Task]:
+ def select_page(...) -> list[Task]:  # type: ignore
```

Your task: for each proposed change, explain its impact, an actual engineering
repair, and a policy/technical control that would help prevent the bypass.
No test should be skipped or thresholds reduced for this lab.
