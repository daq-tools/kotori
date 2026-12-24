# -*- coding: utf-8 -*-
# (c) 2023-2026 Andreas Motl <andreas@getkotori.org>

try:
    import meteorjson as json
except ImportError:
    # meteorjson requires Python >=3.10; retain standard library support for older versions.
    import json


class NdJsonDecoder:
    """
    Decode NDJSON payloads. NDJSON is a newline-delimited JSON format.
    It is suitable for submitting multiple JSON records in bulk, or for
    streaming them.

    NDJSON has been called LDJSON, and is also known as JSON Lines, see
    also JSON streaming.

    - http://ndjson.org/
    - https://jsonlines.org/
    - https://en.wikipedia.org/wiki/JSON_streaming

    Example
    =======
    ::

        {"temperature":21.42,"humidity":41.55}
        {"temperature":42.84,"humidity":83.1}

    """

    @staticmethod
    def decode(payload):
        """
        Decode an NDJSON payload into a list of reading dictionaries.

        Args:
            payload: NDJSON string with one JSON object per line.

        Returns:
            List of reading dictionaries.
        """
        data = []
        for line in payload.splitlines():
            line = line.strip()
            if line:
                data.append(json.loads(line))
        return data
