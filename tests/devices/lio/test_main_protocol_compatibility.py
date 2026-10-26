"""Public wire contract for firmware main at 21588c1."""
import pytest
import labbench_comm.devices.lio as lio

from labbench_comm.devices.lio import (
    EventID, EventMessage, InputTriggerSource, ResponsePort,
    SetTimingSource, Start, TimingSource,
)

pytestmark = pytest.mark.unittest


def test_main_trigger_timing_and_event_contract():
    assert list(map(int, InputTriggerSource)) == [0, 1, 2, 3, 4]
    assert list(map(int, TimingSource)) == [0, 1, 2, 3, 4]
    assert int(TimingSource.SOURCE_EOL) == 4
    for source in InputTriggerSource:
        start = Start()
        start.trigger = source
        assert start.request.get_byte(0) == int(source)
        assert start.trigger == source
    for port in ResponsePort:
        timing = SetTimingSource()
        timing.port = port
        timing.source = TimingSource.SOURCE_PORT02
        assert timing.request.get_byte(0) == int(port)
        assert timing.request.get_byte(1) == 3
    event = EventMessage()
    event.packet.insert_byte(0, 4)
    assert event.event == EventID.EVT_TRIG_IN_ACTIVE
    with pytest.raises(ValueError):
        EventID(12)


def test_supported_adc_channels_preserve_wire_ids():
    assert {c.name: int(c) for c in lio.AnalogChannel} == {
        "RES1_RATING": 0, "RES2_RATING": 1,
        "RES1_DETECT": 2, "RES2_DETECT": 3,
        "RES1_DDF06": 4, "RES2_DDF06": 5,
        "TRIG_VTL": 9, "TRIG_VTH": 10, "SUPPLY_VOLTAGE": 11,
    }
    for channel in lio.AnalogChannel:
        query = lio.GetAnalogSignal()
        query.channel = channel
        assert query.request.get_byte(0) == int(channel)
        assert query.channel == channel


def test_interface_analog_message_is_not_public_api():
    from labbench_comm.devices.lio import messages
    assert not hasattr(lio, "AnalogInputMessage")
    assert not hasattr(messages, "AnalogInputMessage")
    assert not hasattr(lio.LIOCentral, "on_analog_input_message")
