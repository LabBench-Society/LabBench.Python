# Documentation

This directory contains internal documentation files that provide context to requirements, implementation, verification/testing, planning, and protocol analysis.

Use `docs/` for source-independent public package documentation that can be built with Sphinx. Use `.documentation/` for internal evidence, requirements, verification records, planning tasks, protocol analysis, and maintainer notes that are not part of the public package guide.

When public API, examples, packet semantics, safety behavior, or device workflows change, update the relevant package docs under `docs/` and any internal evidence or protocol-analysis notes under `.documentation/` that support the change. For LIO packet layouts, message fields, function codes, or firmware semantics, keep `.documentation/documentation/lio/interface-design-description.md` aligned with the evidence used for the public docs.

User-facing package documentation is built from `docs/` with Sphinx:

```bash
python -m pip install -e .[dev,docs]
python -m sphinx -W --keep-going -b html docs docs/_build/html
```
