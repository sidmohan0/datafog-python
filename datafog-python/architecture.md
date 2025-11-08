# DataFog Python — Architecture

This document outlines the internal design of the new DataFog Python SDK (GLiNER2‑compatible), its modules, and key runtime decisions.

## Principles

- Preserve GLiNER2 API and behavior where users depend on it.
- Separate public API from the internal pipeline/runtimes.
- Prefer deterministic outputs, explicit configuration, and simple debug paths.

## Package Layout (proposed)

```
datafog_python/
  api/           # Public surface: GLiNER2 facade + convenience methods
  schema/        # Schema, StructureBuilder, RegexValidator (validated, pure)
  pipeline/      # Tokenization, packing, mapping; dynamic padding; batching
  runtime/       # TorchRuntime (dev), OnnxRuntime (deploy) with a shared interface
  heads/         # SpanRep, Count, Classifier; vectorized einsum scoring
  formatters/    # Ordering, deduplication, overlap policy, confidence formatting
  cache/         # Schema hash → tokens/embeddings; precomputed span indices
  export/        # ONNX/TorchScript exporters; optional quantization utilities
```

## Public API

- Classes: `GLiNER2` (compat layer), `Schema`, `StructureBuilder`, `RegexValidator`, `ExtractorConfig` (or alias/mapping).
- Methods: `extract`, `batch_extract`, `extract_entities`, `batch_extract_entities`, `classify_text`, `batch_classify_text`, `extract_json`, `batch_extract_json`, `format_results`.
- Behavior: Auto‑finish schemas; preserve ordering; thresholds; label descriptions.

## Runtime Backends

- ONNX Runtime (canonical parity and deploy):
  - Providers: CoreML EP (mlprogram) on macOS → CPU fallback
  - Artifact: single graph (encoder + heads), exported from the GLiNER2 model once
  - Precision: fp32/bf16 for parity; optional int8 for desktop performance
  - Shared artifact with Rust crate and desktop app

- TorchRuntime (optional for internal dev/training):
  - Device selection: `mps` → `cpu` fallback
  - Precision: autocast `bfloat16` on MPS, `float32` on CPU
  - Used for internal experimentation or models trained within DataFog; not required for GLiNER parity

Backend interface sketch:

```python
class Runtime:
    def encode(self, input_ids, attention_mask): ...          # token embeddings
    def span_rep(self, token_embeddings): ...                  # spans, idx, masks
    def classify(self, cls_embeds): ...                        # logits
    def count_logits(self, p_embs): ...                        # count logits
    def count_embed(self, field_embs, count_val): ...          # count-aware field embs
```

## Performance Plan

- Dynamic padding & micro‑batching to fit memory while maximizing throughput.
- Schema caching keyed by hash; pre‑embed schema where valid.
- Vectorized span scoring; precompute span indices/masks once per `max_width`.
- Mixed precision on MPS; avoid fp16 on CPU; ONNX graph optimizations.

## Deterministic Formatting

- Greedy non‑overlap by confidence, then by position.
- Case‑folded deduplication while preserving first occurrence order.
- Optional confidence annotations.

## Compatibility Strategy

- No GLiNER SDK imports anywhere in the runtime or API.
- Exporter tool (one-time) converts an existing GLiNER2 model into a self-contained ONNX artifact + tokenizer; DataFog loads only these artifacts.
- Golden fixtures generated from the current SDK (pre-export) to lock behavior.

## Testing & CI

- Unit tests on schema building, offsets, formatting, and cache behavior.
- Golden parity tests (Torch first; ONNX behind flag); run on macOS runners for MPS.
- Performance smoke tests on typical shapes.

## Open Questions

- Default encoder for bundling (MiniLM vs current) and its accuracy impact.
- Quantization strategy (per‑tensor vs per‑channel) and acceptable drift thresholds.
- Whether to expose offsets API in the public surface immediately or as an add‑on.
