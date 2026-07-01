import argparse
import asyncio
from collections.abc import Callable
from enum import IntEnum

import labbench_comm.devices.lio as lio

from common import (
    add_port_argument,
    attach_print_callbacks,
    execute_with_diagnostics,
    open_lio,
)


DEFAULT_CHANNELS = [
    lio.AnalogChannel.RES1_RATING,
    lio.AnalogChannel.RES1_DETECT,
    lio.AnalogChannel.TRIG_S13,
    lio.AnalogChannel.TRIG_S25,
    lio.AnalogChannel.SUPPLY_VOLTAGE,
]


def enum_parser(enum_type: type[IntEnum]) -> Callable[[str], IntEnum]:
    values = {member.name: member for member in enum_type}

    def parse(value: str) -> IntEnum:
        try:
            return values[value]
        except KeyError as exc:
            choices = ", ".join(values)
            raise argparse.ArgumentTypeError(
                f"invalid {enum_type.__name__} {value!r}; choose one of: {choices}"
            ) from exc

    return parse


def enum_metavar(enum_type: type[IntEnum]) -> str:
    return "{" + ",".join(member.name for member in enum_type) + "}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read LIO analog and interface inputs."
    )
    add_port_argument(parser)
    parser.add_argument("--listen", type=float, default=5.0)
    parser.add_argument(
        "--channel",
        action="append",
        type=enum_parser(lio.AnalogChannel),
        default=[],
        metavar=enum_metavar(lio.AnalogChannel),
        help=(
            "Analog channel to query by enum name. Repeat to query multiple "
            "channels. Defaults to a representative safe subset."
        ),
    )
    parser.add_argument(
        "--all-channels",
        action="store_true",
        help="Query every AnalogChannel member.",
    )
    return parser


def selected_analog_channels(args: argparse.Namespace) -> list[lio.AnalogChannel]:
    if args.all_channels:
        return list(lio.AnalogChannel)
    if args.channel:
        return args.channel
    return DEFAULT_CHANNELS.copy()


async def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    async with open_lio(args.port) as device:
        await run_read_inputs(device, args)


async def run_read_inputs(device: lio.LIOCentral, args: argparse.Namespace) -> None:
    attach_print_callbacks(device)

    print("Reading selected analog channels")
    for channel in selected_analog_channels(args):
        function = lio.GetAnalogSignal()
        function.channel = channel
        await execute_with_diagnostics(
            device,
            function,
            label=f"Read {channel.name}",
            decoded_fields=lambda fn: {
                "request": {
                    "channel_name": fn.channel.name,
                    "channel_id": int(fn.channel),
                },
                "response": {"raw": fn.value},
            },
        )
        print(f"{channel.name:<16} id={int(channel)} raw={function.value}")

    print("Reading trigger interface status")
    status = lio.GetInterfaceStatus()
    await execute_with_diagnostics(
        device,
        status,
        decoded_fields=lambda fn: {
            "response": {
                "low": fn.low_byte_level.name,
                "high": fn.high_byte_level.name,
                "valid": fn.valid,
                "logic": fn.logic.name,
            },
        },
    )
    print(
        f"low={status.low_byte_level.name} "
        f"high={status.high_byte_level.name} "
        f"valid={status.valid} "
        f"logic={status.logic.name}"
    )

    print(f"Listening for input messages for {args.listen:0.1f}s")
    await asyncio.sleep(args.listen)


if __name__ == "__main__":
    asyncio.run(main())
