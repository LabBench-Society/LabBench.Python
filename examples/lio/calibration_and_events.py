import argparse
import asyncio
from collections.abc import Callable
from datetime import date
from enum import IntEnum

import labbench_comm.devices.lio as lio

from common import (
    add_port_argument,
    execute_with_diagnostics,
    open_lio,
    print_function_diagnostics,
)


DEFAULT_CALIBRATORS = [
    lio.CalibratorID.ID_RSP01_CALIBRATOR,
    lio.CalibratorID.ID_RSP02_CALIBRATOR,
]
DEFAULT_EVENT_TYPES = [
    lio.DeviceEventType.BUILD_EVENT,
    lio.DeviceEventType.CALIBRATION_EVENT,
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


def bool_parser(value: str) -> bool:
    normalized = value.lower()
    if normalized in {"1", "true", "yes"}:
        return True
    if normalized in {"0", "false", "no"}:
        return False
    raise argparse.ArgumentTypeError("value must be true or false")


def date_parser(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("date must use YYYY-MM-DD") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Read and optionally write LIO calibration, event, and serial-number "
            "maintenance records with raw packet diagnostics."
        ),
        epilog=(
            "Persistent writes are dry-run only unless the matching write flag "
            "is present. Review the prepared decoded fields before using write "
            "flags on connected hardware."
        ),
    )
    add_port_argument(parser)
    parser.add_argument(
        "--calibrator",
        dest="calibrators",
        action="append",
        type=enum_parser(lio.CalibratorID),
        metavar=enum_metavar(lio.CalibratorID),
        help=(
            "Calibration record to read. Repeat to read multiple records. "
            "Defaults to both response-port calibrators."
        ),
    )
    parser.add_argument(
        "--event-type",
        dest="event_types",
        action="append",
        type=enum_parser(lio.DeviceEventType),
        metavar=enum_metavar(lio.DeviceEventType),
        help=(
            "Event record to read. Repeat to read multiple records. Defaults "
            "to build and calibration events."
        ),
    )

    calibration_group = parser.add_argument_group("calibration write")
    calibration_group.add_argument(
        "--write-calibration",
        action="store_true",
        help="Execute WriteCalibration. Without this flag, supplied values are dry-run only.",
    )
    calibration_group.add_argument(
        "--write-calibration-calibrator",
        type=enum_parser(lio.CalibratorID),
        metavar=enum_metavar(lio.CalibratorID),
        help="Calibrator ID for the prepared WriteCalibration request.",
    )
    calibration_group.add_argument(
        "--write-calibration-valid-marker",
        type=int_range_parser("calibration valid marker", 0, 0xFF),
        help="Raw calibration valid marker byte, for example 0xC9.",
    )
    calibration_group.add_argument(
        "--write-calibration-ab",
        type=int_range_parser("calibration coefficient ab", -(2**31), 2**31 - 1),
        help="Raw fixed-point Q12 integer for calibration coefficient a.",
    )
    calibration_group.add_argument(
        "--write-calibration-bb",
        type=int_range_parser("calibration coefficient bb", -(2**31), 2**31 - 1),
        help="Raw fixed-point Q12 integer for calibration coefficient b.",
    )
    calibration_group.add_argument(
        "--write-calibration-maximum",
        type=int_range_parser("calibration maximum", 0, 0xFFFF),
        help="Raw uint16 maximum value for the calibration record.",
    )
    calibration_group.add_argument(
        "--write-calibration-checksum",
        type=int_range_parser("calibration checksum", 0, 0xFF),
        help="Raw calibration checksum byte.",
    )

    event_group = parser.add_argument_group("event write")
    event_group.add_argument(
        "--write-event",
        action="store_true",
        help="Execute SetEvent. Without this flag, supplied values are dry-run only.",
    )
    event_group.add_argument(
        "--write-event-type",
        type=enum_parser(lio.DeviceEventType),
        metavar=enum_metavar(lio.DeviceEventType),
        help="Event type for the prepared SetEvent request.",
    )
    event_group.add_argument(
        "--write-event-valid",
        type=bool_parser,
        metavar="{true,false}",
        help="Validity flag for the prepared SetEvent request.",
    )
    event_group.add_argument(
        "--write-event-id",
        type=int_range_parser("event id", 0, 0xFFFFFFFF),
        help="Raw uint32 event ID for the prepared SetEvent request.",
    )
    event_group.add_argument(
        "--write-event-date",
        type=date_parser,
        help="Event date for the prepared SetEvent request, as YYYY-MM-DD.",
    )
    event_group.add_argument(
        "--write-event-text",
        help="Event text for the prepared SetEvent request.",
    )

    serial_group = parser.add_argument_group("serial-number write")
    serial_group.add_argument(
        "--write-serial-number",
        action="store_true",
        help=(
            "Execute WriteSerialNumber. Without this flag, --serial-number is "
            "dry-run only."
        ),
    )
    serial_group.add_argument(
        "--serial-number",
        type=int_range_parser("serial number", 0, 0xFFFF),
        help="Raw uint16 serial number for the prepared WriteSerialNumber request.",
    )
    return parser


def validate_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    _validate_required_values(
        parser,
        args,
        "write_calibration",
        "calibration write input",
        [
            "write_calibration_calibrator",
            "write_calibration_valid_marker",
            "write_calibration_ab",
            "write_calibration_bb",
            "write_calibration_maximum",
            "write_calibration_checksum",
        ],
    )
    _validate_required_values(
        parser,
        args,
        "write_event",
        "event write input",
        [
            "write_event_type",
            "write_event_valid",
            "write_event_id",
            "write_event_date",
            "write_event_text",
        ],
    )

    if args.write_serial_number and args.serial_number is None:
        parser.error("--write-serial-number requires --serial-number")


def _validate_required_values(
    parser: argparse.ArgumentParser,
    args: argparse.Namespace,
    flag_name: str,
    input_name: str,
    value_names: list[str],
) -> None:
    flag_enabled = getattr(args, flag_name)
    values_present = [name for name in value_names if getattr(args, name) is not None]
    if not flag_enabled and not values_present:
        return

    missing = [name for name in value_names if getattr(args, name) is None]
    if missing:
        flag = "--" + flag_name.replace("_", "-")
        options = ", ".join("--" + name.replace("_", "-") for name in missing)
        parser.error(f"{flag} requires {options}; incomplete {input_name}")


async def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    validate_args(parser, args)

    async with open_lio(args.port) as device:
        await run_diagnostics(device, args)


async def run_diagnostics(device: lio.LIOCentral, args: argparse.Namespace) -> None:
    print("Reading calibration records")
    for calibrator in args.calibrators or DEFAULT_CALIBRATORS:
        record = lio.ReadCalibration()
        record.calibrator = calibrator
        await execute_with_diagnostics(
            device,
            record,
            decoded_fields=lambda fn: _read_calibration_fields(fn),
        )

    print("Reading event records")
    for event_type in args.event_types or DEFAULT_EVENT_TYPES:
        event = lio.GetEvent()
        event.device_event = event_type
        await execute_with_diagnostics(
            device,
            event,
            decoded_fields=lambda fn: _get_event_fields(fn),
        )

    if _has_calibration_write_values(args):
        calibration = _build_write_calibration(args)
        print("Prepared calibration write")
        print_function_diagnostics(
            calibration,
            label="Prepared calibration write",
            decoded_fields=lambda fn: _write_calibration_fields(fn),
        )
        if args.write_calibration:
            print("Executing WriteCalibration requested with --write-calibration.")
            await execute_with_diagnostics(
                device,
                calibration,
                decoded_fields=lambda fn: _write_calibration_fields(fn),
            )
        else:
            print("WriteCalibration not requested; dry-run only.")

    if _has_event_write_values(args):
        event = _build_set_event(args)
        print("Prepared event write")
        print_function_diagnostics(
            event,
            label="Prepared event write",
            decoded_fields=lambda fn: _set_event_fields(fn),
        )
        if args.write_event:
            print("Executing SetEvent requested with --write-event.")
            await execute_with_diagnostics(
                device,
                event,
                decoded_fields=lambda fn: _set_event_fields(fn),
            )
        else:
            print("SetEvent not requested; dry-run only.")

    if args.serial_number is not None:
        serial = _build_write_serial_number(args)
        print("Prepared serial-number write")
        print_function_diagnostics(
            serial,
            label="Prepared serial-number write",
            decoded_fields=lambda fn: _write_serial_number_fields(fn),
        )
        if args.write_serial_number:
            print("Executing WriteSerialNumber requested with --write-serial-number.")
            await execute_with_diagnostics(
                device,
                serial,
                decoded_fields=lambda fn: _write_serial_number_fields(fn),
            )
        else:
            print("WriteSerialNumber not requested; dry-run only.")


def _has_calibration_write_values(args: argparse.Namespace) -> bool:
    return any(
        getattr(args, name) is not None
        for name in [
            "write_calibration_calibrator",
            "write_calibration_valid_marker",
            "write_calibration_ab",
            "write_calibration_bb",
            "write_calibration_maximum",
            "write_calibration_checksum",
        ]
    )


def _has_event_write_values(args: argparse.Namespace) -> bool:
    return any(
        getattr(args, name) is not None
        for name in [
            "write_event_type",
            "write_event_valid",
            "write_event_id",
            "write_event_date",
            "write_event_text",
        ]
    )


def _build_write_calibration(args: argparse.Namespace) -> lio.WriteCalibration:
    function = lio.WriteCalibration()
    function.calibrator = args.write_calibration_calibrator
    function.valid_marker = args.write_calibration_valid_marker
    function.ab = args.write_calibration_ab
    function.bb = args.write_calibration_bb
    function.maximum = args.write_calibration_maximum
    function.checksum = args.write_calibration_checksum
    return function


def _build_set_event(args: argparse.Namespace) -> lio.SetEvent:
    function = lio.SetEvent()
    function.device_event = args.write_event_type
    function.valid = args.write_event_valid
    function.event_id = args.write_event_id
    function.date = args.write_event_date
    function.text = args.write_event_text
    return function


def _build_write_serial_number(args: argparse.Namespace) -> lio.WriteSerialNumber:
    function = lio.WriteSerialNumber()
    function.serial_number = args.serial_number
    return function


def _read_calibration_fields(function: lio.ReadCalibration):
    return {
        "request": {"calibrator": function.calibrator.name},
        "response": {
            "valid_marker": function.valid_marker,
            "ab": function.ab,
            "a": function.a,
            "bb": function.bb,
            "b": function.b,
            "maximum": function.maximum,
            "checksum": f"0x{function.checksum:02X}",
        },
    }


def _write_calibration_fields(function: lio.WriteCalibration):
    return {
        "request": {
            "calibrator": function.calibrator.name,
            "valid_marker": f"0x{function.valid_marker:02X}",
            "ab": function.ab,
            "a": function.a,
            "bb": function.bb,
            "b": function.b,
            "maximum": function.maximum,
            "checksum": f"0x{function.checksum:02X}",
        },
        "response": {"empty": function.response.empty},
    }


def _get_event_fields(function: lio.GetEvent):
    return {
        "request": {"device_event": function.device_event.name},
        "response": {
            "valid": function.valid,
            "event_id": function.event_id,
            "date": function.date.isoformat(),
            "text": function.text,
        },
    }


def _set_event_fields(function: lio.SetEvent):
    return {
        "request": {
            "device_event": function.device_event.name,
            "valid": function.valid,
            "event_id": function.event_id,
            "date": function.date.isoformat(),
            "text": function.text,
        },
        "response": {"empty": function.response.empty},
    }


def _write_serial_number_fields(function: lio.WriteSerialNumber):
    return {
        "request": {"serial_number": function.serial_number},
        "response": {"empty": function.response.empty},
    }


if __name__ == "__main__":
    asyncio.run(main())
