# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import pytest
import pytest_twisted
from requests.exceptions import ConnectionError as RequestsConnectionError

from kotori.daq.storage.influx import InfluxDBAdapter
from kotori.daq.storage.util import format_chunk
from kotori.util.common import KeyCache, get_data_fields
from test.util import idgen, wait_for


def test_idgen():
    """
    Verify identifiers are generated as random alphanumeric strings.
    """
    identifier = idgen()
    assert len(identifier) == 6
    assert identifier.isalnum()


def test_format_chunk_assumes_utc_for_naive_timestamp():
    """
    Verify naive timestamps are interpreted as UTC, while offsets are preserved.
    """
    chunk = format_chunk({"measurement": "test"}, {"time": "2019-06-02T22:13:07", "value": 1})
    assert chunk["time"].isoformat() == "2019-06-02T22:13:07+00:00"

    chunk = format_chunk({"measurement": "test"}, {"time": "2019-06-02T22:13:07+02:00", "value": 1})
    assert chunk["time"].isoformat() == "2019-06-02T22:13:07+02:00"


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


def test_key_cache_tracks_latest_signature():
    """
    Verify KeyCache restores a previous signature after the dashboard changed again.
    """
    cache = KeyCache()
    weight_total = [{'weight_total': 33.33}]
    weight = [{'weight': 33.33}]

    cache.set('database', 'measurement', weight_total)
    cache.set('database', 'measurement', weight)
    assert not cache.exists('database', 'measurement', weight_total)
    assert cache.exists('database', 'measurement', weight)

    cache.set('database', 'measurement', weight_total)
    assert cache.exists('database', 'measurement', weight_total)
    assert not cache.exists('database', 'measurement', weight)


@pytest.mark.parametrize('error', [
    AssertionError('Data payload is not a dictionary'),
    TypeError('Invalid data'),
    ValueError('Invalid timestamp'),
    OverflowError('int too large to convert to float'),
])
def test_influx_bulk_write_attempts_all_readings(error):
    """
    Verify malformed bulk readings do not prevent subsequent readings from being written.
    """
    adapter = InfluxDBAdapter.__new__(InfluxDBAdapter)
    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        if data is None:
            raise error
        return True

    adapter.write_single = write_single
    readings = [{'temperature': 21.42}, None, {'temperature': 42.84}]

    with pytest.raises(type(error), match=str(error)):
        adapter.write(None, readings)

    assert attempted == readings


def test_influx_bulk_write_stops_on_connection_error():
    """
    Verify connection errors stop bulk writes instead of retrying every reading.
    """
    adapter = InfluxDBAdapter.__new__(InfluxDBAdapter)
    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        raise RequestsConnectionError('Connection failed')

    adapter.write_single = write_single

    with pytest.raises(RequestsConnectionError):
        adapter.write(None, [{'temperature': 21.42}, {'temperature': 42.84}])

    assert attempted == [{'temperature': 21.42}]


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
