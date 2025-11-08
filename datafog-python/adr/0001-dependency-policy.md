# ADR 0001 — Dependency Policy: No GLiNER SDK Imports

## Status

Accepted

## Context

We are rebuilding the Python SDK from the ground up. The only GLiNER-related asset we should use is the model artifact itself. Depending on the GLiNER SDK at runtime would defeat the purpose of a clean, independent implementation and complicate distribution and Rust/desktop parity.

## Decision

- No `gliner*` imports anywhere in the DataFog SDK runtime or API.
- The canonical model artifact for parity will be a self-contained ONNX file (encoder + heads) exported once from the GLiNER2 model, plus tokenizer files.
- Optional Torch/TorchScript runtimes are allowed only for DataFog-native models (and must not import GLiNER code).
- CI will enforce this with a static check that fails on any `import gliner` or `from gliner`.

## Consequences

- We need a one-time exporter to produce a standalone ONNX artifact from GLiNER2 models.
- DataFog loads only ONNX + tokenizer assets at runtime, enabling cross-language parity (Python + Rust + desktop).
- Debugging internals via ONNX is harder than Torch, but we’ll keep TorchRuntime optional for our own training.

## Alternatives Considered

- Load GLiNER weights directly via PyTorch and replicate architecture: Risky without relying on GLiNER code; fragile to name/shape changes; more maintenance.
- CoreML-only artifacts: Good for macOS but diverges from Rust and other platforms; ONNX remains the most portable.

