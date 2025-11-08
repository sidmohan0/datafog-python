# GLiNER Dependency Usage in GLiNER2 SDK

This note catalogs precisely how the current GLiNER2 Python SDK depends on the upstream `gliner` package, and what that implies for a ground‑up rewrite that avoids SDK coupling.

## Summary

- Declared dependency: `gliner` is listed in `pyproject.toml` dependencies.
- Runtime usage: a single import — `SpanRepLayer` from `gliner.modeling.span_rep` — used to compute token‑span representations.
- No other `gliner` APIs are imported in the SDK runtime (schema, inference, trainer, layers, processor are native to `gliner2`).

## Evidence (code references)

- Dependency declaration (install time):
  - File: `GLiNER2/pyproject.toml`
  - Line: `dependencies = ["gliner",]`
- Runtime import (only usage found):
  - File: `GLiNER2/gliner2/model.py`
  - Line: `from gliner.modeling.span_rep import SpanRepLayer`
  - Context: `Extractor.__init__` constructs `SpanRepLayer(span_mode="markerV0", hidden_size=..., max_width=..., dropout=0.1)` and later calls `self.span_rep(...)` in `compute_span_rep` to obtain span embeddings.
- No other imports of `gliner` detected via repository search.

## What `SpanRepLayer` Does

- Purpose: Take token embeddings for the text and compute vector representations for all spans starting at each token up to a maximum width (`max_width`).
- Interface (as used): `span_rep = self.span_rep(token_embeddings.unsqueeze(0), spans_idx).squeeze(0)` returning a tensor of shape `[num_spans, hidden_dim]` with a mask for invalid spans.
- Mode: `markerV0` (naming matches the original GLiNER code), which likely uses special start/end markers (or pooling) to create span representations efficiently.

## Implications

- Packaging: Pulling `gliner` brings in extra code and transitive deps we don’t use beyond `SpanRepLayer`.
- Portability/Export: For ONNX export and cross‑language parity (Rust), we must either:
  1) Re‑implement `SpanRepLayer` locally (matching `markerV0` semantics), or
  2) Inline a minimal equivalent (vectorized pooling/marker composition) with the same inputs/outputs used by the SDK.
- Testing: We need golden parity tests for span representations and downstream extraction behavior after replacing the layer.

## Replacement Plan (for DataFog)

- Implement a local `SpanRepLayer` equivalent under `datafog_python/heads/span_rep.py` supporting `markerV0` with:
  - Inputs: `[B, T, D]` token embeddings and `[B, N, 2]` span indices (start, end)
  - Outputs: `[B, N, D]` span representations and a mask for invalid spans
- Constraints:
  - Vectorized ops only (no Python loops), exportable to ONNX (MatMul, Gather, Scatter/Take, LayerNorm/GELU as needed)
  - Numerically robust for bf16/fp16 on MPS and ONNX CPU
- Validation:
  - Golden tests comparing GLiNER2 span outputs vs DataFog implementation on fixed embeddings & spans
  - End‑to‑end extraction parity on representative cases

## Non‑Usage (FYI)

- Processor/tokenizer: Built in `gliner2.processor` with HF tokenizers; no `gliner` calls.
- Layers (count heads, MLP): Defined under `gliner2.layers`.
- Trainer: Uses `transformers.Trainer`; no `gliner` calls.
- Inference engine: Uses the local `Extractor` class and internal pipeline.

## ONNX Notes

- The span scoring path relies on einsum‑like projections later; ensure the span rep and scoring stay in standard ops (MatMul/Einsum/Gather).
- Precompute span indices and a validity mask for each sequence length and `max_width` to keep the graph simple; feed them as inputs or generate in‑graph using basic ops.

## Conclusion

- The current SDK’s only runtime coupling to `gliner` is the `SpanRepLayer` import.
- For DataFog, we will replace this with an internal implementation, remove `gliner` as a dependency, and validate parity via goldens.

