# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import datetime, timedelta

import pytest
import pytest_twisted
from requests.exceptions import ConnectionError as RequestsConnectionError

from kotori.daq.storage.influx import InfluxDBAdapter
from kotori.daq.storage.util import format_chunk
from kotori.io.export.plot import lookup_theme
from kotori.io.protocol.util import compute_daterange, get_timedelta
from kotori.util.common import KeyCache, get_data_fields, tdelta
from test.util import idgen, wait_for


def test_idgen():
    """
    Verify identifiers are generated as random alphanumeric strings.
    """
    identifier = idgen()
    assert len(identifier) == 6
    assert identifier.isalnum()


@pytest.mark.parametrize('expression, expected_delta', [
    ('now-10d', timedelta(days=10)),
    ('now-8d5h3m', timedelta(days=8, hours=5, minutes=3)),
    ('now-30m', timedelta(minutes=30)),
])
def test_get_timedelta_parses_relative_expressions(expression, expected_delta):
    """
    Verify relative datetime expressions resolve to UTC timestamps.
    """
    before = datetime.utcnow() - expected_delta
    actual = get_timedelta(expression)
    after = datetime.utcnow() - expected_delta
    assert before <= actual <= after


def test_get_timedelta_now():
    """
    Verify "now" resolves to the current UTC timestamp.
    """
    before = datetime.utcnow()
    actual = get_timedelta('now')
    after = datetime.utcnow()
    assert before <= actual <= after


def test_get_timedelta_rejects_code_execution(tmp_path):
    """
    Verify arbitrary expressions are rejected without being evaluated.
    """
    marker = tmp_path / 'pwned'
    payload = "__import__('pathlib').Path({path!r}).write_text('pwned')".format(path=str(marker))
    for expression in [payload, 'now-' + payload]:
        with pytest.raises(ValueError, match='Unknown expression'):
            get_timedelta(expression)
    assert not marker.exists()


@pytest.mark.parametrize('expression', [
    '',
    '10d',
    'now-',
    'now-10dfoo',
    'now-10d+1d',
    'now-1000000d',
    "now-__import__('os')",
])
def test_get_timedelta_rejects_invalid_expressions(expression):
    """
    Verify only "now" and "now-<duration>" relative expressions are accepted.
    """
    with pytest.raises(ValueError, match='Unknown expression'):
        get_timedelta(expression)


def test_compute_daterange_accepts_relative_expressions():
    """
    Verify relative date ranges compute the expected duration.
    """
    begin, end = compute_daterange('now-4h', 'now-2h')
    assert abs((end - begin) - timedelta(hours=2)) < timedelta(seconds=1)

    # Relative endpoints of length 8-10 must not receive the end-of-day offset.
    begin, end = compute_daterange('now-3h', 'now-120m')
    assert abs((end - begin) - timedelta(hours=1)) < timedelta(seconds=1)


def test_compute_daterange_extends_absolute_date_end_to_end_of_day():
    """
    Verify date-only end values include the end-of-day offset.
    """
    for raw_end in ['2016-06-25', '20160625']:
        begin, end = compute_daterange('2016-06-25', raw_end)
        assert begin == datetime(2016, 6, 25, 0, 0)
        assert end == datetime(2016, 6, 25, 23, 59, 59, 999999)


def test_tdelta_parses_human_readable_expressions():
    """
    Verify human-readable durations are converted to timedeltas.
    """
    assert tdelta('8d5h3m') == timedelta(days=8, hours=5, minutes=3)
    assert tdelta('23h59m59s') == timedelta(hours=23, minutes=59, seconds=59)


@pytest.mark.parametrize('expression', ['', '10dfoo', '1d 2d', 'abc'])
def test_tdelta_rejects_malformed_expressions(expression):
    """
    Verify malformed durations are rejected instead of partially parsed.
    """
    with pytest.raises(ValueError, match='Invalid timedelta expression'):
        tdelta(expression)


def test_lookup_theme_uses_explicit_allowlist():
    """
    Verify theme lookup accepts only known names from an explicit mapping.
    """
    themes = {'538': 'fivethirtyeight', 'xkcd': 'xkcd'}
    assert lookup_theme(themes, 'xkcd') == 'xkcd'
    assert lookup_theme(themes, 538.0) == 'fivethirtyeight'
    assert lookup_theme(themes, "__import__('os').system('id')") is None
    assert lookup_theme(themes, ['xkcd']) is None


def test_format_chunk_assumes_utc_for_naive_timestamp():
    """
    Verify naive timestamps are interpreted as UTC, while offsets are preserved.
    """
    chunk = format_chunk({"measurement": "test"}, {"time": "2019-06-02T22:13:07", "value": 1})
    assert chunk["time"].isoformat() == "2019-06-02T22:13:07+00:00"

    chunk = format_chunk({"measurement": "test"}, {"time": "2019-06-02T22:13:07+02:00", "value": 1})
    assert chunk["time"].isoformat() == "2019-06-02T22:13:07+02:00"


def test_format_chunk_preserves_integer_timestamps():
    """
    Verify integer epoch timestamps retain nanosecond precision.
    """
    chunk = format_chunk(
        {"measurement": "test"},
        {"time": 1583810982123456789, "value": 1},
    )
    assert chunk["time"] == 1583810982123456789
    assert chunk["time_precision"] == "n"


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
