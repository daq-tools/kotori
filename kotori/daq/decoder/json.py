# -*- coding: utf-8 -*-
# (c) 2021 Andreas Motl <andreas@getkotori.org>
import json


class CompactTimestampedJsonDecoder:
    """
    Decode bulk readings from compact JSON with timestamps as keys.

    Example::

        {
          "1611082554": {
            "temperature": 21.42,
            "humidity": 41.55
          },
          "1611082568": {
            "temperature": 42.84,
            "humidity": 83.1
          }
        }

    """

    @staticmethod
    def decode(payload):
        """
        Decode a compact timestamped JSON payload into a list of readings.

        Args:
            payload: JSON string mapping Unix timestamps to reading dictionaries.

        Returns:
            List of reading dictionaries, each with its timestamp in ``time``.
        """

        # Decode from JSON.
        message = json.loads(payload)

        # Create list of data dictionaries.
        data = []
        for timestamp, item in message.items():
            item["time"] = timestamp
            data.append(item)

        return data
