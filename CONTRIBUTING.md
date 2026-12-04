# Contributing

Preserve the distinction between reported academic experience and newly tested portfolio code. Never commit credentials, raw organization logs, instructor materials or unreviewed screenshots.

Use synthetic events and documentation-only addresses. Run:

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
python -m black --check src scripts tests
python -m pyflakes src scripts tests
```

Format intentional changes with `python -m black src scripts tests`. Include regression tests for validation changes. Document version-specific evidence before claiming a connector, detection rule, analyzer or deployment works. Keep live integration and containment out of the offline preview.
