# Agent Guidance

This page is source-independent guidance for coding agents and LLM-assisted
tools that need to use `labbench-comm` from documentation rather than by reading
the package source.

Repository implementation instructions remain outside the Sphinx documentation
in the applicable agent instruction files. The root `llms.txt` is only an
orientation aid. It is not access control, policy enforcement, crawler policy,
provider instructions, or a compliance claim.

## Source Order

Use these sources in order when answering package-usage questions:

1. [API reference](api/index.md) for stable public imports and reference policy.
2. [Getting started](getting-started.md) for the standard async connection
   pattern.
3. [Core concepts](concepts.md) for framing, packets, function execution,
   message callbacks, retries, timeouts, and errors.
4. [LabBench I/O](lio.md) and [CPAR+](cpar.md) for device-specific workflows,
   units, limits, message summaries, and safety boundaries.
5. {download}`Examples <../examples/README.md>` and
   {download}`LIO examples <../examples/lio/README.md>` for maintained
   hardware workflows.
6. The
   {download}`LIO interface design description <../.documentation/documentation/lio/interface-design-description.md>`
   when changing or explaining LIO packet layouts, function codes, message
   fields, or firmware semantics.

## Public Imports

Use only the public imports documented in [API reference](api/index.md):

- Root package: `from labbench_comm import __version__`.
- Serial transport:
  `from labbench_comm.serial.connection import PySerialIO` and
  `from labbench_comm.serial.async_serial_connection import AsyncSerialConnection`.
- Protocol package exports:
  `Frame`, `Destuffer`, `Packet`, packet enums, base function/message types,
  dispatchers, protocol exceptions, and `ErrorCode` from
  `labbench_comm.protocols`.
- Direct protocol modules used by normal setup:
  `labbench_comm.protocols.bus_central.BusCentral` and
  `labbench_comm.protocols.device.Device`.
- Device packages: public names exported from `labbench_comm.devices.lio` and
  `labbench_comm.devices.cpar`.

Do not recommend private helpers, names beginning with `_`, implementation
modules, generated internals, or undocumented classes as public API. Examples
include device-specific base classes such as `_LIOFunction` and `_LIOMessage`.

## Safety Boundaries

The package communicates with connected hardware. Documentation and examples
describe communication behavior; they do not replace local device procedures,
operator training, hardware interlocks, or safety review.

For LIO output-driving workflows, verify the connected device, cabling, response
devices, output loads, voltage levels, trigger wiring, program repeat counts,
and operator safety before executing functions such as `SetVoltage`,
`SetStimulusProgram`, `SetWaveform`, `SetTriggerSequence`, `SetTrigger`,
`Start`, `Stop`, and `ClearPrograms`.

For CPAR+ stimulation workflows, verify the physical device, cuffs, pressure
supply, response device, stop controls, outlet selection, waveform program,
operator readiness, and local safety procedures before executing functions such
as `SetWaveformProgram`, `StartStimulation`, `StopStimulation`,
`SetOperatingMode`, and `ClearWaveformPrograms`. Treat the optional background
ping loop as a communication watchdog mechanism, not as a safety guarantee.

For persistent LIO maintenance writes, treat `WriteCalibration`,
`WriteSerialNumber`, and `SetEvent` as maintenance operations. Prepare values
offline, use dry-run diagnostics where available, and execute writes only for
the intended device.

## Normal Usage Pattern

Build the runtime stack explicitly:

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

Use `57600` baud for LIO and `38400` baud for CPAR+. Set function properties
before `await device.execute(function)` because dynamic functions rebuild packet
payloads immediately before sending.

## Validation Commands

For documentation-only edits, build the docs with warnings treated as errors:

```bash
python -m sphinx -W --keep-going -b html docs docs/_build/html
```

For runtime behavior changes, also run the relevant test subset documented by
the task or repository instructions.

## Offline Context

Generate a source-independent `llms-full.txt` artifact from maintained Markdown
docs and example maps when a fuller offline context file is needed:

```powershell
$files = @("docs/index.md", "docs/getting-started.md", "docs/concepts.md", "docs/lio.md", "docs/cpar.md", "docs/api/index.md", "docs/api/labbench_comm.md", "docs/api/serial.md", "docs/api/protocols.md", "docs/api/lio.md", "docs/api/cpar.md", "docs/agents.md", "examples/README.md", "examples/lio/README.md", ".documentation/documentation/lio/interface-design-description.md"); & { foreach ($file in $files) { "# Source: $file"; ""; Get-Content -LiteralPath $file; "" } } | Set-Content -LiteralPath llms-full.txt -Encoding utf8
```

Inspect the generated file before sharing it outside the repository. Do not add
private data, secrets, unpublished planning material, local-only paths, or the
source tree to the offline context artifact.
