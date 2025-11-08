#!/usr/bin/env python3
import argparse
import json
import os
import pathlib
from typing import Any, Dict, List


def load_cases(path: pathlib.Path) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", type=pathlib.Path, default=pathlib.Path("tests/golden/cases.json"))
    ap.add_argument("--out", type=pathlib.Path, required=True)
    ap.add_argument("--model-name", type=str, default=os.environ.get("MODEL_NAME", "bert-base-uncased"))
    ap.add_argument("--model-dir", type=str, default=os.environ.get("MODEL_DIR"))
    ap.add_argument("--backend", choices=["torch", "onnx", "auto"], default="auto")
    args = ap.parse_args()

    cases = load_cases(args.cases)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    # Lazy imports to avoid hard deps
    from gliner2.inference.engine import GLiNER2

    if args.model_dir:
        model = GLiNER2.from_pretrained(args.model_dir)
    else:
        # Fallback: construct with default config + pretrained encoder name
        from gliner2.model import ExtractorConfig

        cfg = ExtractorConfig(model_name=args.model_name)
        model = GLiNER2(cfg)

    results: List[Dict[str, Any]] = []
    for case in cases:
        text = case.get("text")
        texts = case.get("texts")
        schema = case["schema"]
        if text is not None:
            out_obj = model.extract(text, schema, threshold=0.5, format_results=True, include_confidence=False)
        else:
            out_list = model.batch_extract(texts, schema, batch_size=8, threshold=0.5, format_results=True, include_confidence=False)
            # For batch cases store the list directly
            out_obj = {"batch": out_list}
        results.append(out_obj)

    out_file = out / "outputs.torch.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"Wrote {out_file}")


if __name__ == "__main__":
    main()

