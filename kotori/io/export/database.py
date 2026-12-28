# -*- coding: utf-8 -*-
# (c) 2016-2023 Andreas Motl <andreas@getkotori.org>
import collections.abc
from twisted.logger import Logger

log = Logger()


class DataFrameQuery:
    """
    Query database, reshape result, and return as pandas DataFrame.
    """

    def __init__(self, settings=None, bucket=None, scheme=None):
        self.settings = settings
        self.bucket = bucket
        self.request = bucket.request
        self.scheme = scheme

    def query(self):

        bucket = self.bucket

        log.info("Creating database adapter")

        # Get a database adapter object.
        # TODO: Support multiple databases at the same time.
        # TODO: Pool adapter instances, keyed by database.
        from kotori.daq.model import TimeseriesDatabaseType, get_database_type, get_influxdb_settings
        dbtype = get_database_type(self.settings, scheme=self.scheme)
        if dbtype is TimeseriesDatabaseType.INFLUXDB1:
            from kotori.daq.storage.influx import InfluxDBAdapter
            database = InfluxDBAdapter(
                settings=self.settings.get("influxdb"),
                database=bucket.tdata.database,
            )
        elif dbtype is TimeseriesDatabaseType.INFLUXDB2:
            from kotori.daq.storage.influx2 import InfluxDB2Adapter
            database = InfluxDB2Adapter(
                settings=get_influxdb_settings(self.settings, dbtype),
                database=bucket.tdata.database,
            )
        elif dbtype is TimeseriesDatabaseType.INFLUXDB3:
            from kotori.daq.storage.influx3 import InfluxDB3Adapter
            database = InfluxDB3Adapter(
                settings=get_influxdb_settings(self.settings, dbtype),
                database=bucket.tdata.database,
            )
        elif dbtype is TimeseriesDatabaseType.CRATEDB:
            from kotori.daq.storage.cratedb import CrateDBAdapter
            database = CrateDBAdapter(
                settings=self.settings.get("cratedb"),
            )
        else:
            log.warn("No time series database configured")
            return

        # Get query expression from transformation dictionary.
        expression = bucket.tdata.expression
        log.info('Query expression: {expression}', expression=expression)

        # Run database query.
        result = database.query(expression, tdata=bucket.tdata)

        # Bring results into records format.
        # [{'time': '2020-03-10T03:29:42Z', 'humidity': 51.8, 'temperature': 25.26}]
        records = list(flatten(result))

        # Stop when having no results.
        if not records:
            return

        # Bring column names in order, `time` should be the first column.
        columns = []
        seen = set()
        for record in records:
            for key in record:
                if key not in seen:
                    seen.add(key)
                    columns.append(key)
        if 'time' in columns and columns.index('time') != 0:
            columns.remove('time')
            columns.insert(0, 'time')

        # Produce pandas DataFrame from database results.
        import pandas
        df = pandas.DataFrame(records, columns=columns)

        # Convert `time` column to a pandas datetime object.
        df['time'] = pandas.to_datetime(df['time'])

        return df


def flatten(l):
    """
    Flatten irregular/nested results.

    See also: https://stackoverflow.com/questions/21461140/flatten-an-irregular-list-of-lists-in-python-respecting-pandas-dataframes
    """
    import pandas
    for el in l:
        if isinstance(el, collections.abc.Iterable) and not isinstance(el, (str, pandas.DataFrame, dict)):
            for sub in flatten(el):
                yield sub
        else:
            yield el
