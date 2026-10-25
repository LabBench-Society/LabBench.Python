"""Wire compatibility for DINPUT (REQ-0001, REQ-0003, REQ-0004)."""
import pytest

from labbench_comm.devices.lio import (
    EventID, EventMessage, InputTriggerSource, ResponsePort,
    SetTimingSource, Start, TimingSource,
)

pytestmark = pytest.mark.unittest


def test_dinput_start_and_timing_wire_values():
    start = Start()
    start.trigger = InputTriggerSource.TRIG_INTERFACE_PORT
    assert start.request.get_byte(0) == 5
    assert start.trigger == InputTriggerSource.TRIG_INTERFACE_PORT
    for port in ResponsePort:
        timing = SetTimingSource()
        timing.port = port
        timing.source = TimingSource.SOURCE_INTERFACE
        assert timing.request.get_byte(0) == int(port)
        assert timing.request.get_byte(1) == 4
        assert timing.source == TimingSource.SOURCE_INTERFACE


def test_dinput_event_decodes_without_renumbering_existing_values():
    event = EventMessage()
    event.packet.insert_byte(0, 12)
    assert event.event == EventID.EVT_INTERFACE_TRIGGER_ACTIVE
    assert int(EventID.EVT_TRIG_IN_ACTIVE) == 4
    assert int(InputTriggerSource.TRIG_IN) == 1
    assert int(InputTriggerSource.TRIG_TRIGGER_PORT02) == 4
    assert int(TimingSource.SOURCE_TRIG_IN) == 0
    assert int(TimingSource.SOURCE_PORT02) == 3
    assert int(TimingSource.SOURCE_EOL) == 5
