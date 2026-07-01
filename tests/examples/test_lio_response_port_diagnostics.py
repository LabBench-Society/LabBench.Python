import argparse
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

import labbench_comm.devices.lio as lio


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "examples" / "lio" / "response_port_diagnostics.py"


def load_response_port_diagnostics():
    example_dir = str(SCRIPT.parent)
    sys.path.insert(0, example_dir)
    try:
        spec = importlib.util.spec_from_file_location(
            "lio_response_port_diagnostics_example", SCRIPT
        )
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(example_dir)


class FakeDevice:
    def __init__(self) -> None:
        self.functions: list[str] = []

    async def execute(self, function):
        function.on_send()
        self.functions.append(type(function).__name__)
        function.transmission_time = 13


def _example_env() -> dict[str, str]:
    env = os.environ.copy()
    paths = [str(REPO_ROOT / "src")]
    if env.get("PYTHONPATH"):
        paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


def _diagnostic_args() -> argparse.Namespace:
    return argparse.Namespace(
        response_port=lio.ResponsePort.RESPONSE_PORT02,
        response_device=lio.ResponseDevice.DEVICE_SENSOR,
        response_subclass=lio.ResponseSubClass.DEVICE_SUBCLASS02,
        timing_source=lio.TimingSource.SOURCE_PORT01,
        sample_period=250,
        arming_period=300,
        led_bitfield=5,
        indicator_duration=750,
        trigger_level=1234,
    )


@pytest.mark.unittest
def test_response_port_diagnostics_parser_defaults_are_enum_values():
    module = load_response_port_diagnostics()

    args = module.build_parser().parse_args(["--port", "COM5"])

    assert args.port == "COM5"
    assert args.response_port is lio.ResponsePort.RESPONSE_PORT01
    assert args.response_device is lio.ResponseDevice.DEVICE_RESPONSE_INPUT
    assert args.response_subclass is lio.ResponseSubClass.DEVICE_SUBCLASS_NONE
    assert args.timing_source is lio.TimingSource.SOURCE_GENERATOR_START
    assert args.sample_period == 200
    assert args.arming_period == 200
    assert args.led_bitfield == 1
    assert args.indicator_duration == 250
    assert args.trigger_level == 1


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_response_port_diagnostics_runs_all_response_port_functions(capsys):
    module = load_response_port_diagnostics()
    device = FakeDevice()

    await module.run_diagnostics(device, _diagnostic_args())

    output = capsys.readouterr().out

    assert device.functions == [
        "SetRequiredDevices",
        "SetTimingSource",
        "SetTriggerArmingPeriod",
        "SetSignalSamplePeriod",
        "SetIndicators",
        "SetTriggerLevel",
    ]
    assert "Function: [0x21] Set Required Devices" in output
    assert "port02: DEVICE_SENSOR" in output
    assert "port02_subclass: DEVICE_SUBCLASS02" in output
    assert "Function: [0x22] Set Timing Source" in output
    assert "source: SOURCE_PORT01" in output
    assert "Function: [0x23] Set Trigger Arming Period" in output
    assert "period: 300" in output
    assert "Function: [0x24] Set Signal Sample Period" in output
    assert "period: 250" in output
    assert "Function: [0x12] Set Indicators" in output
    assert "led_bitfield: 0x05" in output
    assert "duration: 750" in output
    assert "Function: [0x32] Set Trigger Level" in output
    assert "level: 1234" in output
    assert output.count("Response length: 0") == 6


@pytest.mark.unittest
def test_response_port_diagnostics_help_documents_hardware_specific_operations():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"],
        cwd=REPO_ROOT,
        env=_example_env(),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    normalized_help = " ".join(result.stdout.split())
    assert "--response-port" in result.stdout
    assert "--response-device" in result.stdout
    assert "--response-subclass" in result.stdout
    assert "--timing-source" in result.stdout
    assert "--sample-period" in result.stdout
    assert "--arming-period" in result.stdout
    assert "--led-bitfield" in result.stdout
    assert "--indicator-duration" in result.stdout
    assert "--trigger-level" in result.stdout
    assert "SetIndicators and SetTriggerLevel require sensor hardware" in normalized_help


@pytest.mark.unittest
def test_response_port_diagnostics_rejects_invalid_enum_before_hardware_open():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--response-port", "RESPONSE_PORT03"],
        cwd=REPO_ROOT,
        env=_example_env(),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "invalid ResponsePort 'RESPONSE_PORT03'" in result.stderr
