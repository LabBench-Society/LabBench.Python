import argparse
import asyncio
from collections.abc import Callable
from enum import IntEnum

from labbench_comm.protocols.functions.device_identification import DeviceIdentification
import labbench_comm.devices.lio as lio

from common import add_port_argument, execute_with_diagnostics, open_lio


RESET_RECOVERY_SECONDS = 5


def enum_parser(
    enum_type: type[IntEnum],
    *,
    exclude: set[IntEnum] | None = None,
) -> Callable[[str], IntEnum]:
    excluded = exclude or set()
    values = {member.name: member for member in enum_type if member not in excluded}

    def parse(value: str) -> IntEnum:
        try:
            return values[value]
        except KeyError as exc:
            choices = ", ".join(values)
            raise argparse.ArgumentTypeError(
                f"invalid {enum_type.__name__} {value!r}; choose one of: {choices}"
            ) from exc

    return parse


def enum_metavar(enum_type: type[IntEnum], *, exclude: set[IntEnum] | None = None) -> str:
    excluded = exclude or set()
    return "{" + ",".join(member.name for member in enum_type if member not in excluded) + "}"


def build_parser() -> argparse.ArgumentParser:
    voltage_parser = enum_parser(
        lio.VoltageLevel,
        exclude={lio.VoltageLevel.Invalid},
    )
    voltage_metavar = enum_metavar(
        lio.VoltageLevel,
        exclude={lio.VoltageLevel.Invalid},
    )

    parser = argparse.ArgumentParser(
        description="Run LIO identity, endianness, and trigger-interface diagnostics."
    )
    add_port_argument(parser)
    parser.add_argument(
        "--low-level",
        type=voltage_parser,
        default=lio.VoltageLevel.Unconnected,
        metavar=voltage_metavar,
        help="Expected trigger-interface low-byte voltage level.",
    )
    parser.add_argument(
        "--high-level",
        type=voltage_parser,
        default=lio.VoltageLevel.Unconnected,
        metavar=voltage_metavar,
        help="Expected trigger-interface high-byte voltage level.",
    )
    parser.add_argument(
        "--logic",
        type=enum_parser(lio.Logic),
        default=lio.Logic.Positive,
        metavar=enum_metavar(lio.Logic),
        help="Trigger-interface logic convention.",
    )
    parser.add_argument(
        "--reset-device",
        action="store_true",
        help=(
            "Opt in to execute Reset after diagnostics. Reset is never run by "
            "default and may interrupt device state."
        ),
    )
    return parser


async def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    async with open_lio(args.port) as device:
        await run_diagnostics(device, args)


async def run_diagnostics(device: lio.LIOCentral, args: argparse.Namespace) -> None:
    print("Reading device identification")
    ident = DeviceIdentification()
    await execute_with_diagnostics(
        device,
        ident,
        decoded_fields=lambda fn: {
            "response": {
                "manufacturer": fn.manufacturer,
                "manufacturer_id": fn.manufacturer_id.name,
                "device": fn.device,
                "device_id": fn.device_id,
                "version": fn.version,
                "serial_number": fn.serial_number,
            },
        },
    )

    if not device.is_compatible(ident):
        raise RuntimeError(f"Connected device is not compatible with {lio.LIOCentral}")

    print("Reading device endianness")
    endianness = lio.GetEndianness()
    await execute_with_diagnostics(
        device,
        endianness,
        decoded_fields=lambda fn: {
            "response": {"endian_marker": f"0x{fn.endian_marker:04X}"}
        },
    )

    print(
        "Configuring trigger-interface logic "
        f"low={args.low_level.name} "
        f"high={args.high_level.name} "
        f"logic={args.logic.name}"
    )
    set_logic = lio.SetInterfaceLogic()
    set_logic.low_byte_level = args.low_level
    set_logic.high_byte_level = args.high_level
    set_logic.logic = args.logic
    await execute_with_diagnostics(
        device,
        set_logic,
        decoded_fields=lambda fn: {
            "request": {
                "low_byte_level": fn.low_byte_level.name,
                "high_byte_level": fn.high_byte_level.name,
                "logic": fn.logic.name,
            },
            "response": {"empty": fn.response.empty},
        },
    )

    print("Reading trigger-interface status")
    status = lio.GetInterfaceStatus()
    await execute_with_diagnostics(
        device,
        status,
        decoded_fields=lambda fn: {
            "response": {
                "low_byte_level": fn.low_byte_level.name,
                "high_byte_level": fn.high_byte_level.name,
                "valid": fn.valid,
                "logic": fn.logic.name,
            },
        },
    )

    if args.reset_device:
        print("Reset requested with --reset-device; executing Reset now.")
        await execute_with_diagnostics(device, lio.Reset())
        print(f"Waiting {RESET_RECOVERY_SECONDS} seconds for device reset recovery.")
        await asyncio.sleep(RESET_RECOVERY_SECONDS)
    else:
        print("Reset not requested; pass --reset-device to execute Reset.")


if __name__ == "__main__":
    asyncio.run(main())
