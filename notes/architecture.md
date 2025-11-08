# GLiNER2 SDK Rebuild — Architecture Overview

Reference master task list: see `notes/task.md`.

## Scope and Goals

- Drop‑in replacement for the existing Python SDK with identical public API and behavior.
- Improved efficiency in preprocessing, batching, and span scoring.
- Pluggable runtimes: PyTorch (development) and ONNX (deployment/Rust/desktop).
- Golden tests to enforce output compatibility.

## Current SDK Surface (to preserve)

- Public classes: `GLiNER2`, `RegexValidator`, `Schema`, `StructureBuilder`, `Extractor`, `ExtractorConfig`.
- Core methods: `extract`, `batch_extract`, `extract_entities`, `batch_extract_entities`, `classify_text`, `batch_classify_text`, `extract_json`, `batch_extract_json`, `format_results`.
- Semantics: schema auto‑finish, field/entity order preservation, thresholds, descriptions, punctuation handling for inputs.

## Proposed Internal Layout

```
gliner2_sdk/
  api/           # Facade: GLiNER2 with exact method signatures
  schema/        # Schema, StructureBuilder, RegexValidator (pure, validated)
  pipeline/      # Tokenization, packing, mapping; dynamic padding, batches
  runtime/       # TorchRuntime, OnnxRuntime (same interface)
  heads/         # SpanRep, Count, Classifier (vectorized ops)
  formatters/    # Ordering, dedup, greedy non‑overlap, confidence handling
  cache/         # Schema/text caches, precomputed span indices
  export/        # ONNX/TorchScript exporters
```

Design notes:
- Keep the external API stable by isolating all changes behind `api/`.
- Ensure all defaults (thresholds, activation, ordering) mirror current implementation.
- Zero shared mutable state across calls beyond optional caches.

## Runtime Backends

TorchRuntime
- Compatibility with existing weights; fastest dev iteration.
- Supports fp16 on GPU and optional 8‑bit encoder (bitsandbytes) where available.

OnnxRuntime
- Single exported graph (encoder + heads) for Python and Rust.
- Graph optimizations (constant folding, op fusion) and int8 quantization for desktop CPU.
- Identical I/O contracts and tolerances verified via golden tests.

Backend interface (sketch):

```python
class Runtime:
    def encode(self, input_ids, attention_mask): ...  # returns token embeddings
    def span_rep(self, token_embeddings): ...         # returns span_rep + idx + mask
    def classify(self, cls_embeds): ...               # returns logits
    def count(self, p_embs): ...                      # returns count logits / embeddings
```

## Performance Strategies

- Schema caching: hash(schema) → schema tokens, field/entity order, pre‑embeddings where valid.
- Dynamic padding per batch; micro‑batch to avoid OOM and increase throughput.
- Vectorized span scoring: precompute span indices once per max_width; reuse tensors.
- Tokenization split: custom whitespace splitter for offsets + HF fast tokenizer for encoder input.
- Mixed precision (fp16) on GPU; int8 quantized ONNX for CPU.
- Early thresholding: short‑circuit spans below thresholds before overlap resolution.

## Result Formatting and Determinism

- Preserve field/entity order as defined in schema.
- Greedy non‑overlap based on start/end token positions; confidence‑descending tie‑break.
- Deduplication with case‑folded set while preserving first occurrence order.
- Optional confidence annotations; otherwise value‑only outputs.

## Rust Crate Plan

- Crate: `gliner2` (or `gliner2-runtime`).
- Tokenization: `tokenizers` crate with added special tokens.
- Backend: ONNX Runtime (default) for portability; alternatives via features (`candle`, `tch`).
- API parity with Python (method names and return shapes mirrored idiomatically).
- Golden tests: reuse Python‑generated fixtures to ensure parity.

## Model Bundling Strategy (Desktop)

- Prefer ONNX with int8 quantization for CPU‑only desktops.
- Encoder options:
  - Keep current (larger, better accuracy) if distribution size permits.
  - Use MiniLM/DistilBERT class for smaller footprint; confirm accuracy.
- Packaging:
  - Store under app resources; memory‑map on load.
  - Include platform runtimes (ONNX Runtime) as needed.
  - Provide warmup and thread tuning utilities.

## Testing & Parity

- Golden fixtures: fixed texts/schemas → JSON outputs.
- Backend parity tests: Torch vs ONNX within numeric tolerances.
- Offset accuracy tests for `extract_with_offsets`.
- Performance benchmarks (latency, throughput, memory); document results and environment.

## Roadmap Mapping

- Phase 1: Parity wrapper and golden tests (see `notes/task.md`).
- Phase 2: Internal refactor + perf + ONNX backend.
- Phase 3: Rust crate with ONNX runtime and golden tests.
- Phase 4: Desktop packaging and runtime tuning.

## Glossary

- Schema: Declarative description of entities, structures, classifications to extract.
- SpanRep: Token span embedding computation used for span scoring.
- Golden tests: Reference outputs used to lock behavior across refactors/backends.

