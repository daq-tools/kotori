# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import pytest
import pytest_twisted

from kotori.util.common import KeyCache, get_data_fields
from test.util import idgen, wait_for


def test_idgen():
    """
    Verify identifiers are generated as random alphanumeric strings.
    """
    identifier = idgen()
    assert len(identifier) == 6
    assert identifier.isalnum()


def test_get_data_fields():
    """
    Verify field names are collected from single readings and bulk lists.
    """
    assert get_data_fields({'temperature': 42.84, 'humidity': 83.1}) == ['humidity', 'temperature']
    assert get_data_fields([{'temperature': 21.42}, {'voltage': 4.2, 'temperature': 42.84}]) == [
        'temperature', 'voltage'
    ]
    with pytest.raises(TypeError):
        get_data_fields('invalid')


def test_key_cache_includes_bulk_field_names():
    """
    Verify KeyCache distinguishes bulk payloads by their field names.
    """
    cache = KeyCache()
    cache.set('database', 'node', [{'temperature': 21.42}])

    assert cache.exists('database', 'node', [{'temperature': 42.84}])
    assert not cache.exists('database', 'node', [{'temperature': 42.84, 'humidity': 83.1}])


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
