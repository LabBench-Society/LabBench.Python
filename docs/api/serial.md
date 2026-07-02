# `labbench_comm.serial`

The serial layer provides the concrete pyserial-backed I/O object and the async
connection wrapper used by the protocol bus.

`labbench_comm.serial` does not currently re-export public names from its package
`__init__`. Use the direct module imports below.

## Public Imports

| Import path | Purpose |
| --- | --- |
| `labbench_comm.serial.connection.PySerialIO` | pyserial-backed `SerialIO` implementation with non-blocking reads and checked writes. |
| `labbench_comm.serial.async_serial_connection.AsyncSerialConnection` | Async lifecycle, background reader task, destuffer attachment, and async writes. |

```{eval-rst}
.. autoclass:: labbench_comm.serial.connection.PySerialIO
   :members:
   :undoc-members:
```

```{eval-rst}
.. autoclass:: labbench_comm.serial.async_serial_connection.AsyncSerialConnection
   :members:
   :undoc-members:
```
