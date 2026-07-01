import argparse
import asyncio
from collections.abc import Callable
from enum import IntEnum

import labbench_comm.devices.lio as lio

from common import add_port_argument, execute_with_diagnostics, open_lio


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


def int_range_parser(name: str, lower: int, upper: int) -> Callable[[str], int]:
    def parse(value: str) -> int:
        try:
            parsed = int(value, 0)
        except ValueError as exc:
            raise argparse.ArgumentTypeError(f"{name} must be an integer") from exc

        if parsed < lower or parsed > upper:
            raise argparse.ArgumentTypeError(
                f"{name} must be between {lower} and {upper}"
            )
        return parsed

    return parse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Configure one LIO response port and print raw request/response "
            "diagnostics for each response-port configuration function."
        ),
        epilog=(
            "Response-port behavior depends on connected hardware. "
            "SetIndicators and SetTriggerLevel require sensor hardware in the "
            "analyzed firmware path and may NAK with wrong-device errors for "
            "other response-device types."
        ),
    )
    add_port_argument(parser)
    parser.add_argument(
        "--response-port",
        type=enum_parser(lio.ResponsePort),
        default=lio.ResponsePort.RESPONSE_PORT01,
        metavar=enum_metavar(lio.ResponsePort),
        help="Response port to configure.",
    )
    parser.add_argument(
        "--response-device",
        type=enum_parser(lio.ResponseDevice),
        default=lio.ResponseDevice.DEVICE_RESPONSE_INPUT,
        metavar=enum_metavar(lio.ResponseDevice),
        help="Required response device for the selected response port.",
    )
    parser.add_argument(
        "--response-subclass",
        type=enum_parser(lio.ResponseSubClass),
        default=lio.ResponseSubClass.DEVICE_SUBCLASS_NONE,
        metavar=enum_metavar(lio.ResponseSubClass),
        help="Required response-device subclass for the selected response port.",
    )
    parser.add_argument(
        "--timing-source",
        type=enum_parser(lio.TimingSource),
        default=lio.TimingSource.SOURCE_GENERATOR_START,
        metavar=enum_metavar(lio.TimingSource),
        help="Timing source configured for the selected response port.",
    )
    parser.add_argument(
        "--sample-period",
        type=int_range_parser("sample period", 0, 0xFFFF),
        default=200,
        help="Signal sample period written as a raw uint16 value.",
    )
    parser.add_argument(
        "--arming-period",
        type=int_range_parser("arming period", 0, 0xFFFF),
        default=200,
        help="Trigger arming period written as a raw uint16 value.",
    )
    parser.add_argument(
        "--led-bitfield",
        type=int_range_parser("LED bitfield", 0, 0xFF),
        default=1,
        help="Monochrome indicator LED bitfield for SetIndicators.",
    )
    parser.add_argument(
        "--indicator-duration",
        type=int_range_parser("indicator duration", 0, 0xFFFFFFFF),
        default=250,
        help="Indicator duration written as a raw uint32 value.",
    )
    parser.add_argument(
        "--trigger-level",
        type=int_range_parser("trigger level", 0, 0xFFFF),
        default=1,
        help="Sensor trigger threshold written as a raw uint16 value.",
    )
    return parser


async def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    async with open_lio(args.port) as device:
        await run_diagnostics(device, args)


async def run_diagnostics(device: lio.LIOCentral, args: argparse.Namespace) -> None:
    print(
        "Configuring required response device "
        f"port={args.response_port.name} "
        f"device={args.response_device.name} "
        f"subclass={args.response_subclass.name}"
    )
    required = _set_required_devices(
        args.response_port,
        args.response_device,
        args.response_subclass,
    )
    await execute_with_diagnostics(
        device,
        required,
        decoded_fields=lambda fn: {
            "request": {
                "port01": fn.port01.name,
                "port01_subclass": fn.port01_subclass.name,
                "port02": fn.port02.name,
                "port02_subclass": fn.port02_subclass.name,
            },
            "response": {"empty": fn.response.empty},
        },
    )

    print(
        "Configuring response-port timing source "
        f"port={args.response_port.name} source={args.timing_source.name}"
    )
    timing = lio.SetTimingSource()
    timing.port = args.response_port
    timing.source = args.timing_source
    await execute_with_diagnostics(
        device,
        timing,
        decoded_fields=lambda fn: {
            "request": {"port": fn.port.name, "source": fn.source.name},
            "response": {"empty": fn.response.empty},
        },
    )

    print(
        "Configuring trigger arming period "
        f"port={args.response_port.name} period={args.arming_period}"
    )
    arming = lio.SetTriggerArmingPeriod()
    arming.port = args.response_port
    arming.period = args.arming_period
    await execute_with_diagnostics(
        device,
        arming,
        decoded_fields=lambda fn: _period_fields(fn),
    )

    print(
        "Configuring signal sample period "
        f"port={args.response_port.name} period={args.sample_period}"
    )
    sample = lio.SetSignalSamplePeriod()
    sample.port = args.response_port
    sample.period = args.sample_period
    await execute_with_diagnostics(
        device,
        sample,
        decoded_fields=lambda fn: _period_fields(fn),
    )

    print(
        "Configuring indicators. This operation is hardware-specific and "
        "may NAK unless the selected port has sensor hardware."
    )
    indicators = lio.SetIndicators()
    indicators.port = args.response_port
    indicators.led_bitfield = args.led_bitfield
    indicators.duration = args.indicator_duration
    await execute_with_diagnostics(
        device,
        indicators,
        decoded_fields=lambda fn: {
            "request": {
                "port": fn.port.name,
                "led_bitfield": f"0x{fn.led_bitfield:02X}",
                "duration": fn.duration,
            },
            "response": {"empty": fn.response.empty},
        },
    )

    print(
        "Configuring trigger level. This operation is hardware-specific and "
        "may NAK unless the selected port has sensor hardware."
    )
    trigger_level = lio.SetTriggerLevel()
    trigger_level.port = args.response_port
    trigger_level.level = args.trigger_level
    await execute_with_diagnostics(
        device,
        trigger_level,
        decoded_fields=lambda fn: {
            "request": {"port": fn.port.name, "level": fn.level},
            "response": {"empty": fn.response.empty},
        },
    )


def _set_required_devices(
    response_port: lio.ResponsePort,
    response_device: lio.ResponseDevice,
    response_subclass: lio.ResponseSubClass,
) -> lio.SetRequiredDevices:
    required = lio.SetRequiredDevices()
    if response_port is lio.ResponsePort.RESPONSE_PORT01:
        required.port01 = response_device
        required.port01_subclass = response_subclass
    else:
        required.port02 = response_device
        required.port02_subclass = response_subclass
    return required


def _period_fields(function: lio.SetSignalSamplePeriod):
    return {
        "request": {"port": function.port.name, "period": function.period},
        "response": {"empty": function.response.empty},
    }


if __name__ == "__main__":
    asyncio.run(main())
