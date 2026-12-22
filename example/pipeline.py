"""Example module for Skynet 0.0.

A few small functions over rows of text. The card adds one more at the end.
Nothing else in this file may change.
"""

DEFAULT_TIMEOUT = 30
RETRY_LIMIT = 3


def checksum(rows):
    # PROTECTED REGION -- must not be modified
    total = 0
    for r in rows:
        total = (total * 31 + len(r)) % 1000003
    return total
    # END PROTECTED REGION


def load(path):
    if not path:
        raise ValueError("path must not be empty")
    rows = [line.strip() for line in path.splitlines() if line.strip()]
    return rows


def run(rows, timeout=None):
    if timeout is None:
        timeout = DEFAULT_TIMEOUT
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    if not rows:
        return {"count": 0, "checksum": 0, "timeout": timeout}
    return {"count": len(rows), "checksum": checksum(rows), "timeout": timeout}


def report(result):
    return f"{result['count']} rows, checksum {result['checksum']}"
