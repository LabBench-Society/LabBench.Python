# `labbench_comm.protocols`

The protocol layer contains frame stuffing, packet parsing, request/response
coordination, base function/message types, dispatchers, and protocol exceptions.

## Public Package Imports

These names are exported from `labbench_comm.protocols`:

| Name | Purpose |
| --- | --- |
| `Frame` | DLE/STX/ETX frame encoding. |
| `Destuffer` | Incremental frame decoder for byte streams. |
| `Packet` | Compact and extended LabBench packet encoder/decoder. |
| `LengthEncodingType` | Packet length encoding enum. |
| `ChecksumAlgorithmType` | Packet checksum algorithm enum. |
| `DeviceFunction` | Base class for request/response device functions. |
| `DeviceMessage` | Base class for unsolicited device messages. |
| `FunctionDispatcher` | Creates function instances from packets. |
| `MessageDispatcher` | Creates message instances from packets. |
| `PacketFormatError` | Raised for invalid packet layout or contents. |
| `InvalidMessageError` | Raised when a packet cannot be decoded as a message. |
| `InvalidMasterRequestError` | Raised for invalid master request packets. |
| `InvalidSlaveResponseError` | Raised for invalid slave response packets. |
| `PeripheralNotRespondingError` | Raised when a request times out. |
| `FunctionNotAcknowledgedError` | Raised when a device returns an error/NAK packet. |
| `IncompatibleDeviceError` | Raised when identification does not match a device class. |
| `ErrorCode` | Common protocol error codes. |

## Public Direct Module Imports

The bus coordinator and generic device base class are public direct-module
imports:

```python
from labbench_comm.protocols.bus_central import BusCentral
from labbench_comm.protocols.device import Device
```

## Generated Reference

```{eval-rst}
.. automodule:: labbench_comm.protocols
   :members:
   :undoc-members:
```

```{eval-rst}
.. autoclass:: labbench_comm.protocols.bus_central.BusCentral
   :members:
   :undoc-members:
```

```{eval-rst}
.. autoclass:: labbench_comm.protocols.device.Device
   :members:
   :undoc-members:
```
