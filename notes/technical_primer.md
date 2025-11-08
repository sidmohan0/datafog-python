# Technical Primer — GLiNER2 Base Model and Training

This primer summarizes the GLiNER2 architecture as implemented here and aligns it to the paper:

- Title: "GLiNER2: An Efficient Multi-Task Information Extraction System with Schema-Driven Interface"
- Authors: Urchade Zaratiana; Gil Pasternak; Oliver Boyd; George Hurn-Maloney; Ash Lewis
- DOI: https://doi.org/10.48550/arXiv.2507.18546
- PDF (local): notes/2507.18546v1.pdf

Where the paper provides terminology or conventions, we follow them; when not explicitly stated, details are based on this codebase.

## Problem Setting

GLiNER2 is a unified, schema‑conditioned information extraction model that supports:
- Entity extraction (NER‑like)
- Document‑level classification (single or multi‑label)
- Structured extraction (JSON‑like records with multiple fields per instance)

A user declares tasks via a schema (entities, classifications, and JSON structures). The model linearizes this schema into a prompt‑like sequence, encodes text + schema jointly, and predicts counts, spans, and class labels.

## Model Overview (Paper‑aligned)

- Encoder: a pretrained Transformer encoder (HF model family), chosen for efficiency; this repo defaults to `bert-base-uncased` but supports others.
- Tokenizer: a HF tokenizer with added special tokens to encode schema semantics.
- Span representation: `SpanRepLayer` (markerV0) encodes contiguous spans up to `max_width` per start position.
- Heads (multi‑task):
  - Counting: Predicts per‑structure instance count and conditions field embeddings on predicted count steps.
  - Classification: An MLP over label embeddings (document‑level).
  - Span scoring: Similarity between text span reps and count‑aware field embeddings via vectorized einsum.

### Special Tokens and Schema‑Driven Interface

Schema is transformed into a token sequence with markers:
- `[P]`: parent prompt token (task root)
- `[C]`: child/field marker (also `[E]` for entities, `[R]` for relations)
- `[DESCRIPTION]`, `[EXAMPLE]`, `[OUTPUT]`: enrich label semantics with descriptions or few‑shot examples
- `[SEP_STRUCT]`, `[SEP_TEXT]`: delimiters in formatting modes

The linearization preserves field/entity order and can include label descriptions and/or few‑shot examples to strengthen grounding (controlled during training/inference).

## Training Objectives

Let `pc_embeddings` be the schema embeddings for a structure (stacked over `[P]` then fields).

1) Classification loss (document‑level)
- Collect all classification schemas; for each, stack field embeddings (one per label, skipping `[P]`).
- Apply MLP classifier → logits; use BCEWithLogits for multi‑label (and generally a binary format per label).
- Activation at inference: sigmoid for multi‑label, softmax otherwise (or auto based on `multi_label`).

2) Structure (span) loss
- Compute span representations `h` for the text (all start positions and widths up to `max_width`).
- Project field embeddings with count‑aware module: `struct_proj = count_embed(pc_embeddings[1:], gold_count)` producing L×M×D (L = count steps; M = fields).
- Compute scores via `einsum('lkd,bpd->bplk', h, struct_proj)` where b indexes batch or position; loss is BCEWithLogits against gold span indicators.
- Negative span masking: randomly down‑weights loss on negative spans to mitigate unlabeled entity problem.

3) Count loss
- Predict counts for non‑entity structures via `count_pred([P] embedding)` and cross‑entropy vs. gold count (capped at 19 in current code).

Total loss = classification + structure + count (summed per sample).

## Data Pipeline and Augmentation

- `SchemaTransformer` linearizes schemas and applies stochastic sampling during training:
  - JSON structures: randomly remove whole structures or fields; shuffle fields; synthetic field labels (e.g., `field 1`, `field 2`) with mapped descriptions.
  - Entities: may remove the entire entity structure or individual entities; shuffle order.
  - Relations: (present in infra) may randomly remove/swap head-tail order.
  - Classifications: may remove entire classification or labels; optionally inject synthetic labels; optionally ensure true label presence.
- Classification prefix: concatenates classification fields and options into a compact in‑schema format to bias the encoder.

## Inference Pipeline

- Build/receive a schema; auto‑finish any open builders.
- Transform into schema tokens; format text and schema into encoder inputs with mapping to text tokens.
- Encode batched texts with dynamic padding.
- Extract per‑schema embeddings; compute span reps; perform:
  - Classification: classify using MLP over label embeddings; select top label(s) with threshold.
  - Spans: predict count; compute field×span scores; threshold per field/entity with overrides.
- Format results deterministically:
  - Preserve user‑declared order
  - Greedy non‑overlap selection by confidence, then by position
  - Deduplicate (case‑folded) while preserving first occurrence

## Counting Modules

- `CountLSTM`: GRU unrolled over count steps with positional embeddings; projector combines GRU output and field embeddings.
- `CountLSTMoE`: Adds a Mixture‑of‑Experts FFN routed by a small gating network per step.
- `CountLSTMv2`: GRU + a small transformer block (downscaled) to refine step embeddings.

## Efficiency Considerations

- Dynamic padding for batch encoding; memory‑aware micro‑batching.
- Schema/result caching by schema hash.
- Vectorized span scoring; precompute span indices/masks; avoid Python loops.
- Mixed precision on GPU; optional 8‑bit encoders; ONNX export with graph optimizations.

## Paper Anchors

- Title and abstract identify GLiNER2 as an efficient, schema‑driven, multi‑task IE system.
- The implementation aligns with a schema‑conditioned encoder, unified span/class/structure heads, and a counting mechanism for repeated instances.
- The code includes inference‑time conveniences (auto schema finishing, order preservation, configurable thresholds) consistent with a practitioner‑friendly interface.

When mapping the paper in detail, cross‑reference:
- Problem formulation and schema‑conditioning
- Span representation and structured scoring
- Count prediction architectures (LSTM, MoE, transformer‑refined)
- Negative span masking (unlabeled entity mitigation)
- Data augmentation via schema sampling (shuffling, removals, synthetic labels)

## Open Questions / Alignments with Paper

- Exact choice of encoder and token pooling vs. this implementation’s `token_pooling` option (`first`, `mean`, `max`).
- Specifics of the span representation “markerV0” and its alternatives.
- Ablations on counting head variants (LSTM vs. MoE vs. v2 Transformer).
- Empirical thresholds and calibration strategies for structured extraction.

Action items to tighten alignment:
- Extract section mapping (figures/equations) from the local PDF and annotate this primer with precise references.
- Note any architectural or training deviations if present (e.g., exact activation choices, pooling defaults, cap on counts, thresholds).
