# -*- coding: utf-8 -*-
# (c) 2023 Andreas Motl <andreas@getkotori.org>
from types import SimpleNamespace

import pytest

from kotori.daq.decoder.fineoffset import FineOffsetDecoder


def make_payload(**extra):
    """
    Build a minimal Fine Offset payload accepted by the decoder.
    """
    payload = {
        "PASSKEY": "B950C",
        "stationtype": "EasyWeatherPro_V5.0.6",
        "model": "HP1000SE-PRO_Pro_V1.8.5",
        "tempf": "48.4",
        "humidity": "80",
        "windspeedmph": "1.12",
    }
    payload.update(extra)
    return payload


@pytest.mark.parametrize("data", [[], "not-a-dict", None])
def test_detect_rejects_non_dict_payloads(data):
    """
    Verify non-dictionary payloads are not detected as Fine Offset data.
    """
    assert FineOffsetDecoder.detect(data) is False


def test_detect_requires_identifying_fields():
    """
    Verify identifying fields are required to detect a Fine Offset payload.
    """
    assert FineOffsetDecoder.detect(make_payload()) is True

    payload = make_payload()
    payload.pop("model")
    assert FineOffsetDecoder.detect(payload) is True

    for field in ["PASSKEY", "stationtype"]:
        payload = make_payload()
        payload.pop(field)
        assert FineOffsetDecoder.detect(payload) is False


def test_decode_returns_metric_values_and_timestamp():
    """
    Verify a Fine Offset payload is decoded to metric values with its UTC timestamp.
    """
    payload = make_payload(dateutc="2023-02-20 16:02:19")
    result = FineOffsetDecoder.decode(payload)

    assert round(result["temp"], 1) == 9.1
    assert round(result["windspeed"], 1) == 1.8
    assert result["humidity"] == 80.0
    assert result["timestamp"] == "2023-02-20T16:02:19Z"
    assert "dewpoint" in result
    assert "feelslike" in result

    # Sensitive and identifying metadata must not leak into decoded data.
    assert "PASSKEY" not in result
    assert "stationtype" not in result
    assert "model" not in result
    # The input payload must not be mutated.
    assert payload["PASSKEY"] == "B950C"


def test_decode_without_timestamp():
    """
    Verify decoding works when the payload does not provide ``dateutc``.
    """
    result = FineOffsetDecoder.decode(make_payload())

    assert round(result["temp"], 1) == 9.1
    assert "timestamp" not in result


def test_decode_without_model():
    """
    Verify decoding works when the optional ``model`` field is missing.
    """
    payload = make_payload()
    payload.pop("model")
    result = FineOffsetDecoder.decode(payload)

    assert round(result["temp"], 1) == 9.1
    assert "model" not in result


def test_decode_without_model_with_legacy_ecowitt(monkeypatch):
    """
    Verify missing ``model`` is tolerated by older ecowitt2mqtt releases.
    """
    import ecowitt2mqtt.config
    import ecowitt2mqtt.data

    class FakeConfig:
        def __init__(self, params):
            pass

    class FakeProcessedData:
        def __init__(self, config, data):
            # Older ecowitt2mqtt releases access ``payload["model"]`` directly.
            assert data["model"] == ""
            assert data["PASSKEY"] == ""
            self.output = {"temp": SimpleNamespace(value=9.1)}

    monkeypatch.delattr(ecowitt2mqtt.data, "DataProcessor", raising=False)
    monkeypatch.delattr(ecowitt2mqtt.config, "Configs", raising=False)
    monkeypatch.setattr(ecowitt2mqtt.config, "Config", FakeConfig, raising=False)
    monkeypatch.setattr(ecowitt2mqtt.data, "ProcessedData", FakeProcessedData)

    payload = make_payload()
    payload.pop("model")
    result = FineOffsetDecoder.decode(payload)

    assert result == {"temp": 9.1}


def test_decode_with_legacy_data_processor(monkeypatch):
    """
    Verify the compatibility branch for ``ecowitt2mqtt-2022.5.0``.
    """
    import ecowitt2mqtt.data

    captured = {}

    class FakeDataProcessor:
        def __init__(self, data, args):
            captured["data"] = data
            captured["args"] = args

        def generate_data(self):
            return {"legacy": True}

    monkeypatch.setattr(ecowitt2mqtt.data, "DataProcessor", FakeDataProcessor, raising=False)

    payload = make_payload(dateutc="2023-02-20 16:02:19")
    result = FineOffsetDecoder.decode(payload)

    assert result == {"legacy": True, "timestamp": "2023-02-20T16:02:19Z"}
    assert captured["data"] is not payload
    assert captured["data"]["PASSKEY"] == ""
    assert captured["data"]["tempf"] == payload["tempf"]
    assert captured["args"].input_unit_system == "imperial"
    assert captured["args"].output_unit_system == "metric"
    assert captured["args"].raw_data is None


def test_decode_with_legacy_config(monkeypatch):
    """
    Verify the compatibility branch for ``ecowitt2mqtt-2023.2.1``.
    """
    import ecowitt2mqtt.config
    import ecowitt2mqtt.data

    captured = {}

    class FakeConfig:
        def __init__(self, params):
            captured["params"] = params

    class FakeProcessedData:
        def __init__(self, config, data):
            captured["config"] = config
            captured["data"] = data
            self.output = {
                "temp": SimpleNamespace(value=9.1),
                "humidity": SimpleNamespace(value=80.0),
            }

    # Simulate an older ecowitt2mqtt release that only provides ``Config``.
    monkeypatch.delattr(ecowitt2mqtt.data, "DataProcessor", raising=False)
    monkeypatch.delattr(ecowitt2mqtt.config, "Configs", raising=False)
    monkeypatch.setattr(ecowitt2mqtt.config, "Config", FakeConfig, raising=False)
    monkeypatch.setattr(ecowitt2mqtt.data, "ProcessedData", FakeProcessedData)

    payload = make_payload(dateutc="2023-02-20 16:02:19")
    result = FineOffsetDecoder.decode(payload)

    assert result == {
        "temp": 9.1,
        "humidity": 80.0,
        "timestamp": "2023-02-20T16:02:19Z",
    }
    assert captured["data"] is not payload
    assert captured["data"]["PASSKEY"] == ""
    assert captured["data"]["tempf"] == payload["tempf"]
    assert isinstance(captured["config"], FakeConfig)
    assert captured["params"]["hass_discovery"] is True
    assert captured["params"]["mqtt_broker"] == ""
    assert captured["params"]["output_unit_system"] == "metric"
