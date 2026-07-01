# LIO Examples

These examples are hardware workflows for LabBench I/O devices. Run them from
the repository root after installing the package in editable mode:

```bash
python -m pip install -e .[dev]
python examples/lio/device_overview.py --port COM3
```

All examples accept `--port PORT`. When `--port` is omitted, the script uses
the first serial port reported by `pyserial`. The LIO examples open the device
at 57600 baud through the shared helper in `common.py`.

Use `--help` on any script to see the exact command-line syntax:

```bash
python examples/lio/read_inputs.py --help
```

## Safety

Several examples actuate connected hardware outputs or write persistent device
records. Verify the connected LIO device, cabling, response devices, output
loads, voltage levels, and operator safety before running output-driving or
persistent-write examples.

The output-driving examples are:

- `manual_voltage.py`
- `stimulus_program.py`
- `trigger_sequence.py`
- `waveform_output.py`

The persistent-write example is:

- `calibration_and_events.py`

## Common Diagnostics

Most diagnostic examples print packet-level information for each function they
send:

- function code
- request length and request packet bytes
- response length and response packet bytes
- function transmission time
- decoded request and response fields when the example provides them

If firmware rejects a command, the diagnostic helper prints the function
diagnostics before re-raising the exception.

## device_overview.py

Opens a LIO device, attaches message-print callbacks, pings the device, reads
device identification, checks compatibility with `LIOCentral`, and then listens
briefly for incoming messages.

Example:

```bash
python examples/lio/device_overview.py --port COM3 --listen 2
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--listen LISTEN` | `1.0` | Seconds to print incoming messages after identification. |

## interface_diagnostics.py

Runs identity, endianness, trigger-interface logic, and trigger-interface status
diagnostics. Reset is opt-in because it can interrupt device state.

Example:

```bash
python examples/lio/interface_diagnostics.py --port COM3 --low-level V3p3 --high-level V5p0 --logic Positive
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--low-level {Unconnected,V3p3,V5p0}` | `Unconnected` | Expected trigger-interface low-byte voltage level. |
| `--high-level {Unconnected,V3p3,V5p0}` | `Unconnected` | Expected trigger-interface high-byte voltage level. |
| `--logic {Positive,Negative}` | `Positive` | Trigger-interface logic convention. |
| `--reset-device` | disabled | Executes `Reset` after diagnostics and waits for reset recovery. |

## monitor_response_ports.py

Configures response-port requirements for response port 1, sets signal sample
periods for both response ports, then prints incoming status, signal, button,
trigger, threshold, analog, and event messages for the requested duration.

Example:

```bash
python examples/lio/monitor_response_ports.py --port COM3 --duration 30 --sample-period 200
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--duration DURATION` | `20.0` | Seconds to monitor incoming messages. |
| `--sample-period SAMPLE_PERIOD` | `200` | Raw sample-period value sent to `SetSignalSamplePeriod`. |

## response_port_diagnostics.py

Configures one response port and prints raw request/response diagnostics for
`SetRequiredDevices`, `SetTimingSource`, `SetTriggerArmingPeriod`,
`SetSignalSamplePeriod`, `SetIndicators`, and `SetTriggerLevel`.

`SetIndicators` and `SetTriggerLevel` are hardware-specific. They may NAK with
wrong-device errors unless the selected response port has compatible sensor
hardware.

Example:

```bash
python examples/lio/response_port_diagnostics.py --port COM3 --response-port RESPONSE_PORT01 --response-device DEVICE_RESPONSE_INPUT
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--response-port {RESPONSE_PORT01,RESPONSE_PORT02}` | `RESPONSE_PORT01` | Response port to configure. |
| `--response-device DEVICE_NAME` | `DEVICE_RESPONSE_INPUT` | Required response device for the selected port. Use `--help` for all enum names. |
| `--response-subclass SUBCLASS_NAME` | `DEVICE_SUBCLASS_NONE` | Required response-device subclass for the selected port. |
| `--timing-source SOURCE_NAME` | `SOURCE_GENERATOR_START` | Timing source for the selected response port. |
| `--sample-period SAMPLE_PERIOD` | `200` | Raw uint16 signal sample period. |
| `--arming-period ARMING_PERIOD` | `200` | Raw uint16 trigger arming period. |
| `--led-bitfield LED_BITFIELD` | `1` | Raw uint8 monochrome LED bitfield for `SetIndicators`. |
| `--indicator-duration INDICATOR_DURATION` | `250` | Raw uint32 indicator duration. |
| `--trigger-level TRIGGER_LEVEL` | `1` | Raw uint16 sensor trigger threshold. |

## read_inputs.py

Reads selected analog channels with diagnostics, reads trigger-interface status,
and listens for unsolicited input messages.

By default it reads a representative subset:

- `RES1_RATING`
- `RES1_DETECT`
- `TRIG_S13`
- `TRIG_S25`
- `SUPPLY_VOLTAGE`

Example:

```bash
python examples/lio/read_inputs.py --port COM3 --channel RES1_RATING --channel SUPPLY_VOLTAGE --listen 2
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--listen LISTEN` | `5.0` | Seconds to print input messages after reads. |
| `--channel CHANNEL` | representative subset | Analog channel enum name to query. Repeat to query multiple channels. |
| `--all-channels` | disabled | Query every current `AnalogChannel` member. |

Use `--help` for the complete `AnalogChannel` name list.

## manual_voltage.py

Sets a direct output voltage, waits for the requested hold time, then sends
`Stop` with program reset enabled and `ClearPrograms`. This example can actuate
connected hardware.

Example:

```bash
python examples/lio/manual_voltage.py --port COM3 --voltage 1.0 --hold 2
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--voltage VOLTAGE` | `1.0` | Direct output voltage requested from `SetVoltage`. The library function saturates values to its supported range. |
| `--hold HOLD` | `2.0` | Seconds to hold the output before stopping and clearing programs. |

## stimulus_program.py

Clears existing programs, uploads a fixed demonstration stimulus program, starts
it, and waits for unsolicited messages. The program uses `CLK1000Hz` and
contains set, increment, no-op, decrement, and set instructions. This example
can actuate connected hardware.

Example:

```bash
python examples/lio/stimulus_program.py --port COM3 --repeat 3 --settle 5
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--repeat REPEAT` | `1` | `Start.stimulus_program_repeat` value. |
| `--settle SETTLE` | `5.0` | Seconds to wait for messages after starting the program. |

## trigger_sequence.py

Configures response-port timing, sends a manual trigger, uploads a fixed trigger
sequence, starts it, and waits for messages. This example can actuate connected
trigger outputs.

Example:

```bash
python examples/lio/trigger_sequence.py --port COM3 --settle 5
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--settle SETTLE` | `5.0` | Seconds to wait for messages after starting the trigger sequence. |

## waveform_output.py

Clears existing programs, generates a sine waveform in memory, uploads it, starts
waveform output, and waits for messages. This example can actuate connected
hardware.

Example:

```bash
python examples/lio/waveform_output.py --port COM3 --samples 100 --amplitude 0.5 --repeat 3 --settle 5
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--samples SAMPLES` | `100` | Number of sine samples to generate before upload. |
| `--amplitude AMPLITUDE` | `0.5` | Sine amplitude used when generating sample values. |
| `--repeat REPEAT` | `3` | Waveform repeat count sent in `SetWaveform`. |
| `--settle SETTLE` | `5.0` | Seconds to wait for messages after starting waveform output. |

## calibration_and_events.py

Reads calibration and event records with diagnostics. It can also prepare or
execute persistent writes for calibration records, event records, and the serial
number. Persistent writes are dry-run only unless the matching write flag is
present.

Default reads:

- calibration records: `ID_RSP01_CALIBRATOR`, `ID_RSP02_CALIBRATOR`
- event records: `BUILD_EVENT`, `CALIBRATION_EVENT`

Read-only example:

```bash
python examples/lio/calibration_and_events.py --port COM3
```

Dry-run a serial-number write without sending it:

```bash
python examples/lio/calibration_and_events.py --port COM3 --serial-number 1234
```

Execute a serial-number write:

```bash
python examples/lio/calibration_and_events.py --port COM3 --serial-number 1234 --write-serial-number
```

Parameters:

| Option | Default | Description |
| --- | --- | --- |
| `--port PORT` | first serial port | Serial port to open. |
| `--calibrator CALIBRATOR` | both response-port calibrators | Calibration record to read. Repeat to read multiple records. |
| `--event-type EVENT_TYPE` | build and calibration events | Event record to read. Repeat to read multiple records. |
| `--write-calibration` | disabled | Executes `WriteCalibration`; without it, complete supplied calibration write values are dry-run only. |
| `--write-calibration-calibrator CALIBRATOR` | none | Calibrator ID for the prepared calibration write. |
| `--write-calibration-valid-marker VALUE` | none | Raw calibration valid-marker byte, for example `0xC9`. |
| `--write-calibration-ab VALUE` | none | Raw fixed-point Q12 integer for calibration coefficient `a`. |
| `--write-calibration-bb VALUE` | none | Raw fixed-point Q12 integer for calibration coefficient `b`. |
| `--write-calibration-maximum VALUE` | none | Raw uint16 maximum value for the calibration record. |
| `--write-calibration-checksum VALUE` | none | Raw calibration checksum byte. |
| `--write-event` | disabled | Executes `SetEvent`; without it, complete supplied event write values are dry-run only. |
| `--write-event-type EVENT_TYPE` | none | Event type for the prepared event write. |
| `--write-event-valid {true,false}` | none | Validity flag for the prepared event write. |
| `--write-event-id VALUE` | none | Raw uint32 event ID. |
| `--write-event-date YYYY-MM-DD` | none | Event date. |
| `--write-event-text TEXT` | none | Event text. |
| `--write-serial-number` | disabled | Executes `WriteSerialNumber`; without it, `--serial-number` is dry-run only. |
| `--serial-number VALUE` | none | Raw uint16 serial number for the prepared serial-number write. |

For calibration and event writes, the script requires all write fields to be
present before either dry-run output or execution. Use `--help` for the complete
enum name lists.
