# Tests and Golden Fixtures

This folder contains parity tests and guidance to generate golden fixtures that lock the SDK’s behavior.

## Quick Start

1) Prepare a model
- Option A: Set `MODEL_NAME` (e.g., `bert-base-uncased`) — for dev only
- Option B: Set `MODEL_DIR` to a local directory with encoder/tokenizer/heads

2) Generate goldens (one-time or when behavior intentionally changes)

```bash
python scripts/generate_golden.py \
  --model-name "${MODEL_NAME:-bert-base-uncased}" \
  --out tests/golden
```

3) Run tests

```bash
pytest -q
```

## Structure

- `tests/golden/cases.json`: Canonical inputs (texts + schemas)
- `tests/golden/outputs.torch.json`: Golden outputs produced by Torch backend
- `tests/golden/outputs.onnx.json`: (optional) Golden outputs produced by ONNX backend

Tests will be skipped if the corresponding golden file is missing.

## Adding Cases

1) Append a new case to `tests/golden/cases.json` with fields:
- `name`: test name
- `text` or `texts`: single or batch input
- `schema`: either structured dict or a shorthand type (see generator)

2) Re-run the generator to refresh goldens.

## Notes

- Keep cases small and representative; avoid long inputs.
- Use fixed seeds and stable schemas to minimize drift.
- Changes to formatting or ordering must be reflected in goldens.

