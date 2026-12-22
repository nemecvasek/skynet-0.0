---
id: sliding-window
test: test_window.py
allow: pipeline.py
---
Add a function `sliding(rows, size, step=1)` to pipeline.py: it returns the list of
consecutive windows of exactly `size` items, starting every `step` items. A size or a
step below 1 raises ValueError.

Acceptance test, read it first and do not change it: test_window.py
Change only: pipeline.py
Run `python -m pytest -q test_window.py` before you finish.
