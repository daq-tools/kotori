# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
"""
Tests for NDJSON bulk acquisition.
"""
from munch import Munch

from kotori.daq.decoder import DecoderManager, MessageType
from kotori.daq.decoder.ndjson import NdJsonDecoder
from kotori.daq.services.mig import MqttInfluxGrafanaService
from kotori.daq.strategy.lan import LanStrategy
from kotori.daq.strategy.wan import WanBusStrategy
from kotori.io.protocol.http import is_ndjson_content_type
from kotori.io.router.path import PathRoutingEngine


def test_ndjson_decoder():
    """
    Verify NDJSON records are decoded into a list of reading dictionaries.
    """
    payload = '{"temperature": 21.42}\n\n{"humidity": 83.1}\n'
    assert NdJsonDecoder.decode(payload) == [
        {'temperature': 21.42},
        {'humidity': 83.1},
    ]


def test_ndjson_probe_matches_slot():
    """
    Verify the NDJSON decoder matches only the data.ndjson slot.
    """
    manager = DecoderManager(Munch(slot='data.ndjson'))
    assert manager.probe() is True
    assert manager.info.message_type == MessageType.DATA_CONTAINER
    assert manager.info.decoder == NdJsonDecoder

    assert DecoderManager(Munch(slot='data/data.ndjson')).probe() is False


def test_ndjson_error_topic_uses_channel_sibling():
    """
    Verify NDJSON failures are routed to the channel's error topic.
    """
    service = MqttInfluxGrafanaService.__new__(MqttInfluxGrafanaService)
    service.strategy = WanBusStrategy()
    assert service.get_basetopic('mqttkit-1/itest/foo/bar/data.ndjson') == 'mqttkit-1/itest/foo/bar'

    service.strategy = LanStrategy()
    assert service.get_basetopic('realm/node/data.ndjson') == 'realm/node'
    assert service.get_basetopic('realm/node/data/data.ndjson') == 'realm/node/data/data.ndjson'


def test_ndjson_content_types():
    """
    Verify both registered NDJSON content types are recognized.
    """
    assert is_ndjson_content_type('application/x-ndjson') is True
    assert is_ndjson_content_type('application/ndjson; charset=utf-8') is True
    assert is_ndjson_content_type('application/json') is False
    assert is_ndjson_content_type(None) is False


def test_ndjson_http_route():
    """
    Verify the HTTP forwarder route resolves the data.ndjson endpoint.
    """
    router = PathRoutingEngine()
    pattern = '/api/mqttkit-1/{address:.*}/{slot:(data)}.{format:(ndjson)}'
    router.add_route('ndjson', pattern, methods=['POST'])

    result = router.match('POST', '/api/mqttkit-1/testdrive/area-42/node-1/data.ndjson')
    assert result['match'] == {
        'address': 'testdrive/area-42/node-1',
        'slot': 'data',
        'format': 'ndjson',
    }
