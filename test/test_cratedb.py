# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import datetime, timezone

import pytest
from requests.exceptions import ConnectionError as RequestsConnectionError

from kotori.daq.storage.cratedb import CrateDBAdapter


@pytest.mark.parametrize('error', [
    AssertionError('Data payload is not a dictionary'),
    TypeError('Invalid data'),
    ValueError('Invalid timestamp'),
    OverflowError('int too large to convert to float'),
])
def test_cratedb_bulk_write_attempts_all_readings(error):
    """
    Verify malformed bulk readings do not prevent subsequent readings from being written.
    """
    adapter = CrateDBAdapter.__new__(CrateDBAdapter)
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


def test_cratedb_bulk_write_stops_on_connection_error():
    """
    Verify connection errors stop bulk writes instead of retrying every reading.
    """
    adapter = CrateDBAdapter.__new__(CrateDBAdapter)
    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        raise RequestsConnectionError('Connection failed')

    adapter.write_single = write_single

    with pytest.raises(RequestsConnectionError):
        adapter.write(None, [{'temperature': 21.42}, {'temperature': 42.84}])

    assert attempted == [{'temperature': 21.42}]


@pytest.mark.parametrize('timestamp, precision, microsecond', [
    (1583810982, 's', 0),
    (1583810982123, 'ms', 123000),
    (1583810982123456, 'u', 123000),
    (1583810982123456789, 'n', 123000),
])
def test_cratedb_normalize_epoch_timestamp(timestamp, precision, microsecond):
    """
    Verify numeric epoch timestamps are converted to UTC with the correct precision.
    """
    assert CrateDBAdapter.normalize_timestamp(timestamp, precision) == \
        datetime(2020, 3, 10, 3, 29, 42, microsecond, tzinfo=timezone.utc)


def test_cratedb_normalize_timestamp_preserves_datetime():
    """
    Verify parsed datetime timestamps pass through unchanged.
    """
    timestamp = datetime(2020, 3, 10, 2, 38, 37, 937059, tzinfo=timezone.utc)
    assert CrateDBAdapter.normalize_timestamp(timestamp, 'n') is timestamp
