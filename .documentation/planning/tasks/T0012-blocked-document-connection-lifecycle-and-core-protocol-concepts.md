# Document Connection Lifecycle And Core Protocol Concepts

## Issue Metadata

- **ID:** `T0012`
- **Title:** `Document Connection Lifecycle And Core Protocol Concepts`
- **Status:** `Blocked`
- **Type:** `Documentation`
- **Related Work:** `T0010`, `T0011`, `src/labbench_comm/serial`, `src/labbench_comm/protocols`, `tests/unit`

## Summary

Add source-independent docs for the runtime stack shared by all supported LabBench devices. The docs should explain how to construct, open, use, and close connections, and how frames, packets, functions, messages, errors, retries, and callbacks work.

## Problem Statement

- **Current behavior:** The README shows a short connection example, but protocol behavior and lifecycle details are only discoverable from source and tests. The docs site skeleton from `T0010` does not exist yet, so this content has no buildable documentation home.
- **Desired behavior:** Users and agents can understand the shared runtime stack and packet conventions from documentation alone.
- **Why this matters:** Most device-specific workflows depend on the same transport and protocol assumptions.

## Scope

### In Scope

- Add explanation and how-to pages for `PySerialIO`, `AsyncSerialConnection`, `BusCentral`, and `Device`.
- Document frames, destuffing, packet layouts, checksum options, function execution, unsolicited message dispatch, retries, timeout behavior, and async context managers.
- Include small source-independent examples for opening a device, pinging, executing a function, receiving callbacks, and closing.

### Out of Scope

- Do not add new protocol behavior, error handling, or retry behavior.
- Do not document every LIO or CPAR+ function here; those belong in device-specific tasks.
- Do not require connected hardware for validation.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `T0010`: blocking predecessor; this task should move back to `Ready` only after a buildable docs site exists.
  - `T0011`: related predecessor for API reference policy and public import inventory.
  - `src/labbench_comm/serial/connection.py`: `PySerialIO` wraps pyserial; reads are non-blocking; writes detect partial writes.
  - `src/labbench_comm/serial/async_serial_connection.py`: async lifecycle, reader task, destuffer attachment, async writes.
  - `src/labbench_comm/protocols/bus_central.py`: request serialization, response matching, timeout, message dispatch, error packet handling.
  - `src/labbench_comm/protocols/device.py`: retries, ping, identification, async context manager, error-string handling.
  - `src/labbench_comm/protocols/frame.py` and `destuffer.py`: DLE/STX/ETX framing and escaping.
  - `src/labbench_comm/protocols/packet.py`: compact/extended packet encoding, address, checksum, little-endian helpers.
  - `tests/unit/protocol` and `tests/unit/serial`: executable behavior examples.
- **Relevant existing patterns:**
  - README quick start constructs `PySerialIO`, `AsyncSerialConnection`, `BusCentral`, and a device central explicitly.
  - `BusCentral.timeout_ms` defaults to `500`.
  - `Device.ping()` returns a ping counter or `-1` on non-cancellation failure.
- **Inputs, outputs, and contracts:**
  - Function packets use codes below `0x80`.
  - Unsolicited messages use codes at or above `0x80`.
  - Error/NAK packets use code `0x00`.
  - DLE is `0xFF`, STX is `0xF1`, ETX is `0xF2`.
  - Numeric packet helpers are little-endian unless `Packet.reverse_endianity` is set.
- **Known constraints:**
  - Blocked until `T0010` creates the docs build entry point and navigation slots.

## Acceptance Criteria

- [ ] Docs explain the four runtime layers and show the standard stack construction pattern.
- [ ] Docs explain async lifecycle and when `Device.execute()` requires an open connection.
- [ ] Docs explain frame escaping, packet code ranges, checksum choices, address handling, and little-endian numeric helpers.
- [ ] Docs explain function request/response execution, dynamic `on_send()` behavior, message dispatch, callback expectations, retries, timeout, and common exceptions.
- [ ] Examples are small, source-independent, and consistent with tested imports.

## Definition of Done

- [ ] All acceptance criteria pass.
- [ ] The implementation follows existing repository patterns and keeps the change scoped to this issue.
- [ ] Automated tests are added or updated for changed behavior, or a clear reason is documented for why tests are not appropriate.
- [ ] Relevant manual validation is completed and documented in this issue.
- [ ] Build, lint, type-check, formatting, and test commands relevant to the touched code pass.
- [ ] User-facing text, docs, configuration, examples, or migration notes are updated when behavior changes.
- [ ] Security, privacy, accessibility, performance, and compatibility implications were considered for the changed surface.
- [ ] No unrelated files, generated artifacts, or user changes are reverted or modified.
- [ ] Any follow-up work is explicitly listed with rationale.

## Implementation Notes

- **Suggested approach:** After `T0010` is in `Review` or `Done`, add a `core-concepts` page and link it from the docs index. Keep protocol details precise but not firmware-specific.
- **Preferred patterns/APIs:** Cite exact class and method names in monospace; keep hardware-independent examples runnable in shape but not necessarily executable without hardware.
- **Files likely to change:** `docs/core-concepts.*`, `docs/getting-started.*`, `docs/index.*`.
- **Files likely not to change:** `src/labbench_comm/**`, `tests/**`.
- **Migration/rollout notes:** None.
- **Testing notes:** Run unit tests and docs build.
- **Potential blockers:** Blocked by `T0010`; unblock when the Sphinx docs site exists.

## Validation Plan

- **Automated checks:**
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html`: validates docs syntax and references.
  - `python -m pytest -m unittest -v`: validates behavior described by the docs has not changed.
- **Manual checks:**
  - Inspect the built core concepts page for clear navigation and no source-code-only instructions.
- **Regression checks:**
  - Confirm README quick start remains accurate.

## Implementation Agent Notes

Blocked by `T0010` because the shared runtime documentation needs the docs structure and navigation created there.
