# DataFog Python — Master Backlog

This is the canonical backlog for the DataFog Python SDK rewrite. Update and reference this file in PRs and planning.

## Decisions To Confirm

- [ ] Canonical model artifact: ONNX (fp32/bf16); optional int8 — confirm
- [ ] Dev backend default: Torch MPS bf16 for internal iteration vs ONNX for full parity — decide
- [ ] Encoder choice for bundling (current vs MiniLM/DistilBERT)
- [ ] Quantization targets and tolerances
- [ ] Public offsets API inclusion (v1 or add‑on)

## Epics and Tasks

### E1 — Compatibility Layer and Goldens
- [ ] `GLiNER2` facade with identical signatures and defaults
- [ ] Schema builder parity (auto‑finish, ordering, thresholds, descriptions)
- [ ] Result formatting parity (dedup, overlap policy)
- [ ] Golden cases import from current SDK and fixture generation
- [ ] Parity tests: single + batch, entities + structures + classifications
- [ ] CI guard: fail build if any `import gliner` or `from gliner` appears anywhere (policy enforcement)

### E2 — Core Pipeline
- [ ] Tokenization split (custom splitter for offsets + HF fast tokenizer for encoder)
- [ ] Packing and dynamic padding; batch collation utilities
- [ ] Text↔token offset mapping and validation helpers
- [ ] Schema hashing + caching strategy

### E3 — Runtimes
- [ ] OnnxRuntime (canonical): session init, providers (CoreML EP → CPU), I/O adapters
- [ ] TorchRuntime (optional): MPS bf16 autocast, CPU fallback, thread knobs (for DataFog-native models only)
- [ ] Shared runtime interface and tests

### E4 — Heads and Scoring
- [ ] SpanRep: vectorized computation; span indices/masks precomputation
- [ ] Local `SpanRepLayer` (markerV0 parity) to replace `gliner.modeling.span_rep` and remove the `gliner` dependency
- [ ] Count heads: LSTM, MoE, v2; count logits; count‑aware embedding
- [ ] Classifier MLP; activation policy (auto/softmax/sigmoid)
- [ ] Vectorized einsum scoring and early thresholding

### E5 — Export and Quantization
- [ ] One-time ONNX exporter for GLiNER2 models (encoder+heads); opset and dynamic axes decisions
- [ ] Graph optimization passes; shape‑safe
- [ ] Optional int8/PTQ; drift evaluation against goldens

### E6 — Add‑On Utilities
- [ ] `extract_with_offsets`
- [ ] `highlight`
- [ ] `strict_schema`
- [ ] `to_pydantic` / `to_dataclass`
- [ ] `streaming_extract`
- [ ] `dry_run`
- [ ] `warmup`
- [ ] `export_onnx` / `export_torchscript`
- [ ] `set_device` / `set_num_threads`
- [ ] `explain`

### E7 — Rust Parity (shared artifacts)
- [ ] Schema structs + builder (serde)
- [ ] Tokenizers crate config with special tokens
- [ ] ONNX runtime bindings; I/O adapters
- [ ] Golden tests vs Python ONNX

### E8 — Desktop Bundling
- [ ] Model selection and quantization
- [ ] Memory‑mapped loads and warmup
- [ ] Provider selection per platform; CoreML EP on macOS
- [ ] Size/perf validation matrix

### E9 — Testing & CI
- [ ] Unit tests (schema, offsets, formatting, cache)
- [ ] Golden tests (Torch default); ONNX behind flag
- [ ] macOS CI for MPS; parity workflows
- [ ] Benchmarks and reporting
 - [ ] Build and verify gliner‑free wheels (dependency audit); enforce via CI policy
 - [ ] Static policy checks: search for forbidden imports (`gliner*`), and verify only sanctioned deps

## Deliverables

- v0: Compatibility layer passing goldens; Torch dev default with MPS
- v1: New core + ONNX backend; documented performance gains
- v1.x: Add‑ons; Rust crate parity; desktop packaging guides

## Risks

- Export gaps and op coverage → staged exporter, early CI
- Offsets correctness → property tests and sample‑based verification
- Perf regressions → benchmarks on representative shapes in CI
