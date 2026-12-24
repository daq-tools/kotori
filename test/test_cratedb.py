# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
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
