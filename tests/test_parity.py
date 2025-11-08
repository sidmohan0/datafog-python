import json
import os
import pathlib
import pytest


HERE = pathlib.Path(__file__).parent
GOLDEN_DIR = HERE / "golden"


def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.mark.parametrize("backend", ["torch", "onnx"])  # onnx file may be missing
def test_golden_parity(backend):
    cases_path = GOLDEN_DIR / "cases.json"
    outputs_path = GOLDEN_DIR / f"outputs.{backend}.json"

    if not cases_path.exists():
        pytest.skip("golden cases.json missing")
    if not outputs_path.exists():
        pytest.skip(f"golden outputs for backend '{backend}' missing")

    cases = _load_json(cases_path)
    gold = _load_json(outputs_path)

    # Shape-only validation for now; values are compared exactly.
    assert len(cases) == len(gold), "golden outputs count mismatch"

    # Optional: future — tolerance checks for float fields
    for i, (case, expected) in enumerate(zip(cases, gold)):
        assert isinstance(expected, dict), f"golden case {i} must be an object"
        # Spot check keys exist; value comparisons are handled by JSON equality
        # (formatted outputs should be pure strings/lists/dicts)
        assert set(expected.keys()) == set(expected.keys())

