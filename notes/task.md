# GLiNER2 SDK Rebuild — Master Task List

This is the canonical task list for the GLiNER2 SDK rebuild. All work should reference and update this document as the source of truth.

## Objectives

- [ ] API parity: exact surface and behavior with current SDK.
- [ ] Higher efficiency: faster preprocessing, batching, and span scoring.
- [ ] Pluggable runtimes: PyTorch (dev) and ONNX (deploy).
- [ ] Cross‑language parity: shared model for Python and Rust.
- [ ] Deterministic outputs: golden tests to lock behavior.

## Decisions To Confirm

- [ ] Default backend for dev: Torch fp16 or ONNX.
- [ ] Deploy backend for desktop: ONNX int8 or Torch+quant.
- [ ] Encoder size for bundling: keep current vs. smaller (e.g., MiniLM/DistilBERT).
- [ ] Quantization target(s): fp16 GPU, int8 CPU, or both.
- [ ] Priority add‑ons (pick top 3–5 from Architecture notes).

## Phase 1 — Compatibility Wrapper

- [ ] Scaffold new package `gliner2_sdk` while preserving public names in `__init__`.
- [ ] Implement thin facade `GLiNER2` with identical methods/signatures.
- [ ] Route through existing implementation to capture golden outputs.
- [ ] Add unit tests for: `extract`, `extract_entities`, `classify_text`, `extract_json`, batch variants.
- [ ] Add schema builder tests: ordering, thresholds, descriptions, auto‑finish behavior.
- [ ] Establish golden fixtures (seeded texts, schemas, outputs).

Deliverables:
- [ ] Passing tests showing exact parity vs existing SDK.
- [ ] Golden fixtures (`tests/data/*.json`).

## Phase 2 — Clean Core + Performance

- [ ] Introduce internal modules: `api/`, `schema/`, `pipeline/`, `runtime/`, `heads/`, `formatters/`, `cache/`.
- [ ] Implement schema caching (hash → tokens/embeddings).
- [ ] Dynamic padding + micro‑batch enforcement in encoder path.
- [ ] Vectorized span scoring; reuse precomputed span indices.
- [ ] Fast tokenizer path (HF fast tokenizer) for encoder; keep custom splitter for offsets.
- [ ] Mixed precision (fp16) and optional 8‑bit encoder weights.
- [ ] Add ONNX export + runtime backend (feature‑toggled).
- [ ] Keep exact outputs; validate against golden fixtures.

Deliverables:
- [ ] Benchmark notes (before/after) for representative inputs.
- [ ] ONNX export script and runtime adapter.

## Phase 3 — Rust Crate

- [ ] Create `gliner2` Rust crate with `serde` schema structs and fluent builder.
- [ ] Tokenization via `tokenizers` crate with added special tokens.
- [ ] ONNXRuntime backend (default) with shared exported model.
- [ ] API parity: `extract`, `extract_entities`, `classify_text`, `extract_json`, batch variants.
- [ ] Golden test suite consuming Python‑produced fixtures.

Deliverables:
- [ ] Crate with examples and tests passing on CI.

## Phase 4 — Desktop Bundling

- [ ] Choose encoder + quantization strategy for size/perf target.
- [ ] Package model as `safetensors` and/or ONNX, memory‑mapped load.
- [ ] Ship platform runtimes (e.g., ONNX Runtime) in app bundle.
- [ ] Warmup path and runtime tuning (`set_device`, threads).
- [ ] Validate codesigning/notarization implications (macOS) and AV on Windows.

Deliverables:
- [ ] Build scripts and integration docs for app bundling.

## Add‑On Functions (Prioritize)

- [ ] `extract_with_offsets(text, schema)`: also returns char/token spans.
- [ ] `highlight(text, entities)`: inline markup or ranges for UI.
- [ ] `strict_schema(schema)`: validate thresholds/types/choices; helpful errors.
- [ ] `to_pydantic(schema)` / `to_dataclass(schema)`: typed models.
- [ ] `streaming_extract(text, schema)`: chunked long‑doc extraction.
- [ ] `dry_run(schema)`: show inferred prompt tokens and field order.
- [ ] `warmup(schema, device)`: pre‑encode schema + tiny pass.
- [ ] `export_onnx(path)` / `export_torchscript(path)`.
- [ ] `set_device(device)` / `set_num_threads(n)`.
- [ ] `explain(scores)`: confidences and top‑k alternatives per field.
- [ ] `map(texts, fn=schema)`: robust parallel batch map.

## Testing & Quality Gates

- [ ] Golden parity tests vs current SDK (unit + JSON fixtures).
- [ ] Backend parity tests (Torch vs ONNX) within tolerances.
- [ ] Performance benchmarks (latency, throughput, memory) documented.
- [ ] Deterministic ordering and deduplication verified.

## Risks & Mitigations

- Output drift after refactor → Golden fixtures + CI checks.
- Backend divergence (Torch vs ONNX) → Export tests, op coverage checks.
- Desktop runtime size → quantization + smaller encoder option.
- Tokenization offsets mismatch → preserve current splitter for offsets; test offsets API.

## Milestones & Dates (to fill)

- [ ] M1: Parity wrapper + tests passing — {date}
- [ ] M2: Clean core + perf + ONNX backend — {date}
- [ ] M3: Rust crate parity + tests — {date}
- [ ] M4: Desktop bundling ready — {date}

## Next Actions

- [ ] Confirm decisions in “Decisions To Confirm”.
- [ ] Approve Phase 1 scaffold structure and test plan.
- [ ] Pick top 3 add‑ons to land first.

