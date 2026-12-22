# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import pytest
import pytest_twisted

from test.util import idgen, wait_for


def test_idgen():
    """
    Verify identifiers are generated as random alphanumeric strings.
    """
    identifier = idgen()
    assert len(identifier) == 6
    assert identifier.isalnum()


@pytest_twisted.inlineCallbacks
def test_wait_for_retries_until_success():
    """
    Verify async waiting retries transient failures until the predicate succeeds.
    """
    attempts = []

    def predicate():
        attempts.append(1)
        if len(attempts) < 3:
            raise AssertionError("not ready")
        return "ready"

    result = yield wait_for(predicate, timeout=1.0, interval=0.01)
    assert result == "ready"
    assert len(attempts) == 3


@pytest_twisted.inlineCallbacks
def test_wait_for_times_out_with_last_error():
    """
    Verify async waiting surfaces the last predicate failure when timing out.
    """
    def predicate():
        raise ValueError("still missing")

    with pytest.raises(ValueError, match="still missing"):
        yield wait_for(predicate, timeout=0.05, interval=0.01)
