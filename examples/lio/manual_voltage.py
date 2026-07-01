import argparse
import asyncio

import labbench_comm.devices.lio as lio

from common import (
    add_port_argument,
    attach_print_callbacks,
    clear_programs_fields,
    execute_with_diagnostics,
    open_lio,
    set_voltage_fields,
    stop_fields,
)


async def main() -> None:
    parser = argparse.ArgumentParser(description="Set a direct LIO output voltage.")
    add_port_argument(parser)
    parser.add_argument("--voltage", type=float, default=1.0)
    parser.add_argument("--hold", type=float, default=2.0)
    args = parser.parse_args()

    async with open_lio(args.port) as device:
        attach_print_callbacks(device)

        print(f"Setting voltage to {args.voltage:0.3f}V")
        voltage = lio.SetVoltage()
        voltage.voltage = args.voltage
        await execute_with_diagnostics(
            device,
            voltage,
            label="Set voltage",
            decoded_fields=set_voltage_fields,
        )

        await asyncio.sleep(args.hold)

        print("Stopping and clearing programs")
        stop = lio.Stop()
        stop.reset_programs = True
        await execute_with_diagnostics(
            device,
            stop,
            label="Stop output programs",
            decoded_fields=stop_fields,
        )
        await execute_with_diagnostics(
            device,
            lio.ClearPrograms(),
            label="Clear programs",
            decoded_fields=clear_programs_fields,
        )


if __name__ == "__main__":
    asyncio.run(main())
