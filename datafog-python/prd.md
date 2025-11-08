# DataFog Python SDK (GLiNER2‑Compatible) — PRD

## Overview

DataFog Python is a ground‑up rewrite of the GLiNER2 Python SDK with a cleaner architecture, higher efficiency, and a pluggable runtime that aligns with a companion Rust crate and a lightweight desktop app. It preserves the existing GLiNER2 API (for drop‑in adoption) and adds a modern developer experience (better debugging, caching, exports, and deterministic outputs).

- Product name: DataFog Python SDK
- Primary users: ML/engineering teams building information extraction and classification pipelines, and desktop app integrators.
- Platforms: Python 3.9+, macOS (Apple Silicon), Linux, Windows. Deploy target includes Rust crate consumers via shared ONNX.

## Goals

- API compatibility: Exact behavioral parity with GLiNER2 public API (where enabled).
- Performance: Faster preprocessing, batching, and span scoring; mixed precision on Apple Silicon; ONNX export for CPU.
- Portability: Single ONNX artifact shared by Python, Rust, and desktop app.
- Determinism: Golden tests lock schema ordering and formatted outputs.
- Developer UX: Simple backend switching (Torch vs ONNX), warmup, dry‑run, and offsets utilities.

## Non‑Goals

- Re‑training base encoders or producing new SOTA benchmarks.
- Maintaining multiple inference graphs per platform beyond Torch/ONNX.
- Proprietary telemetry; the SDK will be telemetry‑free by default.

## Use Cases

- Schema‑driven extraction: entities, JSON structures, and document classification in one pass.
- Batch processing with dynamic padding and high throughput.
- Desktop packaging: bundled model for fully offline use.

## Success Metrics

- Parity: 100% JSON equality vs golden fixtures across representative tasks.
- Speed: ≥20% latency reduction vs current SDK on common shapes (Apple Silicon MPS).
- Portability: ONNX parity tests pass within tolerance on macOS/Windows/Linux CPU.
- Size: Quantized deploy artifact ≤100MB when acceptable accuracy retained.

## Constraints & Assumptions

- No GLiNER/GLiNER2 SDK runtime dependency: the SDK must not import `gliner*` packages; the only GLiNER-related artifact is the downloadable model.
- Canonical model artifact for parity is ONNX (encoder + heads). Torch/TorchScript support is optional for our own training or future models.
- Dev environment is mostly Apple Silicon; Torch on MPS with bf16 autocast is acceptable for internal experimentation, but parity and shipping rely on ONNX.
- Existing GLiNER2 models can be converted once via an exporter into a standalone ONNX artifact.

## Key Decisions

- Dev default: Torch (MPS, bf16) with quick ONNX parity checks.
- Deploy default: ONNX; optional int8 quantized variant for CPU desktop.
- Encoders: Start with current HF model; evaluate MiniLM/DistilBERT for bundling.

## Risks & Mitigations

- Torch↔ONNX drift: Golden parity tests and CI gating; early export validation.
- Tokenization offsets: Keep custom splitter for offsets; unit tests on offsets API.
- Desktop runtime size: Quantization + smaller encoders; memory‑mapped loads.
- Apple Silicon variability: Prefer bf16 autocast; guard MPS fallbacks.

## Milestones (high‑level)

- M1: Compatibility layer + golden tests
- M2: New core + perf + ONNX export
- M3: Rust crate parity + shared goldens
- M4: Desktop bundling + size/perf validation

## Links

- Architecture: datafog-python/architecture.md
- Backlog (master): datafog-python/tasks.md
- GLiNER2 technical primer: notes/technical_primer.md
