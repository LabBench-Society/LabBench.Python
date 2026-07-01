import importlib.util
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import pytest


EXAMPLES_DIR = Path(__file__).resolve().parents[2] / "examples" / "lio"


def load_example(name: str):
    path = EXAMPLES_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"lio_example_{name}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.path.insert(0, str(EXAMPLES_DIR))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(EXAMPLES_DIR))
    return module


class FakeLIO:
    async def execute(self, function):
        function.on_send()
        function.transmission_time = 3


@asynccontextmanager
async def fake_open_lio(port=None):
    yield FakeLIO()


async def run_example(monkeypatch, name: str, args: list[str]) -> None:
    module = load_example(name)
    monkeypatch.setattr(module, "open_lio", fake_open_lio)
    monkeypatch.setattr(module, "attach_print_callbacks", lambda device: None)
    monkeypatch.setattr(sys, "argv", [f"{name}.py", *args])
    await module.main()


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_manual_voltage_prints_output_function_diagnostics(monkeypatch, capsys):
    await run_example(
        monkeypatch,
        "manual_voltage",
        ["--voltage", "1.25", "--hold", "0"],
    )

    output = capsys.readouterr().out

    assert "Function: Set voltage" in output
    assert "Request packet: 18 04" in output
    assert "voltage: 1.25" in output
    assert "Function: Stop output programs" in output
    assert "reset_programs: True" in output
    assert "Function: Clear programs" in output
    assert "response:" in output
    assert "empty: True" in output


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_stimulus_program_prints_program_and_start_diagnostics(monkeypatch, capsys):
    await run_example(
        monkeypatch,
        "stimulus_program",
        ["--repeat", "2", "--settle", "0"],
    )

    output = capsys.readouterr().out

    assert "Function: Clear programs" in output
    assert "Function: Set stimulus program" in output
    assert "rate: CLK1000Hz" in output
    assert "instruction_count: 5" in output
    assert "Function: Start stimulus program" in output
    assert "trigger: TRIG_NONE" in output
    assert "reset_on_completion: True" in output
    assert "restart_on_completion: False" in output
    assert "stimulus_program_repeat: 2" in output


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_trigger_sequence_prints_trigger_function_diagnostics(monkeypatch, capsys):
    await run_example(monkeypatch, "trigger_sequence", ["--settle", "0"])

    output = capsys.readouterr().out

    assert "Function: Set timing source" in output
    assert "source: SOURCE_GENERATOR_START" in output
    assert "Function: Set trigger arming period" in output
    assert "period: 200" in output
    assert "Function: Send manual trigger" in output
    assert "trigger_code: 1" in output
    assert "Function: Set trigger sequence" in output
    assert "instruction_count: 3" in output
    assert "Function: Start trigger sequence" in output
    assert "trigger_sequence_repeat: 1" in output


@pytest.mark.asyncio
@pytest.mark.unittest
async def test_waveform_output_prints_waveform_and_start_diagnostics(monkeypatch, capsys):
    await run_example(
        monkeypatch,
        "waveform_output",
        ["--samples", "4", "--repeat", "2", "--settle", "0"],
    )

    output = capsys.readouterr().out

    assert "Function: Clear programs" in output
    assert "Function: Set waveform" in output
    assert "rate: CLK1000Hz" in output
    assert "sample_count: 4" in output
    assert "repeat: 2" in output
    assert "offset_ms: 0.0" in output
    assert "period_ms: 0.0" in output
    assert "Function: Start waveform" in output
    assert "reset_on_completion: True" in output
