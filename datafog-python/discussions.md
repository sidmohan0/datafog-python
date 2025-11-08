# Discussion — Backend Strategy and Model Artifact Plan

This note captures decisions and rationale from our conversation about the development backend on Apple Silicon and the model artifact we will distribute for DataFog Python.

## Theme: Backend Defaults (Dev) vs Deployment

- Dev default (Apple Silicon): Torch on MPS with bfloat16 autocast
  - Fast iteration, easy debugging, training parity
  - Use `mps` if available, else `cpu`; autocast to `bfloat16` on MPS
- Deployment/parity: ONNX Runtime as the canonical runtime
  - Same artifact across Python, Rust, and the desktop app
  - Providers: CoreML EP (mlprogram) on macOS → CPU fallback
  - Run ONNX parity tests in CI; quantize only after parity is locked

## Theme: No GLiNER SDK Imports

- Policy: Do not import any `gliner*` packages in DataFog runtime or API
- Only GLiNER-related item is the model we convert and download (ONNX + tokenizer)
- ADR 0001 added to formalize this policy and CI enforcement

## Theme: Downloaded Model Artifact (Recommended)

- Single ONNX full model: encoder + heads in one graph
- Rationale: one file to ship and load across Python, Rust, and desktop; avoids drift

### Contents
- `model.onnx`: Transformer encoder + SpanRep + count head + classifier
- `tokenizer.json` (or `vocab.json` + `merges.txt`) + `special_tokens_map.json`, `tokenizer_config.json`
- `model_config.json`: `max_width`, `token_pooling`, counting layer, label/class metadata
- License/notice for the base encoder

### I/O Signature
- Inputs
  - `input_ids`: int64, [B, T]
  - `attention_mask`: int64/bool, [B, T]
  - (Optional) schema position tensors if schema-embedding happens inside the graph
- Outputs
  - `class_logits`: float32/bf16, [B, ΣL]
  - `count_logits`: float32/bf16, [B, S, C]
  - `span_scores`: float32/bf16, [B, S, M, T, W] (+ masks); host handles thresholding/greedy formatting

### Variants
- Dev parity: fp32/bf16 ONNX
- Deploy size/speed: int8 ONNX (post-training quantization) if accuracy holds

### Tokenizer & Special Tokens
- Includes `[P] [C] [E] [R] [L] [SEP_STRUCT] [SEP_TEXT] [EXAMPLE] [OUTPUT] [DESCRIPTION]`
- Encoded as `additional_special_tokens` in tokenizer files

### Export Path (one-time)
- Load GLiNER2 checkpoint → export ONNX (encoder + heads)
- Bake span index/mask for `max_width` or accept as inputs
- Emit `model_config.json` + tokenizer bundle
- After export, DataFog only uses ONNX + tokenizer + config

### Size & Performance (ballpark)
- Base encoders (DistilBERT/MiniLM): ~65–250MB fp32; ~35–140MB bf16; ~25–90MB int8
- Heads add a few MB
- Full ONNX ~80–200MB unquantized; int8 reduces by ~30–50%

### Download & Cache Strategy
- Versioned artifact URL with checksum (SHA256)
- Local cache directory with verification and fallback re-download
- Memory-map ONNX where supported; lazy-load tokenizer/config

---

## Open Action Items

- Exporter
  - Build one-time ONNX exporter for GLiNER2 models (encoder + heads)
  - Define `model_config.json` schema and label/class mapping conventions
- Backend & CI
  - Implement backend switch (`torch`/`onnx`) with MPS/bf16 autocast helper
  - Add CI parity tests for ONNX (CoreML EP → CPU fallback)
  - Add CI policy guard to fail on any `import gliner*`
- Model & Hosting
  - Select initial encoder (current vs MiniLM/DistilBERT) for the first artifact
  - Decide quantization plan and acceptable drift thresholds
  - Set up artifact hosting (URL layout, checksums, versioning)
- SDK Surface
  - Confirm offsets API exposure and format
  - Add warmup/dry-run utilities and documentation snippets

## Decisions Locked (so far)

- Canonical runtime/artifact: ONNX (encoder + heads in one graph)
- Dev default on Apple Silicon: Torch (MPS) with bfloat16 autocast for iteration and debugging
- No GLiNER SDK imports: only model artifacts (exported ONNX + tokenizer + config)
- Model layout: single ONNX + tokenizer bundle + model_config.json

## Pre‑Dev Checklist (quick)

- Pick initial encoder (current vs MiniLM/DistilBERT)
- Define model_config.json schema (max_width, token_pooling, labels/classes mapping)
- Finalize tokenizer bundle and special tokens
- Exporter spec (I/O), bake span index/mask vs inputs, dry-run on one checkpoint
- CI: add parity tests (ONNX), policy guard (no `gliner*`), macOS runner for MPS
- Generate golden fixtures and record Apple Silicon baseline

## Current Discussion Focus

- Choosing ONNX as the canonical artifact and runtime for parity and deployment
- Using Torch on MPS with bf16 for day-to-day dev on Apple Silicon
- Enforcing “no GLiNER SDK” dependency policy; only model artifacts are GLiNER-related
- Defining the precise contents and I/O of the downloadable model bundle
