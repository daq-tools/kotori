# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from kotori.io.protocol.influx import QueryTransformer as InfluxQueryTransformer


class QueryTransformer:
    """
    Compute InfluxQL query expressions for MonsterDB.
    """

    @classmethod
    def transform(cls, data):
        """
        Compute a MonsterDB InfluxQL query from transformation data.
        """
        return InfluxQueryTransformer.transform(data)
