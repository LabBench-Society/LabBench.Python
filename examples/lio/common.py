import argparse
from collections.abc import Callable, Iterable, Mapping
from contextlib import asynccontextmanager
from typing import Any

import serial.tools.list_ports

from labbench_comm.protocols.bus_central import BusCentral
from labbench_comm.protocols.device_function import DeviceFunction
from labbench_comm.protocols.packet import Packet
from labbench_comm.serial.async_serial_connection import AsyncSerialConnection
from labbench_comm.serial.connection import PySerialIO
import labbench_comm.devices.lio as lio


BAUDRATE = 57600
DecodedFields = (
    Mapping[str, Any]
    | Iterable[tuple[str, Any]]
    | Callable[[DeviceFunction], Mapping[str, Any] | Iterable[tuple[str, Any]]]
)


def add_port_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--port",
        default=None,
        help="Serial port to use. Defaults to the first available serial port.",
    )


def get_serial_port(port: str | None = None) -> str:
    if port:
        return port

    ports = list(serial.tools.list_ports.comports())
    if not ports:
        raise RuntimeError("No serial ports available")

    return ports[0].device


def create_lio(port: str | None = None) -> lio.LIOCentral:
    serial_io = PySerialIO(
        port=get_serial_port(port),
        baudrate=BAUDRATE,
    )
    connection = AsyncSerialConnection(serial_io)
    return lio.LIOCentral(BusCentral(connection))


@asynccontextmanager
async def open_lio(port: str | None = None):
    device = create_lio(port)
    await device.open()
    try:
        yield device
    finally:
        await device.close()


def attach_print_callbacks(device: lio.LIOCentral) -> None:
    device.status_received.append(print_status)
    device.event_received.append(print_event)
    device.signal_received.append(print_signal)
    device.button_received.append(print_button)
    device.trigger_received.append(print_trigger)
    device.threshold_received.append(print_threshold)
    device.analog_input_received.append(print_analog_input)


def packet_hex(packet: Packet) -> str:
    return packet.to_bytes().hex(" ")


def print_function_diagnostics(
    function: DeviceFunction,
    *,
    label: str | None = None,
    decoded_fields: DecodedFields | None = None,
) -> None:
    request = function.request
    response = function.response

    print(f"Function: {label or str(function)}")
    print(f"Code: 0x{function.code:02X}")
    print(f"Request length: {request.length}")
    print(f"Request packet: {packet_hex(request)}")
    print(f"Response length: {response.length}")
    print(f"Response packet: {packet_hex(response)}")
    print(f"Transmission time: {function.transmission_time} ms")

    fields = _resolve_decoded_fields(function, decoded_fields)
    if fields is not None:
        print("Decoded fields:")
        _print_decoded_fields(fields, indent=2)


def clear_programs_fields(function: lio.ClearPrograms) -> dict[str, Any]:
    return {
        "request": {"empty": function.request.empty},
        "response": {"empty": function.response.empty},
    }


def set_voltage_fields(function: lio.SetVoltage) -> dict[str, Any]:
    return {
        "request": {"voltage": function.voltage},
        "response": {"empty": function.response.empty},
    }


def stop_fields(function: lio.Stop) -> dict[str, Any]:
    return {
        "request": {"reset_programs": function.reset_programs},
        "response": {"empty": function.response.empty},
    }


def start_fields(function: lio.Start) -> dict[str, Any]:
    return {
        "request": {
            "trigger": function.trigger.name,
            "rate": function.rate.name,
            "reset_on_completion": function.reset_on_completion,
            "restart_on_completion": function.restart_on_completion,
            "trigger_sequence_repeat": function.trigger_sequence_repeat,
            "stimulus_program_repeat": function.stimulus_program_repeat,
        },
        "response": {"empty": function.response.empty},
    }


def stimulus_program_fields(function: lio.SetStimulusProgram) -> dict[str, Any]:
    return {
        "request": {
            "rate": function.rate.name,
            "instruction_count": function.number_of_instructions,
            "instructions": {
                str(index): {
                    "type": instruction.instruction_type.name,
                    "argument": instruction.argument,
                    "duration_ms": instruction.duration,
                }
                for index, instruction in enumerate(
                    function.instructions[: function.number_of_instructions]
                )
            },
        },
        "response": {"empty": function.response.empty},
    }


def waveform_fields(function: lio.SetWaveform) -> dict[str, Any]:
    return {
        "request": {
            "rate": function.rate.name,
            "repeat": function.repeat,
            "sample_count": len(function.samples),
            "waveform_length_ms": function.waveform_length,
            "offset_ms": function.offset,
            "offset_samples": function.offset_in_samples,
            "period_ms": function.period,
            "period_samples": function.period_in_samples,
        },
        "response": {"empty": function.response.empty},
    }


def trigger_fields(function: lio.SetTrigger) -> dict[str, Any]:
    return {
        "request": {
            "trigger": function.trigger,
            "stimulus_trigger": function.stimulus_trigger,
            "trigger_code": function.trigger_code,
        },
        "response": {"empty": function.response.empty},
    }


def trigger_sequence_fields(function: lio.SetTriggerSequence) -> dict[str, Any]:
    return {
        "request": {
            "rate": function.rate.name,
            "instruction_count": function.number_of_instructions,
            "instructions": {
                str(index): {
                    "code": trigger.code,
                    "trigger_out": trigger.trigger_out,
                    "stimulus_trigger_out": trigger.stimulus_trigger_out,
                    "duration_ms": trigger.duration,
                }
                for index, trigger in enumerate(
                    function.triggers[: function.number_of_instructions]
                )
            },
        },
        "response": {"empty": function.response.empty},
    }


def timing_source_fields(function: lio.SetTimingSource) -> dict[str, Any]:
    return {
        "request": {"port": function.port.name, "source": function.source.name},
        "response": {"empty": function.response.empty},
    }


def sample_period_fields(function: lio.SetSignalSamplePeriod) -> dict[str, Any]:
    return {
        "request": {"port": function.port.name, "period": function.period},
        "response": {"empty": function.response.empty},
    }


async def execute_with_diagnostics(
    device: lio.LIOCentral,
    function: DeviceFunction,
    *,
    label: str | None = None,
    decoded_fields: DecodedFields | None = None,
) -> None:
    try:
        await device.execute(function)
    except Exception:
        print_function_diagnostics(
            function,
            label=label,
            decoded_fields=decoded_fields,
        )
        raise

    print_function_diagnostics(
        function,
        label=label,
        decoded_fields=decoded_fields,
    )


def _resolve_decoded_fields(
    function: DeviceFunction,
    decoded_fields: DecodedFields | None,
) -> Mapping[str, Any] | Iterable[tuple[str, Any]] | None:
    if decoded_fields is None:
        return None

    if callable(decoded_fields):
        return decoded_fields(function)

    return decoded_fields


def _print_decoded_fields(
    fields: Mapping[str, Any] | Iterable[tuple[str, Any]],
    *,
    indent: int,
) -> None:
    for name, value in _field_items(fields):
        prefix = " " * indent
        if isinstance(value, Mapping):
            print(f"{prefix}{name}:")
            _print_decoded_fields(value, indent=indent + 2)
        else:
            print(f"{prefix}{name}: {value}")


def _field_items(fields: Mapping[str, Any] | Iterable[tuple[str, Any]]):
    if isinstance(fields, Mapping):
        return fields.items()

    return fields


def print_status(device: lio.LIOCentral, msg: lio.StatusMessage) -> None:
    print(
        f"STATUS state={msg.state.name:<18} "
        f"port1={msg.port01.name:<18} "
        f"port2={msg.port02.name:<18} "
        f"power={msg.power} "
        f"error={msg.error.name}"
    )


def print_event(device: lio.LIOCentral, msg: lio.EventMessage) -> None:
    print(f"EVENT {msg.event.name}")


def print_signal(device: lio.LIOCentral, msg: lio.SignalMessage) -> None:
    print(
        f"SIGNAL port={msg.port.name:<15} "
        f"device={msg.device.name:<18} "
        f"value={msg.value:0.3f} "
        f"voltage={msg.voltage:0.3f}V "
        f"target={msg.target:0.3f}"
    )


def print_button(device: lio.LIOCentral, msg: lio.ButtonMessage) -> None:
    print(
        f"BUTTON port={msg.port.name:<15} "
        f"button={msg.button} "
        f"state={msg.state} "
        f"time={msg.time}ms"
    )


def print_trigger(device: lio.LIOCentral, msg: lio.TriggerMessage) -> None:
    print(
        f"TRIGGER port={msg.port.name:<15} "
        f"code={msg.trigger_code} "
        f"time={msg.time}ms"
    )


def print_threshold(device: lio.LIOCentral, msg: lio.ThresholdMessage) -> None:
    print(
        f"THRESHOLD port={msg.port.name:<15} "
        f"value={msg.value:0.3f} "
        f"response_time={msg.response_time}ms"
    )


def print_analog_input(device: lio.LIOCentral, msg: lio.AnalogInputMessage) -> None:
    print(
        f"ANALOG pin={msg.pin} "
        f"value={msg.value:0.3f} "
        f"voltage={msg.voltage:0.3f}V"
    )
