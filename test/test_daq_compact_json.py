# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
"""
Tests for compact JSON bulk acquisition.
"""
from munch import Munch, munchify

from kotori.daq.decoder import DecoderManager, MessageType
from kotori.daq.decoder.json import CompactTimestampedJsonDecoder
from kotori.daq.services.mig import MqttInfluxGrafanaService
from kotori.daq.strategy.lan import LanStrategy
from kotori.daq.strategy.wan import WanBusStrategy
from kotori.io.protocol.http import mask_passkey


def test_compact_json_decoder():
    """
    Verify compact JSON readings are decoded with timestamps from their keys.
    """
    payload = '{"1611082554": {"temperature": 21.42}, "1611082568": {"temperature": 42.84}}'
    assert CompactTimestampedJsonDecoder.decode(payload) == [
        {'temperature': 21.42, 'time': '1611082554'},
        {'temperature': 42.84, 'time': '1611082568'},
    ]


def test_compact_json_probe_matches_complete_slot():
    """
    Verify the compact decoder does not claim discrete or partial slot names.
    """
    manager = DecoderManager(Munch(slot='tc.json'))
    assert manager.probe() is True
    assert manager.info.message_type == MessageType.DATA_CONTAINER
    assert manager.info.decoder == CompactTimestampedJsonDecoder

    assert DecoderManager(Munch(slot='data/tc.json')).probe() is False
    assert DecoderManager(Munch(slot='data/batc.json')).probe() is False


def test_compact_json_error_topic_uses_channel_sibling():
    """
    Verify compact JSON failures are routed to the channel's error topic.
    """
    service = MqttInfluxGrafanaService.__new__(MqttInfluxGrafanaService)
    service.strategy = WanBusStrategy()
    topic = 'mqttkit-1/testdrive/area-42/node-1/tc.json'
    assert service.get_basetopic(topic) == 'mqttkit-1/testdrive/area-42/node-1'
    assert service.get_basetopic('realm/tc.json/data.json') == 'realm/tc.json'

    service.strategy = WanBusStrategy(channel_settings=munchify({"direct_channel_allowed_networks": "foo, bar"}))
    topic = 'myrealm/channel/baz-qux-eui70b3d57ed005dac6/tc.json'
    assert service.get_basetopic(topic) == 'myrealm/channel/baz-qux-eui70b3d57ed005dac6'

    service.strategy = LanStrategy()
    assert service.get_basetopic('realm/node/tc.json') == 'realm/node'
    assert service.get_basetopic('realm/node/data/tc.json') == 'realm/node/data/tc.json'


def test_http_mask_passkey_nested():
    """
    Verify PASSKEY fields are removed from nested compact readings.
    """
    data = {
        '1611082554': {'temperature': 21.42, 'PASSKEY': 'secret'},
        'PASSKEY': 'top-level',
    }
    mask_passkey(data)
    assert data == {'1611082554': {'temperature': 21.42}}
