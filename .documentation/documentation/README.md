# Documentation

This directory contains internal documentation files that provide context to requirements, implementation, or verification/testing.

User-facing package documentation is built from `docs/` with Sphinx:

```bash
python -m pip install -e .[dev,docs]
python -m sphinx -W --keep-going -b html docs docs/_build/html
```
