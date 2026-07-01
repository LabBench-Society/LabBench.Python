import importlib.util
from pathlib import Path

import pytest

from labbench_comm.devices.lio import ClearPrograms, SetVoltage


def load_lio_common():
    path = Path(__file__).resolve().parents[2] / "examples" / "lio" / "common.py"
    spec = importlib.util.spec_from_file_location("lio_example_common", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class FakeDevice:
    async def execute(self, function):
        function.on_send()
        function.transmission_time = 17


class FailingDevice:
    async def execute(self, function):
        function.on_send()
        raise RuntimeError("device failed")


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_execute_with_diagnostics_prints_packet_metadata_and_decoded_fields(capsys):
    common = load_lio_common()
    function = ClearPrograms()

    await common.execute_with_diagnostics(
        FakeDevice(),
        function,
        label="Clear all programs",
        decoded_fields=lambda fn: {
            "request": {"empty": fn.request.empty},
            "response": {"empty": fn.response.empty},
        },
    )

    output = capsys.readouterr().out

    assert "Function: Clear all programs" in output
    assert "Code: 0x19" in output
    assert "Request length: 0" in output
    assert "Request packet:" in output
    assert "Response length: 0" in output
    assert "Response packet:" in output
    assert "Transmission time: 17 ms" in output
    assert "Decoded fields:" in output
    assert "  request:" in output
    assert "    empty: True" in output
    assert "  response:" in output


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_execute_with_diagnostics_prints_available_packets_before_reraising(capsys):
    common = load_lio_common()
    function = SetVoltage()
    function.voltage = 1.0

    with pytest.raises(RuntimeError, match="device failed"):
        await common.execute_with_diagnostics(FailingDevice(), function)

    output = capsys.readouterr().out

    assert "Function: [0x18] SetVoltage" in output
    assert "Code: 0x18" in output
    assert "Request length: 4" in output
    assert "Request packet: 18 04" in output
    assert "Response length: 0" in output
