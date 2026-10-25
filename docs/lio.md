# LabBench I/O

LabBench I/O support is exposed from `labbench_comm.devices.lio`. The public
surface includes `LIOCentral`, LIO enums and helpers, device functions, and
unsolicited message classes.

The internal protocol authority for packet layouts, function codes, message
fields, and firmware semantics is
{download}`the LIO interface design description <../.documentation/documentation/lio/interface-design-description.md>`.
This page summarizes the implemented Python API and links to maintained
hardware examples.

## Device Profile

`LIOCentral` targets LabBench I/O devices with this identity:

| Field | Value |
| --- | --- |
| Manufacturer | `InventorsWay` |
| Device ID | `2` |
| Firmware compatibility | Major version `>= 2` |
| Baudrate | `57600` |
| Device retry count | `3` |
| Display string | `LabBench I/O` |

Use `identify_and_check()` before workflows that assume LIO-specific functions.
It executes the shared identification function and accepts only the manufacturer,
device ID, and firmware major version shown above.

```python
from labbench_comm.protocols.bus_central import BusCentral
from labbench_comm.serial.async_serial_connection import AsyncSerialConnection
from labbench_comm.serial.connection import PySerialIO
import labbench_comm.devices.lio as lio

serial_io = PySerialIO(port="COM3", baudrate=57600)
connection = AsyncSerialConnection(serial_io)
bus = BusCentral(connection)
device = lio.LIOCentral(bus)

async with device:
    await device.identify_and_check()
    count = await device.ping()
```

For the shared async lifecycle, framing, packet, retry, timeout, and callback
rules, see [Core Concepts](concepts.md).

## State And Callbacks

`LIOCentral` registers LIO status, event, signal, button, trigger, analog input,
and threshold messages. Message handlers update latest state where the central
keeps state, then invoke callback lists. Callback functions receive
`(device, message)`.

| Callback list | Message class | Updated latest state |
| --- | --- | --- |
| `status_received` | `StatusMessage` | `state`, `port01`, `port01_subclass`, `port02`, `port02_subclass`, `power`, `error`; clears port signal fields when a port reports `DEVICE_NONE` |
| `event_received` | `EventMessage` | none |
| `signal_received` | `SignalMessage` | For `RESPONSE_PORT01`: `value01`, `signal01`, `range01`, `a01`, `b01`, `voltage01`, `target01`, `target01_low_limit`, `target01_high_limit`; for `RESPONSE_PORT02`: matching `*02` fields |
| `button_received` | `ButtonMessage` | none |
| `analog_input_received` | `AnalogInputMessage` | none |
| `trigger_received` | `TriggerMessage` | none |
| `threshold_received` | `ThresholdMessage` | none |

Callbacks run from the async receive path. Keep them short; schedule slow work
into a queue or task from the callback.

```python
def on_status(device, message):
    print(device.state, device.power, device.error)

device.status_received.append(on_status)
```

## Read Workflows

The read-only workflows do not intentionally drive LIO outputs, but they still
communicate with connected hardware.

- Identity and liveness: use `await device.identify_and_check()` and
  `await device.ping()`.
- Endianness: execute `lio.GetEndianness()` and read `endian_marker`; the
  implemented firmware marker is `1`.
- Analog channels: execute `lio.GetAnalogSignal()`, set `channel` to an
  `AnalogChannel`, and read the raw `uint16` `value`.
- Interface status: execute `lio.GetInterfaceStatus()` and read
  `low_byte_level`, `high_byte_level`, `valid`, and `logic`.
- Response-port state: append callbacks for status, signal, button, trigger,
  threshold, analog input, and event messages, then keep the device context open
  while the firmware emits messages.
- Calibration records: execute `lio.ReadCalibration()`, set `calibrator`, and
  read `valid_marker`, `a`, `ab`, `b`, `bb`, `maximum`, and `checksum`.
- Event records: execute `lio.GetEvent()`, set `device_event`, and read
  `valid`, `event_id`, `date`, and `text`.

Maintained examples:

- [device_overview.py](../examples/lio/device_overview.py) identifies the
  device, checks compatibility, pings, and prints messages.
- [read_inputs.py](../examples/lio/read_inputs.py) reads analog channels,
  reads interface status, and listens for input messages.
- [monitor_response_ports.py](../examples/lio/monitor_response_ports.py)
  configures response-port monitoring and prints incoming messages.
- [interface_diagnostics.py](../examples/lio/interface_diagnostics.py) runs
  identity, endianness, interface logic, and interface status diagnostics.
- [response_port_diagnostics.py](../examples/lio/response_port_diagnostics.py)
  exercises response-port configuration functions with packet diagnostics.
- [calibration_and_events.py](../examples/lio/calibration_and_events.py) reads
  calibration and event records, and can dry-run persistent writes.

## Output-Driving Workflows

Output-driving functions can actuate connected hardware. Verify the physical
device, cabling, response devices, output loads, voltage levels, trigger wiring,
program repeat counts, and operator safety before executing these workflows.
Use `Stop` and `ClearPrograms` as cleanup steps when a workflow drives outputs.

- Direct voltage: create `lio.SetVoltage()`, set `voltage`, then execute it.
  The library saturates requested voltage to `-10.0..+10.0 V` before encoding.
- Stimulus programs: create `lio.SetStimulusProgram(rate)`, append `set`,
  `inc`, `dec`, and `nop` instructions, execute the upload, then execute
  `lio.Start()` with the matching `rate` and desired repeat fields.
- Waveform output: create `lio.SetWaveform()`, set `rate`, `repeat`, `offset`,
  `period`, and normalized float `samples`, execute the upload, then execute
  `lio.Start()`.
- Trigger sequences: create `lio.SetTriggerSequence()`, set `rate`, add
  `TriggerInstruction` records, optionally set a default manual trigger state
  with `lio.SetTrigger()`, then execute `lio.Start()`.
- Start/stop: `lio.Start()` selects trigger source, update rate, completion
  behavior, trigger-sequence repeats, and stimulus-program repeats. `lio.Stop()`
  stops active generation; set `reset_programs` when the firmware should reset
  program state.
- Clear programs: `lio.ClearPrograms()` clears stored output programs.

Maintained output examples:

- [manual_voltage.py](../examples/lio/manual_voltage.py)
- [stimulus_program.py](../examples/lio/stimulus_program.py)
- [trigger_sequence.py](../examples/lio/trigger_sequence.py)
- [waveform_output.py](../examples/lio/waveform_output.py)

## Persistent Maintenance Writes

`WriteCalibration`, `WriteSerialNumber`, and `SetEvent` write persistent device
records. Treat them as maintenance operations, not normal data acquisition.
Prepare values offline, use dry-run diagnostics first where available, and
execute writes only for the intended device.

The [calibration_and_events.py](../examples/lio/calibration_and_events.py)
example is dry-run by default for persistent writes. It sends write functions
only when the matching write flag is present.

## Units, Scaling, And Limits

| Area | Implemented behavior |
| --- | --- |
| Numeric byte order | LIO packet fields are little-endian unless a shared packet helper is explicitly configured otherwise. |
| Direct voltage | `SetVoltage.voltage` is saturated to `-10.0..+10.0 V`; `0 V` encodes near the unsigned 32-bit midpoint. |
| Stimulus instruction values | `SET` values are volts saturated to `-10.0..+10.0 V`; `INC` and `DEC` arguments are voltage change per millisecond converted using the function's `UpdateRate`. |
| Stimulus instruction duration | Duration is milliseconds in the Python API and is converted to update cycles using the function's `UpdateRate`; encoded cycles are saturated to `0..65535`. |
| Stimulus program length | The library encodes at most 256 instructions; each instruction is 7 bytes. |
| Trigger sequence duration | Duration is milliseconds in the Python API and is converted to update cycles using the sequence `rate`; encoded cycles are saturated to `1..65535`. |
| Trigger sequence length | The library encodes at most 128 trigger records; each record is 5 bytes. |
| Waveform samples | Samples are normalized floats clipped to `-1.0..+1.0` and encoded as signed 12-bit-scale values in `-4095..4095`. |
| Waveform sample count | `SetWaveform.on_send()` raises `ValueError` above 1000 samples. |
| Waveform timing fields | `period` and `offset` are milliseconds converted to samples; values above `65535` samples raise `ValueError`. A nonzero period must be long enough for `offset + len(samples)`. |
| Calibration coefficients | Calibration `a` and `b` use raw signed 32-bit Q12 values; public float properties divide by `4096`. |
| Signal and threshold normalized value | `value` is `signal / range`, clipped to `0.0..1.0`; if range is `0`, value is `0.0`. |
| Signal, threshold, and analog voltage | `voltage` is computed as `a * signal / 1023.0 + b`. |
| Button and trigger time | Message time is raw ticks divided by ticks-per-millisecond; if the divisor is `0`, time is `0`. |

`SetInterfaceLogic` raises `ValueError` when asked to use
`VoltageLevel.Invalid` for either byte level. `SetWaveform.on_send()` raises
`ValueError` for the waveform limits listed above. Firmware NAK/error responses
are surfaced as `FunctionNotAcknowledgedError` by the shared protocol layer; LIO
error codes are reported with `EcpError` names when known.

## Function Summary

All LIO functions use the function code shown below. An `ACK` response means a
successful zero-length response with the original function code. Functions with
dynamic payloads rebuild their request packet in `on_send()`, so set properties
before calling `await device.execute(function)`.

| Function | Code | Request payload | Success response | Notes |
| --- | ---: | --- | --- | --- |
| `GetEndianness` | `0x03` | none | 2-byte endian marker | Marker is exposed as `endian_marker`. |
| `SetIndicators` | `0x12` | response port, LED bitfield, duration | ACK | Requires compatible response hardware. |
| `SetStimulusProgram` | `0x13` | `7 * n` instruction records | ACK | Up to 256 encoded instructions; uses CRC8 request checksum; upload only, start separately. |
| `SetTriggerSequence` | `0x14` | `5 * n` trigger records | ACK | Up to 128 encoded records; uses CRC8 request checksum; upload only, start separately. |
| `SetWaveform` | `0x15` | repeat, offset, period, signed sample values | ACK | Up to 1000 samples; uses CRC8 request checksum; raises `ValueError` for library timing/sample limits. |
| `Start` | `0x16` | trigger source, update rate, completion flags, trigger and stimulus repeat counts | ACK | Starts loaded waveform/program/trigger output according to configured fields. |
| `SetTrigger` | `0x17` | trigger/stimulus-trigger bitfield and trigger code | ACK | Sets the manual/default trigger state. |
| `SetVoltage` | `0x18` | 4-byte encoded direct voltage | ACK | Saturates to `-10.0..+10.0 V`; firmware can reject while a program is active. |
| `ClearPrograms` | `0x19` | none | ACK | Clears stored output programs. |
| `Stop` | `0x20` | reset-programs flag | ACK | Stops active generation; can request program reset. |
| `SetRequiredDevices` | `0x21` | required device and subclass for ports 01 and 02 | ACK | Used to declare expected response-port devices. |
| `SetTimingSource` | `0x22` | response port and timing source | ACK | Configures measurement timing source for a response port. |
| `SetTriggerArmingPeriod` | `0x23` | response port and raw `uint16` arming period | ACK | Requires compatible trigger or sensor hardware. |
| `SetSignalSamplePeriod` | `0x24` | response port and raw `uint16` sample period | ACK | Firmware validates supported response device and sample-period range. |
| `GetAnalogSignal` | `0x25` | analog channel | 2-byte raw ADC value | Value is exposed as raw `uint16`. |
| `SetTriggerLevel` | `0x32` | response port and raw `uint16` trigger level | ACK | Requires compatible sensor hardware. |
| `WriteSerialNumber` | `0x40` | raw `uint16` serial number | ACK | Persistent EEPROM write; in-memory identity may not reflect the new value until reset or power cycle. |
| `WriteCalibration` | `0x41` | calibrator ID, valid marker, Q12 `a`, Q12 `b`, maximum, checksum | ACK | Persistent EEPROM write; use only with prepared calibration data. |
| `ReadCalibration` | `0x42` | calibrator ID | 12-byte calibration record | Exposes valid marker, Q12 raw fields, float `a`/`b`, maximum, and checksum. |
| `GetEvent` | `0x46` | event type | 73-byte event record | Exposes valid flag, event ID, date, and 64-byte text field. |
| `SetEvent` | `0x47` | event type plus 73-byte event record | ACK | Persistent EEPROM write or invalidation. |
| `Reset` | `0x48` | none | ACK, then firmware reset path | Can interrupt active state; examples make reset opt-in. |
| `SetInterfaceLogic` | `0x49` | low-byte level, high-byte level, logic | ACK | Rejects `VoltageLevel.Invalid` in the Python setter. |
| `GetInterfaceStatus` | `0x50` | none | 4-byte interface status | Exposes measured levels, validity, and logic. |

The shared `DeviceIdentification` (`0x01`) and `Ping` (`0x02`) functions are
not LIO-specific, but they are part of normal LIO workflows.

## Message Summary

`LIOCentral` registers these public unsolicited messages. Message packet codes
are at or above `0x80`.

| Message | Code | Length | Payload purpose | Python properties |
| --- | ---: | ---: | --- | --- |
| `StatusMessage` | `0x80` | 7 | Device state, response-port device/subclass, power flag, system error | `state`, `port01`, `port01_subclass`, `port02`, `port02_subclass`, `power`, `error` |
| `EventMessage` | `0x81` | 1 | System event ID | `event` |
| `SignalMessage` | `0x90` | 21 | Response-port signal, calibration, range, target, high limit, low limit | `port`, `device`, `sub_class`, `signal`, `a`, `b`, `range`, `value`, `target`, `high_limit`, `low_limit`, `voltage` |
| `ButtonMessage` | `0x91` | 10 | Response-port button ID, state, and timestamp | `port`, `device`, `sub_class`, `button`, `state`, `time` |
| `TriggerMessage` | `0x93` | 9 | Response-port trigger code and timestamp | `port`, `device`, `sub_class`, `trigger_code`, `time` |
| `AnalogInputMessage` | `0x94` | 13 | Analog pin signal, calibration, and range | `pin`, `signal`, `a`, `b`, `range`, `value`, `voltage` |
| `ThresholdMessage` | `0x95` | 19 | Response-port threshold signal, calibration, range, and response time | `port`, `device`, `sub_class`, `signal`, `a`, `b`, `range`, `response_time`, `value`, `voltage` |

The IDD also documents firmware-defined `DEVICE_CHANGED_MSG` (`0x92`) and
`PRINTF_MSG` (`0xFF`). They are not exposed as public LIO message classes or
registered by `LIOCentral` in the current Python package.

## Examples

The maintained LIO example index is
{download}`examples/lio/README.md <../examples/lio/README.md>`. All examples accept
`--port PORT`; when omitted, they use the first serial port reported by
pyserial. Run examples from the repository root after installing the package in
editable mode:

```bash
python -m pip install -e .[dev]
python examples/lio/device_overview.py --port COM3
```


## DINPUT triggering and response timing

Use `Start.trigger = InputTriggerSource.TRIG_INTERFACE_PORT` (5) for stimulus
programs, waveforms or trigger sequences. Select
`SetTimingSource.source = TimingSource.SOURCE_INTERFACE` (4) independently on each
response port. Accepted DINPUT edges produce `EventID.EVT_INTERFACE_TRIGGER_ACTIVE`
(12); TRIG IN retains event 4.

Both inputs accept rising edges immediately and suppress further edges independently
for 20 ms. Ignored edges do not extend this interval or reset response timing. A new
rising edge is required afterward; a held HIGH does not retrigger. STOP, START and
automatic rearming retain the interval. Input polarity is independent of interface
output logic. The 1 ms trigger-to-ACTIVE requirement needs hardware verification;
the deadband does not add a 20 ms delay to an accepted trigger.

Deploy this library with DINPUT-capable firmware. Older firmware can reject source
5; older libraries cannot decode event 12. The major-version check alone does not
guarantee support, and no fallback to TRIG IN occurs. `TimingSource.SOURCE_EOL`
is a sentinel, not a selectable source, and now has value 5.
