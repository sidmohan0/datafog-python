# CI Checklist

This checklist defines the minimal CI surface to keep API parity and performance guarantees. Pair this with golden fixtures (see `tests/README.md`).

## Python Matrix

- [ ] Versions: `3.9`, `3.10`, `3.11`
- [ ] OS: `ubuntu-latest` (optionally `macos-latest`, `windows-latest`)

## Steps

- [ ] Checkout repo
- [ ] Set up Python (matrix)
- [ ] Cache pip deps (keyed by `pyproject.toml`)
- [ ] Install minimal deps: `pip install -e .[dev]` (or `pytest`, `onnxruntime`, `tokenizers`, `torch` as needed)
- [ ] Lint (optional): `ruff`, `black --check`, or `flake8`
- [ ] Type check (optional): `mypy` on the SDK
- [ ] Run tests:
  - [ ] Unit tests that do not require model
  - [ ] Golden tests (skipped if fixtures missing); enable by setting `MODEL_DIR` or `MODEL_NAME`
  - [ ] Backend parity tests (Torch vs ONNX) — gated behind `RUN_ONNX=1`
- [ ] Upload artifacts (optional): `tests/golden/*.json` diffs, coverage

## Env Vars

- `MODEL_NAME`: Hugging Face model identifier (e.g., `bert-base-uncased`) or custom
- `MODEL_DIR`: Local path to encoder + tokenizer + heads
- `RUN_ONNX`: If set, run ONNX backend parity tests
- `SEED`: Fixed seed for reproducibility (default `13`)

## GitHub Actions (sketch)

```yaml
name: CI
on:
  push:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.9", "3.10", "3.11"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - uses: actions/cache@v4
        with:
          path: ~/.cache/pip
          key: pip-${{ runner.os }}-${{ matrix.python-version }}-${{ hashFiles('**/pyproject.toml') }}
      - run: pip install -U pip
      - run: pip install -e .[dev]
      - run: pytest -q
        env:
          MODEL_NAME: ${{ secrets.MODEL_NAME }}
          RUN_ONNX: "0"
```

## Quality Gates

- [ ] Golden fixtures present for core cases
- [ ] Parity: No diffs vs golden within tolerance
- [ ] Lint/type-check passing (if enabled)
- [ ] Coverage threshold (optional): e.g., 70%+

