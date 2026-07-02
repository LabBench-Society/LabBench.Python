# `labbench_comm.devices.lio`

The LabBench I/O package exposes the LIO central device, enums and helper
functions, device functions, and unsolicited messages through
`labbench_comm.devices.lio`.

Prefer package-level imports for the names listed below:

```python
from labbench_comm.devices.lio import LIOCentral, SetVoltage, StatusMessage
```

## Public Package Imports

| Group | Names |
| --- | --- |
| Device | `LIOCentral` |
| Definitions and helpers | `AnalogChannel`, `CalibratorID`, `DeviceEventType`, `DeviceState`, `EcpError`, `EventID`, `Instruction`, `InstructionType`, `InputTriggerSource`, `Logic`, `ProgramType`, `ResponseDevice`, `ResponsePort`, `ResponseSubClass`, `StimulusFeedbackTrigger`, `SystemError`, `TimingSource`, `TriggerInstruction`, `UpdateRate`, `VoltageLevel`, `from_fixed_point`, `get_system_error_description`, `saturate` |
| Functions | `ClearPrograms`, `GetAnalogSignal`, `GetEndianness`, `GetEvent`, `GetInterfaceStatus`, `ReadCalibration`, `Reset`, `SetEvent`, `SetIndicators`, `SetInterfaceLogic`, `SetRequiredDevices`, `SetSignalSamplePeriod`, `SetStimulusProgram`, `SetTimingSource`, `SetTrigger`, `SetTriggerArmingPeriod`, `SetTriggerLevel`, `SetTriggerSequence`, `SetVoltage`, `SetWaveform`, `Start`, `Stop`, `WriteCalibration`, `WriteSerialNumber` |
| Messages | `AnalogInputMessage`, `ButtonMessage`, `EventMessage`, `SignalMessage`, `StatusMessage`, `ThresholdMessage`, `TriggerMessage` |

Private bases such as `_LIOFunction` and `_LIOMessage` are implementation
details.

## Generated Reference

```{eval-rst}
.. autoclass:: labbench_comm.devices.lio.LIOCentral
   :members:
   :undoc-members:
```
