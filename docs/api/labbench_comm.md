# `labbench_comm`

The root package exports only the installed package version.

Use this import when code needs to display or verify the installed package:

```python
from labbench_comm import __version__
```

Other public APIs live under `labbench_comm.serial`,
`labbench_comm.protocols`, and `labbench_comm.devices`.

```{eval-rst}
.. autodata:: labbench_comm.__version__
```
