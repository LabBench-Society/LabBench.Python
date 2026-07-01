import argparse
from datetime import date
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

import labbench_comm.devices.lio as lio


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "examples" / "lio" / "calibration_and_events.py"


def load_calibration_and_events():
    example_dir = str(SCRIPT.parent)
    sys.path.insert(0, example_dir)
    try:
        spec = importlib.util.spec_from_file_location(
            "lio_calibration_and_events_example", SCRIPT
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
        function.transmission_time = 19

        if isinstance(function, lio.ReadCalibration):
            function.response.insert_byte(0, 0xC9)
            function.response.insert_int32(1, 8192)
            function.response.insert_int32(5, -4096)
            function.response.insert_uint16(9, 1000)
            function.response.insert_byte(11, 0x55)
        elif isinstance(function, lio.GetEvent):
            function.valid = True
            function.event_id = 7
            function.date = date(2025, 1, 2)
            function.text = "Factory calibration"


def _example_env() -> dict[str, str]:
    env = os.environ.copy()
    paths = [str(REPO_ROOT / "src")]
    if env.get("PYTHONPATH"):
        paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


def _diagnostic_args(**overrides) -> argparse.Namespace:
    values = {
        "calibrators": None,
        "event_types": None,
        "write_calibration": False,
        "write_calibration_calibrator": None,
        "write_calibration_valid_marker": None,
        "write_calibration_ab": None,
        "write_calibration_bb": None,
        "write_calibration_maximum": None,
        "write_calibration_checksum": None,
        "write_event": False,
        "write_event_type": None,
        "write_event_valid": None,
        "write_event_id": None,
        "write_event_date": None,
        "write_event_text": None,
        "write_serial_number": False,
        "serial_number": None,
    }
    values.update(overrides)
    return argparse.Namespace(**values)


def _write_values() -> dict[str, object]:
    return {
        "write_calibration_calibrator": lio.CalibratorID.ID_RSP02_CALIBRATOR,
        "write_calibration_valid_marker": 0xC9,
        "write_calibration_ab": 4096,
        "write_calibration_bb": -2048,
        "write_calibration_maximum": 900,
        "write_calibration_checksum": 0x44,
        "write_event_type": lio.DeviceEventType.CALIBRATION_EVENT,
        "write_event_valid": True,
        "write_event_id": 8,
        "write_event_date": date(2026, 6, 1),
        "write_event_text": "Updated calibration",
        "serial_number": 1234,
    }


@pytest.mark.unittest
def test_calibration_and_events_parser_defaults_are_read_only():
    module = load_calibration_and_events()

    args = module.build_parser().parse_args(["--port", "COM5"])

    assert args.port == "COM5"
    assert args.calibrators is None
    assert args.event_types is None
    assert args.write_calibration is False
    assert args.write_event is False
    assert args.write_serial_number is False


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_calibration_and_events_default_run_reads_records_with_diagnostics(capsys):
    module = load_calibration_and_events()
    device = FakeDevice()

    await module.run_diagnostics(device, _diagnostic_args())

    output = capsys.readouterr().out

    assert device.functions == [
        "ReadCalibration",
        "ReadCalibration",
        "GetEvent",
        "GetEvent",
    ]
    assert "Function: [0x42] Read Calibration Record" in output
    assert "Request packet: 42 01 00" in output
    assert "valid_marker: True" in output
    assert "ab: 8192" in output
    assert "a: 2.0" in output
    assert "bb: -4096" in output
    assert "b: -1.0" in output
    assert "maximum: 1000" in output
    assert "Function: [0x46] Get Event" in output
    assert "event_id: 7" in output
    assert "date: 2025-01-02" in output
    assert "text: Factory calibration" in output


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_calibration_and_events_write_inputs_dry_run_without_flags(capsys):
    module = load_calibration_and_events()
    device = FakeDevice()

    await module.run_diagnostics(device, _diagnostic_args(**_write_values()))

    output = capsys.readouterr().out

    assert device.functions == [
        "ReadCalibration",
        "ReadCalibration",
        "GetEvent",
        "GetEvent",
    ]
    assert "WriteCalibration not requested; dry-run only." in output
    assert "SetEvent not requested; dry-run only." in output
    assert "WriteSerialNumber not requested; dry-run only." in output
    assert "Function: Prepared calibration write" in output
    assert "Function: Prepared event write" in output
    assert "Function: Prepared serial-number write" in output
    assert "serial_number: 1234" in output


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_calibration_and_events_runs_writes_only_when_explicitly_requested(capsys):
    module = load_calibration_and_events()
    device = FakeDevice()

    await module.run_diagnostics(
        device,
        _diagnostic_args(
            **_write_values(),
            write_calibration=True,
            write_event=True,
            write_serial_number=True,
        ),
    )

    output = capsys.readouterr().out

    assert device.functions == [
        "ReadCalibration",
        "ReadCalibration",
        "GetEvent",
        "GetEvent",
        "WriteCalibration",
        "SetEvent",
        "WriteSerialNumber",
    ]
    assert "Executing WriteCalibration requested with --write-calibration." in output
    assert "Function: [0x41] Write Calibration Record" in output
    assert "calibrator: ID_RSP02_CALIBRATOR" in output
    assert "valid_marker: 0xC9" in output
    assert "a: 1.0" in output
    assert "b: -0.5" in output
    assert "Executing SetEvent requested with --write-event." in output
    assert "Function: [0x47] Set Event" in output
    assert "event_id: 8" in output
    assert "date: 2026-06-01" in output
    assert "Executing WriteSerialNumber requested with --write-serial-number." in output
    assert "Function: [0x40] Write Serial Number" in output
    assert output.count("Response length: 0") >= 3


@pytest.mark.unittest
def test_calibration_and_events_help_documents_write_gates():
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
    assert "--write-calibration" in result.stdout
    assert "--write-event" in result.stdout
    assert "--write-serial-number" in result.stdout
    assert "Persistent writes are dry-run only unless the matching write flag" in (
        normalized_help
    )


@pytest.mark.unittest
def test_calibration_and_events_rejects_write_flag_without_required_values():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--write-calibration"],
        cwd=REPO_ROOT,
        env=_example_env(),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "--write-calibration requires" in result.stderr
