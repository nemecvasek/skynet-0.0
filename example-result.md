# The result of the card

Run on 2026-12-15 in a sandbox repository. Paths and the card's internal name are
shortened, the rest is as the runner printed it.

```
BASE RED: ImportError: cannot import name 'sliding' from 'pipeline'
VERDICT PASS role=worker-free-ember 26s churn=+6-0 cost=0.0000 mutation=KILLED:3 turns=8
```

What the lines mean:

- `BASE RED`: before the work the test failed, and for the right reason (the function
  did not exist).
- `VERDICT PASS`: suite and linter were green, with the test put back to its state at
  base.
- `churn=+6-0`: six lines added, none removed.
- `mutation=KILLED:3`: three corrupted versions of the new code were tried and the
  tests refused all three.

The diff the lead model read:

```diff
--- a/pipeline.py
+++ b/pipeline.py
@@ -36,3 +36,9 @@ def run(rows, timeout=None):
 
 def report(result):
     return f"{result['count']} rows, checksum {result['checksum']}"
+
+
+def sliding(rows, size, step=1):
+    if size < 1 or step < 1:
+        raise ValueError("size and step must be positive")
+    return [list(rows[i : i + size]) for i in range(0, len(rows) - size + 1, step)]
```

What the test does not see. When this page was reviewed, another model found two wrong
versions of the function that would pass all three tests. One accepts a negative `step`
(only `step=0` is tested), the other treats `size=1` as 2 (no test uses size 1). Three
corrupted versions caught out of three means that the tests judge the answer, it does
not mean that they judge all of it. This is why somebody still reads the diff.

`example/card.md` is the original card with small changes. The header fields that only
the private runner reads are gone, the test and file lines, which the runner adds to every brief, are
written out, and the worker is told to run pytest instead of a private test script. In
`example/pipeline.py` only the description at the top is new.
