# Core Concepts

`labbench-comm` uses the same runtime stack for each supported device:

1. `PySerialIO` owns the pyserial port and exposes synchronous, non-blocking byte I/O.
2. `AsyncSerialConnection` opens and closes the serial transport, runs the background reader task, and feeds received bytes into a `Destuffer`.
3. `BusCentral` attaches the destuffer, frames outgoing packets, serializes request/response function execution, matches responses, enforces timeouts, and dispatches unsolicited messages.
4. A concrete `Device` central, such as `LIOCentral` or `CPARplusCentral`, registers the messages it understands, owns retry policy, exposes common helpers such as `ping()`, and keeps latest device state.

The standard construction pattern is explicit so callers can choose the serial port, baudrate, and device central:

```python
from labbench_comm.protocols.bus_central import BusCentral
from labbench_comm.serial.async_serial_connection import AsyncSerialConnection
from labbench_comm.serial.connection import PySerialIO
import labbench_comm.devices.lio as lio

serial_io = PySerialIO(port="COM3", baudrate=57600)
connection = AsyncSerialConnection(serial_io)
bus = BusCentral(connection)
device = lio.LIOCentral(bus)
```

## Connection Lifecycle

`PySerialIO.open()` opens the operating-system serial port with non-blocking reads. `PySerialIO.read_nonblocking()` returns `(0, b"")` when no bytes are available or the port is closed. `PySerialIO.write_bytes()` raises a serial error if pyserial reports a failed or partial write.

`AsyncSerialConnection` requires a `Destuffer` before it can open. In normal use, `BusCentral` creates the destuffer and attaches it to the connection during construction. `AsyncSerialConnection.open()` opens the underlying `SerialIO` and starts the reader task. `close()` cancels that reader task and closes the serial port.

Device centrals and bus centrals are async context managers. Prefer opening the concrete device central so retries, message registration, and device-level helpers are available through one object:

```python
async with device:
    count = await device.ping()
```

`Device.execute()` requires an open connection and raises `RuntimeError("Device is not open")` when called before `open()` or outside the async context manager. `BusCentral.execute()` has the same requirement at the bus layer and raises `RuntimeError("Connection is not open")`.

Closing the device central closes the bus and connection. Calling `close()` when already closed is allowed by the current connection and device lifecycle code.

## Frames And Destuffing

Frames wrap serialized packet bytes with DLE/STX/ETX markers:

- DLE is `0xFF`.
- STX is `0xF1`.
- ETX is `0xF2`.

`Frame.encode()` writes `DLE STX`, then the packet bytes, then `DLE ETX`. Payload bytes equal to DLE are escaped as `DLE DLE`. `Destuffer` performs the inverse operation on the incoming byte stream and invokes registered callbacks only when a complete frame is received.

Unexpected bytes before a start marker are ignored by the destuffer. Invalid marker sequences reset the destuffer state and discard the partial frame.

## Packets

`Packet` is the byte-level protocol container used inside frames. Packet code ranges are significant:

- Function request/response packets use codes below `0x80`.
- Unsolicited message packets use codes at or above `0x80`.
- Error/NAK packets use code `0x00`.

Short packets use a compact layout:

```text
code length payload...
```

Extended packets are used when the packet needs an address, a checksum, or a longer length encoding. The extended format byte records length encoding, checksum algorithm, and whether an address byte is present. Supported checksum modes are `ChecksumAlgorithmType.NONE`, `ChecksumAlgorithmType.ADDITIVE`, and `ChecksumAlgorithmType.CRC8CCITT`.

Addressing is enabled when `Packet.address` is non-zero. During function execution, `Device.current_address` is passed to `BusCentral.execute()` and then into the function request packet.

Numeric helpers such as `insert_uint16()`, `get_uint16()`, `insert_uint32()`, and `get_uint32()` are little-endian by default. Set `Packet.reverse_endianity = True` only for packet fields whose protocol definition requires reversed byte order.

## Function Execution

`DeviceFunction` represents a request/response exchange. A function owns a request `Packet`, a response `Packet`, and validation hooks for both sides of the exchange.

When `await device.execute(function)` is called:

1. `Device.execute()` verifies the device is open and applies the device retry count.
2. `BusCentral.execute()` serializes access with an async lock so only one request/response function is active at a time.
3. `BusCentral` calls `function.on_send()` immediately before serialization.
4. `function.get_request(address)` serializes the request packet.
5. `Frame.encode()` wraps the packet bytes and the connection writes the frame.
6. Incoming frames are parsed as packets. A function response with the active function code is passed to `function.set_response()`.
7. `function.on_received()` runs after response validation, then the waiting execute call completes.

The late `on_send()` call matters for dynamic functions. Some functions rebuild or populate their request packet from current properties immediately before transmission, so set function properties before calling `execute()`:

```python
function = lio.SetVoltage()
function.voltage = 1.0
await device.execute(function)
```

`Device.execute()` records `function.transmission_time` in milliseconds after a successful exchange.

## Messages And Callbacks

`DeviceMessage` represents a one-way packet, usually a status, event, signal, button, trigger, analog, threshold, or debug message depending on the concrete device. Device centrals register message prototypes with `BusCentral.add_message()`.

When an incoming packet has a code at or above `0x80`, `BusCentral` looks up the registered `MessageDispatcher`, creates the concrete message, calls `message.on_received()`, and dispatches it to the current message listener. Device centrals implement handlers such as `on_status_message()` and `on_event_message()`. Message classes tolerate listeners without a matching handler.

Concrete device centrals update their latest state in these handlers and then invoke callback lists. For example, supported centrals expose callback lists such as `status_received` and `event_received`; callbacks receive the device central and the message:

```python
def print_status(device, message):
    print(device.state)

device.status_received.append(print_status)

async with device:
    await device.ping()
```

Callbacks run from the async reader path. Keep callback work short; if a callback needs slow work, schedule it into a separate task or queue from the callback.

## Timeouts, Retries, And Errors

`BusCentral.timeout_ms` defaults to `500`. If a function response does not arrive before that timeout, `BusCentral.execute()` raises `PeripheralNotRespondingError`.

Concrete device centrals set retry policy through `Device.retries`. `Device.execute()` retries non-cancellation failures until the retry count is exhausted, then re-raises the last exception. `asyncio.CancelledError` is not swallowed.

If the device returns an error/NAK packet with code `0x00`, `BusCentral` reads the first payload byte as an error code, asks the device central for a human-readable error string, and raises `FunctionNotAcknowledgedError`.

`Device.ping()` is intentionally forgiving: it returns the ping counter on success and `-1` for non-cancellation failures. Use `execute()` directly when the caller needs exception details.

Malformed packets can raise packet exceptions during parsing. Packet format errors detected by `BusCentral` are ignored for that frame. Checksum mismatches are reported by `Packet.from_frame()` as `ChecksumError`.

Common exceptions from this layer include:

- `SerialConnectionError` when the serial port cannot be opened or pyserial reports a write failure.
- `SerialError` when a low-level write completes only partially.
- `SerialClosedError` when low-level serial writes are attempted on a closed `PySerialIO`.
- `RuntimeError` when a device or bus execute call is made before opening the connection.
- `PeripheralNotRespondingError` when a function response times out.
- `FunctionNotAcknowledgedError` when the device returns an error/NAK packet.
- `PacketFormatError` and `ChecksumError` when packet bytes cannot be parsed or validated.

## Identification

`Device.identify_and_check()` executes the shared `DeviceIdentification` function and passes the response to the concrete device central's `is_compatible()` method. LIO and CPAR+ centrals use this to verify manufacturer and device identifiers before higher-level workflows continue.

```python
async with device:
    await device.identify_and_check()
```

See the [API reference](api/index.md) for class-level details and the device pages for device-specific functions and messages.
