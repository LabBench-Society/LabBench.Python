import argparse
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

from labbench_comm.protocols.functions.device_identification import DeviceIdentification
from labbench_comm.protocols.manufacturer import Manufacturer
import labbench_comm.devices.lio as lio


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "examples" / "lio" / "interface_diagnostics.py"


def load_interface_diagnostics():
    example_dir = str(SCRIPT.parent)
    sys.path.insert(0, example_dir)
    try:
        spec = importlib.util.spec_from_file_location(
            "lio_interface_diagnostics_example", SCRIPT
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
        function.transmission_time = 11

        if isinstance(function, DeviceIdentification):
            function.manufacturer_id = Manufacturer.InventorsWay
            function.device_id = 2
            function.manufacturer = "InventorsWay"
            function.device = "LIO"
            function.major_version = 2
            function.minor_version = 3
            function.patch_version = 4
            function.engineering_version = 0
            function.serial_number = 123456
        elif isinstance(function, lio.GetEndianness):
            function.response.insert_uint16(0, 0x1234)
        elif isinstance(function, lio.GetInterfaceStatus):
            function.response.insert_byte(0, int(lio.VoltageLevel.V3p3))
            function.response.insert_byte(1, int(lio.VoltageLevel.V5p0))
            function.response.insert_bool(2, True)
            function.response.insert_byte(3, int(lio.Logic.Negative))

    def is_compatible(self, ident) -> bool:
        return True


def _example_env() -> dict[str, str]:
    env = os.environ.copy()
    paths = [str(REPO_ROOT / "src")]
    if env.get("PYTHONPATH"):
        paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


def _diagnostic_args(*, reset_device: bool = False) -> argparse.Namespace:
    return argparse.Namespace(
        low_level=lio.VoltageLevel.V3p3,
        high_level=lio.VoltageLevel.V5p0,
        logic=lio.Logic.Negative,
        reset_device=reset_device,
    )


@pytest.mark.unittest
def test_interface_diagnostics_parser_defaults_are_enum_values():
    module = load_interface_diagnostics()

    args = module.build_parser().parse_args(["--port", "COM5"])

    assert args.port == "COM5"
    assert args.low_level is lio.VoltageLevel.Unconnected
    assert args.high_level is lio.VoltageLevel.Unconnected
    assert args.logic is lio.Logic.Positive
    assert args.reset_device is False


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_interface_diagnostics_runs_required_functions_without_reset(capsys):
    module = load_interface_diagnostics()
    device = FakeDevice()

    await module.run_diagnostics(device, _diagnostic_args())

    output = capsys.readouterr().out

    assert device.functions == [
        "DeviceIdentification",
        "GetEndianness",
        "SetInterfaceLogic",
        "GetInterfaceStatus",
    ]
    assert "Function: [0x01] Device Identification" in output
    assert "Function: [0x03] Get Endianness" in output
    assert "endian_marker: 0x1234" in output
    assert "Function: [0x49] Set Interface Logic" in output
    assert "low_byte_level: V3p3" in output
    assert "high_byte_level: V5p0" in output
    assert "logic: Negative" in output
    assert "Function: [0x50] Get Interface Status" in output
    assert "valid: True" in output
    assert "Reset not requested" in output


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_interface_diagnostics_runs_reset_only_when_requested(monkeypatch, capsys):
    module = load_interface_diagnostics()
    device = FakeDevice()
    sleeps: list[int] = []

    async def record_sleep(seconds):
        sleeps.append(seconds)

    monkeypatch.setattr(module.asyncio, "sleep", record_sleep)

    await module.run_diagnostics(device, _diagnostic_args(reset_device=True))

    output = capsys.readouterr().out

    assert device.functions[-1] == "Reset"
    assert "Reset requested with --reset-device; executing Reset now." in output
    assert "Function: [0x48] Reset" in output
    assert "Waiting 5 seconds for device reset recovery." in output
    assert sleeps == [5]


@pytest.mark.unittest
def test_interface_diagnostics_help_documents_reset_gate():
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
    assert "--reset-device" in result.stdout
    assert "Reset is never run by default" in normalized_help
    assert "--low-level" in result.stdout
    assert "--high-level" in result.stdout
    assert "--logic" in result.stdout


@pytest.mark.unittest
def test_interface_diagnostics_rejects_invalid_voltage_level_before_hardware_open():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--low-level", "Invalid"],
        cwd=REPO_ROOT,
        env=_example_env(),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "invalid VoltageLevel 'Invalid'" in result.stderr
