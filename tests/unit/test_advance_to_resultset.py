"""Unit tests for reader.advance_to_resultset (multi-statement cursor handling)."""

from src.core.reader import advance_to_resultset


class FakeCursor:
    """Minimal cursor emulating DBAPI description/nextset across result sets."""

    def __init__(self, descriptions):
        self._sets = descriptions
        self._i = 0

    @property
    def description(self):
        return self._sets[self._i]

    def nextset(self):
        if self._i < len(self._sets) - 1:
            self._i += 1
            return True
        return False


def test_single_select_is_noop():
    cur = FakeCursor([[("col",)]])
    assert advance_to_resultset(cur) is True
    assert cur._i == 0


def test_skips_leading_non_result_statements():
    # DROP (None), SELECT INTO (None), real SELECT
    cur = FakeCursor([None, None, [("col",)]])
    assert advance_to_resultset(cur) is True
    assert cur._i == 2


def test_returns_false_when_no_result_set():
    cur = FakeCursor([None])
    assert advance_to_resultset(cur) is False


def test_returns_false_when_all_sets_empty():
    cur = FakeCursor([None, None])
    assert advance_to_resultset(cur) is False


def test_handles_nextset_raising():
    class Raising(FakeCursor):
        def nextset(self):
            raise RuntimeError("driver has no further sets")

    cur = Raising([None])
    assert advance_to_resultset(cur) is False
