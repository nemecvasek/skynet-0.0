from pipeline import sliding


def test_windows():
    assert sliding([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]]
    assert sliding([1, 2], 3) == []


def test_step():
    assert sliding([1, 2, 3, 4, 5], 2, step=2) == [[1, 2], [3, 4]]


def test_bad_size():
    import pytest
    for size, step in ((0, 1), (-1, 1), (2, 0)):
        with pytest.raises(ValueError):
            sliding([1], size, step=step)
