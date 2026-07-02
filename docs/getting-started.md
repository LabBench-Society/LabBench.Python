# Getting Started

Install the package into the Python environment that will run your script:

```bash
python -m pip install labbench-comm
```

The import package is named `labbench_comm`. The public runtime API is asynchronous, so application code should run device operations inside an event loop.

## Open A Device

Create the four shared runtime layers explicitly: serial I/O, async connection, bus central, and device central.

```python
import asyncio

from labbench_comm.protocols.bus_central import BusCentral
from labbench_comm.protocols.functions.device_identification import DeviceIdentification
from labbench_comm.serial.async_serial_connection import AsyncSerialConnection
from labbench_comm.serial.connection import PySerialIO
import labbench_comm.devices.lio as lio


async def main() -> None:
    serial_io = PySerialIO(port="COM3", baudrate=57600)
    connection = AsyncSerialConnection(serial_io)
    bus = BusCentral(connection)
    device = lio.LIOCentral(bus)

    async with device:
        count = await device.ping()
        print("Ping:", count)


asyncio.run(main())
```

Use the baudrate expected by the concrete device. LIO uses `57600`; CPAR+ uses `38400`.

## Identify A Device

Use `identify_and_check()` when the workflow should stop if the connected device is not compatible with the selected central.

```python
async with device:
    await device.identify_and_check()
```

## Execute A Function

Create a function object, then execute it while the device is open. `execute()` waits for the matching response or raises a protocol exception.

```python
identification = DeviceIdentification()

async with device:
    await device.execute(identification)
    print(identification.device, identification.version)
```

For functions with writable properties, set the properties before calling `execute()`. Some device-specific functions drive hardware outputs. Review the device-specific examples and connected setup before running output-driving functions.

## Receive Messages

Concrete device centrals maintain callback lists for unsolicited messages. Register callbacks before opening the device when startup messages are important.

```python
def on_status(device, message):
    print(device.state)


device.status_received.append(on_status)

async with device:
    await device.ping()
```

Callbacks receive the device central and the parsed message. Keep callback work short because callbacks run from the incoming-data path.

## Close A Device

The async context manager closes the device when the block exits, including when an exception leaves the block. You can also manage the lifecycle explicitly:

```python
await device.open()
try:
    await device.ping()
finally:
    await device.close()
```

See [Core Concepts](concepts.md) for protocol details, timeout behavior, retries, and packet conventions.
