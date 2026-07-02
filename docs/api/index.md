# API Reference

This section documents the public Python API for `labbench_comm`.

The stable public entry points are the imports documented on these API pages.
Prefer package-level imports where the package exposes a symbol in `__all__`.
Direct module imports are public only when this inventory names them, such as the
serial transport classes and the protocol bus/device base classes used by the
quick start.

Implementation modules, private helpers, and names beginning with `_` are not
public API unless a reference page explicitly documents them as public. Examples
include device-specific base classes such as `_LIOFunction` and `_LIOMessage`,
internal codecs that are not package exports, and utility checksum modules.

## Public Import Inventory

| Area | Stable imports |
| --- | --- |
| Root package | `labbench_comm.__version__` |
| Serial transport | `labbench_comm.serial.connection.PySerialIO`, `labbench_comm.serial.async_serial_connection.AsyncSerialConnection` |
| Protocol package | `labbench_comm.protocols.Frame`, `Destuffer`, `Packet`, packet enums, base function/message types, dispatchers, protocol exceptions, and `ErrorCode` |
| Protocol direct modules | `labbench_comm.protocols.bus_central.BusCentral`, `labbench_comm.protocols.device.Device` |
| LabBench I/O | Public names exported from `labbench_comm.devices.lio` |
| CPAR+ | Public names exported from `labbench_comm.devices.cpar` |

## Reference Policy

When adding or expanding API reference pages, document the following details for
each public class, function, message, enum, or helper:

- Stable import path and whether package-level import is preferred.
- Purpose and relationship to the serial, protocol, or device layer.
- Constructor arguments, required types, defaults, and units.
- Key properties and mutable state that callers may read or configure.
- Public methods, return values, async behavior, and context-manager behavior.
- Packet, voltage, pressure, timing, count, and scaling units where applicable.
- Default baud rates, retry counts, timeouts, checksum behavior, and address use.
- Side effects, including serial port I/O, hardware output actuation, callbacks,
  background tasks, and state updates.
- Expected exceptions and error/NAK behavior.
- Related examples or workflow pages that show normal use.

Generated autodoc output supplements this policy with signatures and member
names. It does not make undocumented private helpers public.

```{toctree}
:maxdepth: 2

labbench_comm
serial
protocols
cpar
lio
```
