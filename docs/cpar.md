# CPAR+

CPAR+ support is exposed from `labbench_comm.devices.cpar`. The public surface
includes `CPARplusCentral`, CPAR+ enums, waveform instruction helpers, device
functions, and unsolicited message classes.

CPAR+ workflows can actuate pressure stimulation hardware. Before running
examples or sending start commands, verify the physical device, cuffs, pressure
supply, response device, stop controls, outlet selection, waveform program,
operator readiness, and local safety procedures. The library documents the
implemented communication behavior; it does not provide a safety certification
or replace device-specific operating procedures.

## Device Profile

`CPARplusCentral` targets CPAR+ devices with this identity:

| Field | Value |
| --- | --- |
| Manufacturer | `InventorsWay` |
| Device ID | `4` |
| Baudrate | `38400` |
| Device retry count | `3` |
| Display string | `CPAR+ Device` |

Use `identify_and_check()` before workflows that assume CPAR+-specific
functions. It executes the shared identification function and accepts only the
manufacturer and device ID shown above.

```python
from labbench_comm.protocols.bus_central import BusCentral
from labbench_comm.serial.async_serial_connection import AsyncSerialConnection
from labbench_comm.serial.connection import PySerialIO
import labbench_comm.devices.cpar as cpar

serial_io = PySerialIO(port="COM3", baudrate=38400)
connection = AsyncSerialConnection(serial_io)
bus = BusCentral(connection)
device = cpar.CPARplusCentral(bus)

async with device:
    await device.identify_and_check()
    count = await device.ping()
```

For the shared async lifecycle, framing, packet, retry, timeout, and callback
rules, see [Core Concepts](concepts.md).

## State And Callbacks

`CPARplusCentral` registers CPAR+ status and event messages. Status messages
update latest device state and pressure/rating fields, then invoke
`status_received` callbacks. Event messages invoke `event_received` callbacks.
Callback functions receive `(device, message)`.

| Callback list | Message class | Updated latest state |
| --- | --- | --- |
| `status_received` | `StatusMessage` | `state`, `actual_pressure_01`, `target_pressure_01`, `final_pressure_01`, `actual_pressure_02`, `target_pressure_02`, `final_pressure_02`, `response_connected`, `vas_is_low`, `vas_score`, `final_vas_score` |
| `event_received` | `EventMessage` | none |

Callbacks run from the async receive path. Keep them short; schedule slow work
into a queue or task from the callback.

```python
def on_status(device, message):
    print(device.state, device.actual_pressure_01, device.vas_score)

device.status_received.append(on_status)
```

`StatusMessage` state transitions also drive stimulation data capture. When the
central enters `DeviceState.STATE_STIMULATING`, it creates a new
`StimulationData` object. While the central remains in that state, each status
message adds one sample. When the state leaves `STATE_STIMULATING`,
`wait_for_stimulation_complete()` returns the collected data.

## Waveform Instructions

Waveform programs are built from `WaveformInstruction` records. Factory helpers
create the implemented instruction types:

| Factory | Operand | Argument units | Time units |
| --- | --- | --- | --- |
| `WaveformInstruction.increment(delta, time)` | `INC` | pressure ramp rate in `kPa/s` | seconds |
| `WaveformInstruction.decrement(delta, time)` | `DEC` | pressure ramp rate in `kPa/s` | seconds |
| `WaveformInstruction.step(pressure, time)` | `STEP` | target pressure in `kPa` | seconds |
| `WaveformInstruction.zero()` | `STEP` | `0.0 kPa` | `0.0 s` |
| `WaveformInstruction()` | `TRIG` | decoded as seconds when received | seconds |

`InstructionCodec` encodes each instruction into 6 bytes. Encoding uses a
100 Hz update rate, a maximum stimulating pressure of `100.0 kPa`, and a maximum
instruction time of `600.0 s`.

Important limits and validation:

- `InstructionCodec.INSTRUCTIONS_LENGTH` is `6`.
- `InstructionCodec.UPDATE_RATE` is `100.0`.
- `InstructionCodec.MAX_PRESSURE` is `100.0 kPa`.
- `InstructionCodec.MAX_TIME` is `600.0 s`.
- `STEP` pressure greater than `100.0 kPa` raises `ValueError`.
- Negative pressure values are clamped to `0.0 kPa`.
- Instruction times greater than `600.0 s` raise `ValueError`.
- Decode requires exactly 6 bytes and raises `ValueError` for `None` or a
  different length.

```python
program = cpar.SetWaveformProgram()
program.channel = 0
program.repeat = 10
program.instructions = [
    cpar.WaveformInstruction.step(50.0, 1.0),
    cpar.WaveformInstruction.step(0.0, 1.0),
]
await device.execute(program)
```

## Pressure Stimulation Workflow

Output-driving CPAR+ workflows can apply pressure through connected hardware.
Confirm the hardware setup and stop controls before executing this sequence.

1. Open the device and verify identity with `identify_and_check()`.
2. Clear existing waveform programs with `ClearWaveformPrograms()`.
3. Upload one or two waveform programs with `SetWaveformProgram()`.
4. Optionally call `start_ping()` before stimulation to maintain the CPAR+
   communication watchdog while the program runs.
5. Configure and execute `StartStimulation()`.
6. Await `wait_for_stimulation_complete(enter_timeout)` if the script needs the
   captured `StimulationData`.
7. Call `stop_ping()` after stimulation. Use `StopStimulation()` when software
   needs to request a stop.

```python
await device.execute(cpar.ClearWaveformPrograms())

program = cpar.SetWaveformProgram()
program.channel = 0
program.repeat = 1
program.instructions = [cpar.WaveformInstruction.increment(1.0, 100.0)]
await device.execute(program)

await device.start_ping()
try:
    start = cpar.StartStimulation()
    start.criterion = cpar.StopCriterion.STOP_CRITERION_ON_BUTTON_VAS
    start.outlet01 = cpar.DeviceChannelID.CH01
    start.outlet02 = cpar.DeviceChannelID.NONE
    start.override_rating = False
    start.external_trigger = False
    await device.execute(start)

    data = await device.wait_for_stimulation_complete(enter_timeout=0.5)
finally:
    await device.stop_ping()
```

`wait_for_stimulation_complete(enter_timeout)` waits first for
`STATE_STIMULATING` and then for a later status message that leaves that state.
It raises `RuntimeError` if stimulation does not start before `enter_timeout`.

`StimulationData` stores ordered samples from the current stimulation cycle. It
supports `len(data)`, `data.has_data`, list properties for pressure and VAS
series, a `time` axis with `0.05 s` spacing, and `as_dict()` for exporting the
series.

## Operating Mode And Cleanup

Use `SetOperatingMode()` to set the CPAR+ response-device operating mode:

```python
mode = cpar.SetOperatingMode()
mode.mode = cpar.OperatingMode.RESPONSE_ENABLED
await device.execute(mode)
```

`ClearWaveformPrograms()` clears uploaded waveform programs. `StopStimulation()`
sends the software stop function. Firmware error/NAK packets are surfaced by
the shared protocol layer as `FunctionNotAcknowledgedError`; CPAR+ error codes
are reported with `EcpError` names when known.

## Background Ping

`start_ping(interval=1.0)` starts an optional background task that repeatedly
calls `ping()` until `stop_ping()` is called. Calling `start_ping()` while the
task is already running is allowed and leaves the existing task in place.

The CPAR+ implementation uses this loop as a communication watchdog
dead-man mechanism during stimulation workflows: examples start it before
`StartStimulation()` and stop it after stimulation completes. Treat it as a
communication keepalive, not as a safety guarantee. If a background ping fails,
the loop logs a warning and continues until stopped or cancelled.

## Function Summary

All CPAR+ functions use the function code shown below. A zero-length response
means an ACK-style successful response with the original function code unless
noted otherwise. Functions with dynamic payloads rebuild their request packet in
`on_send()`, so set properties before calling `await device.execute(function)`.

| Function | Code | Request payload | Success response | Notes |
| --- | ---: | --- | --- | --- |
| `SetWaveformProgram` | `0x10` | channel byte, repeat byte, then `6 * n` encoded instructions | 1-byte CRC8-CCITT checksum | Uploads one waveform program for channel `0` or `1`; `channel` is clamped to `0..1`; `repeat` is at least `1`; at most 256 instructions are encoded; `is_response_valid()` compares actual and expected checksum. |
| `StartStimulation` | `0x11` | stop criterion, outlet 01, outlet 02, override-rating flag, external-trigger flag | ACK | Starts the uploaded waveform configuration. Defaults are VAS/button criterion, no outlets, no rating override, and no external trigger. |
| `StopStimulation` | `0x13` | none | ACK | Requests stimulation stop. Firmware can reject invalid stop timing or state. |
| `SetOperatingMode` | `0x20` | operating mode byte | ACK | Selects `OperatingMode.RESPONSE_ENABLED` or `OperatingMode.RESPONSE_DISABLED`. |
| `ClearWaveformPrograms` | `0x21` | none | ACK | Clears stored waveform programs. |

The shared `DeviceIdentification` (`0x01`) and `Ping` (`0x02`) functions are
not CPAR+-specific, but they are part of normal CPAR+ workflows.

## Message Summary

`CPARplusCentral` registers these public unsolicited messages. Message packet
codes are at or above `0x80`.

| Message | Code | Length | Payload purpose | Python properties |
| --- | ---: | ---: | --- | --- |
| `StatusMessage` | `0x80` | 22 | System state, status flags, update counter, stop condition, VAS rating, supply pressure, channel pressures, stop button | `system_state`, `system_state_binary`, `vas_connected`, `vas_is_low`, `power_on`, `compressor_running`, `start_possible`, `supply_pressure_low`, `system_status_binary`, `update_counter`, `stop_condition`, `vas_score`, `final_vas_score`, `supply_pressure`, `actual_pressure_01`, `actual_pressure_02`, `target_pressure_01`, `target_pressure_02`, `final_pressure_01`, `final_pressure_02`, `stop_pressed` |
| `EventMessage` | `0x81` | 1 | System event ID | `event` |

Status pressure units are kPa. `supply_pressure` scales a raw 12-bit field to
`0..1000 kPa`; stimulating pressures scale raw 12-bit fields to `0..100 kPa`.
VAS scores scale a raw byte to `0..10`. Invalid received message lengths raise
`InvalidMessageError` during message construction.

## Examples

The maintained CPAR+ examples are hardware workflows. They choose the first
serial port reported by pyserial, use baudrate `38400`, and can drive connected
pressure stimulation hardware:

- [stimulus_response.py](../examples/cpar/stimulus_response.py) uploads a ramp
  waveform, starts stimulation, waits for completion, and plots captured data.
- [temporal_summation.py](../examples/cpar/temporal_summation.py) uploads a
  repeated step waveform and plots captured data.
- [conditioned_pain_modulation.py](../examples/cpar/conditioned_pain_modulation.py)
  uploads programs for both channels before starting stimulation.
- [plotting.py](../examples/cpar/plotting.py) contains the plotting helper for
  `StimulationData`.

Run examples from the repository root after installing the package in editable
mode:

```bash
python -m pip install -e .[dev]
python examples/cpar/stimulus_response.py
```
