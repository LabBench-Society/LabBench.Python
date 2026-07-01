import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

import labbench_comm.devices.lio as lio


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "examples" / "lio" / "read_inputs.py"


def load_read_inputs():
    example_dir = str(SCRIPT.parent)
    sys.path.insert(0, example_dir)
    try:
        spec = importlib.util.spec_from_file_location("lio_read_inputs_example", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(example_dir)


def _example_env() -> dict[str, str]:
    env = os.environ.copy()
    paths = [str(REPO_ROOT / "src")]
    if env.get("PYTHONPATH"):
        paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


class FakeDevice:
    def __init__(self) -> None:
        self.status_received = []
        self.event_received = []
        self.signal_received = []
        self.button_received = []
        self.trigger_received = []
        self.threshold_received = []
        self.analog_input_received = []
        self.analog_channels: list[lio.AnalogChannel] = []
        self.functions: list[str] = []

    async def execute(self, function):
        function.on_send()
        function.transmission_time = 19
        self.functions.append(type(function).__name__)

        if isinstance(function, lio.GetAnalogSignal):
            self.analog_channels.append(function.channel)
            function.value = 1000 + int(function.channel)
        elif isinstance(function, lio.GetInterfaceStatus):
            function.response.insert_byte(0, int(lio.VoltageLevel.V3p3))
            function.response.insert_byte(1, int(lio.VoltageLevel.V5p0))
            function.response.insert_bool(2, True)
            function.response.insert_byte(3, int(lio.Logic.Positive))


@pytest.mark.unittest
def test_read_inputs_all_channels_selects_every_analog_channel():
    module = load_read_inputs()

    args = module.build_parser().parse_args(["--all-channels"])

    assert module.selected_analog_channels(args) == list(lio.AnalogChannel)


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_read_inputs_selected_channels_print_raw_diagnostics(capsys):
    module = load_read_inputs()
    device = FakeDevice()
    args = module.build_parser().parse_args(
        ["--channel", "TRIG_VTH", "--channel", "SUPPLY_VOLTAGE", "--listen", "0"]
    )

    await module.run_read_inputs(device, args)

    output = capsys.readouterr().out

    assert device.analog_channels == [
        lio.AnalogChannel.TRIG_VTH,
        lio.AnalogChannel.SUPPLY_VOLTAGE,
    ]
    assert device.functions == [
        "GetAnalogSignal",
        "GetAnalogSignal",
        "GetInterfaceStatus",
    ]
    assert "Function: Read TRIG_VTH" in output
    assert "Function: Read SUPPLY_VOLTAGE" in output
    assert "Request packet: 25 01 0a" in output
    assert "Request packet: 25 01 0b" in output
    assert "Response packet:" in output
    assert "channel_name: TRIG_VTH" in output
    assert "channel_id: 10" in output
    assert "raw: 1010" in output
    assert "TRIG_VTH         id=10 raw=1010" in output


@pytest.mark.unittest
def test_read_inputs_help_documents_channel_selection():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"],
        cwd=REPO_ROOT,
        env=_example_env(),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "--channel" in result.stdout
    assert "--all-channels" in result.stdout
    assert "TRIG_VTH" in result.stdout


@pytest.mark.unittest
def test_read_inputs_rejects_unknown_channel_before_hardware_open():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--channel", "NOT_A_CHANNEL"],
        cwd=REPO_ROOT,
        env=_example_env(),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "invalid AnalogChannel 'NOT_A_CHANNEL'" in result.stderr
