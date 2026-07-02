# Providing labbench-comm Documentation To Agents In Consumer Repositories

This note describes how to give another repository's coding agent enough
source-independent context to use `labbench-comm` without reading this package's
source code.

## Recommended Context

Give the agent a package version pin plus the hosted documentation and agent
map:

```markdown
Use `labbench-comm==0.1.3`.

Primary documentation:
- https://labbench-society.github.io/LabBench.Python/
- https://github.com/LabBench-Society/LabBench.Python/blob/main/llms.txt
- API reference: https://labbench-society.github.io/LabBench.Python/api/
- Agent guide: https://labbench-society.github.io/LabBench.Python/agents.html

Use only documented public imports. Do not read or depend on private helpers.
For LIO or CPAR+ output-driving workflows, follow the hardware safety notes in
the documentation.
```

This is the default approach for agents with web access. It keeps the consumer
repository small and lets the hosted docs remain the source-independent contract.

## Offline Context

If the agent cannot browse, provide a generated `llms-full.txt` file instead.
Generate it from this repository using the command documented in
`docs/agents.md`, inspect it for private data or stale content, and attach or
copy it into the consumer-agent context.

Prefer this order:

1. Hosted docs plus a version pin for normal web-enabled agents.
2. `llms.txt` plus hosted docs for lightweight orientation.
3. Generated `llms-full.txt` for offline or bundled context.
4. Vendored docs only when the consumer repository needs reviewed, reproducible
   offline documentation snapshots.

Avoid directing consumer agents to inspect `labbench-comm` source unless they
are contributing to `labbench-comm` itself.

## Example Consumer AGENTS.md

The following example can be adapted into a repository that uses
`labbench-comm` to create verification scripts for LabBench devices.

```markdown
# Repository Agent Instructions

This repository contains verification scripts and related utilities for
LabBench devices. The scripts use `labbench-comm==0.1.3` for device
communication.

## labbench-comm Documentation

Use these sources before writing or changing verification scripts:

- Package docs: https://labbench-society.github.io/LabBench.Python/
- API reference: https://labbench-society.github.io/LabBench.Python/api/
- Agent guide: https://labbench-society.github.io/LabBench.Python/agents.html
- Agent map: https://github.com/LabBench-Society/LabBench.Python/blob/main/llms.txt

If web access is unavailable, use the checked-in or attached `llms-full.txt`
snapshot that was generated from the `labbench-comm` documentation for the
same package version.

## Public API Rule

Use only documented public imports from `labbench-comm`. Do not import private
helpers, names beginning with `_`, or implementation-only modules. Treat the
published API reference as the import contract.

## Verification Script Pattern

- Build the runtime stack explicitly with `PySerialIO`,
  `AsyncSerialConnection`, `BusCentral`, and the relevant device central.
- Use `57600` baud for LabBench I/O and `38400` baud for CPAR+ unless a
  verified local procedure says otherwise.
- Open devices with async context managers when practical.
- Identify the connected device before running device-specific verification.
- Keep verification scripts deterministic: print the device identity, function
  request summary, decoded response fields, and pass/fail criteria.
- Do not hide protocol errors. Surface `PeripheralNotRespondingError`,
  `FunctionNotAcknowledgedError`, incompatible-device errors, and validation
  errors with enough context to diagnose cabling, firmware, or workflow issues.

## Hardware Safety

Verification scripts may actuate connected hardware.

- For LIO output workflows, verify the device, cabling, response devices,
  output loads, voltage levels, trigger wiring, repeat counts, and operator
  readiness before executing output-driving functions such as `SetVoltage`,
  `SetStimulusProgram`, `SetWaveform`, `SetTriggerSequence`, `SetTrigger`,
  `Start`, `Stop`, and `ClearPrograms`.
- For CPAR+ stimulation workflows, verify the physical device, cuffs, pressure
  supply, response device, stop controls, outlet selection, waveform program,
  operator readiness, and local safety procedures before executing functions
  such as `SetWaveformProgram`, `StartStimulation`, `StopStimulation`,
  `SetOperatingMode`, and `ClearWaveformPrograms`.
- Treat persistent LIO maintenance writes such as `WriteCalibration`,
  `WriteSerialNumber`, and `SetEvent` as maintenance operations. Require an
  explicit operator decision before running them.

## Validation Expectations

- Add or update automated tests for script argument parsing, dry-run behavior,
  decoded output formatting, and error handling where hardware is not required.
- Mark tests that require connected devices separately from unit tests.
- Do not run hardware-actuating scripts or hardware tests unless the user says
  compatible hardware is connected and ready.
- When hardware is unavailable, report skipped or blocked hardware validation
  explicitly rather than treating it as passed.
```
