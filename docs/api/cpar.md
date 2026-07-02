# `labbench_comm.devices.cpar`

The CPAR+ package exposes the CPAR+ central device, public definitions,
waveform helpers, device functions, and unsolicited messages through
`labbench_comm.devices.cpar`.

Prefer package-level imports for the names listed below:

```python
from labbench_comm.devices.cpar import CPARplusCentral, WaveformInstruction
```

## Public Package Imports

| Group | Names |
| --- | --- |
| Device | `CPARplusCentral` |
| Definitions | `DeviceChannelID`, `DeviceState`, `EcpError`, `EventID`, `OperatingMode`, `StopCondition`, `StopCriterion`, `WaveformInstructionType` |
| Waveform helpers | `WaveformInstruction`, `InstructionCodec` |
| Functions | `SetWaveformProgram`, `StartStimulation`, `StopStimulation`, `SetOperatingMode`, `ClearWaveformPrograms` |
| Messages | `StatusMessage`, `EventMessage` |

Internal codec, stimulation-data, and message/function implementation modules
are implementation details unless a public export above refers to them.

## Generated Reference

### Device

```{eval-rst}
.. autoclass:: labbench_comm.devices.cpar.CPARplusCentral
   :members:
   :undoc-members:
```

### Waveform Helpers

```{eval-rst}
.. autoclass:: labbench_comm.devices.cpar.WaveformInstruction
   :members:
   :undoc-members:

.. autoclass:: labbench_comm.devices.cpar.InstructionCodec
   :members:
   :undoc-members:
```

### Functions

```{eval-rst}
.. autoclass:: labbench_comm.devices.cpar.SetWaveformProgram
   :members:
   :undoc-members:

.. autoclass:: labbench_comm.devices.cpar.StartStimulation
   :members:
   :undoc-members:

.. autoclass:: labbench_comm.devices.cpar.StopStimulation
   :members:
   :undoc-members:

.. autoclass:: labbench_comm.devices.cpar.SetOperatingMode
   :members:
   :undoc-members:

.. autoclass:: labbench_comm.devices.cpar.ClearWaveformPrograms
   :members:
   :undoc-members:
```

### Messages

```{eval-rst}
.. autoclass:: labbench_comm.devices.cpar.StatusMessage
   :members:
   :undoc-members:

.. autoclass:: labbench_comm.devices.cpar.EventMessage
   :members:
   :undoc-members:
```
