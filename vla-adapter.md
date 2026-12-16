# VLA-Adapter: LoRA fine-tuning and LIBERO evaluation

**Scope:** Engineering and evaluation with the upstream model, not a new model architecture or an RL experiment.

[Training configuration and benchmark evidence](vla-evidence.md)

## Failure mode: a loadable checkpoint can still be wrong

An early 1,000-step training smoke test produced an adapter and separate action/proprioception components. The first manual assembly applied the adapter to a randomly initialized base instead of loading the pretrained VLM. The resulting rollouts were unusable; that was not a valid test of what the adapter had learned.

If a LoRA layer represents an update ΔW to a pretrained weight matrix W, the merged matrix is W + ΔW. The adapter contains ΔW, not W. A merge may succeed structurally even when W is wrong. Before interpreting a behavior score, verify base checkpoint provenance and compare merged-model outputs against adapter-on-base outputs on the same inputs (with the same preprocessing and inference settings).

## Workflow

1. Start with a small smoke run and check that the training path produces all expected components. Preserve the base checkpoint identity, adapter configuration, action head, proprioception projector, and dataset normalization together.
2. When restarting, verify which parts were restored. The training step printed by the logger is not proof that optimizer state, schedule, or sampler state were restored. Keep partial restarts distinct from exact resumption.
3. Load the pretrained base before applying and merging the LoRA update. Check processor and normalization compatibility before scoring the full suite.
4. Evaluate the final assembled checkpoint on LIBERO-Spatial with a fixed trial count for every task. A small smoke evaluation is a gate, not the final score. Check per-task and aggregate totals independently.

The experiment is simulation-only. It is not a controlled baseline-improvement study and does not establish performance on physical robots. The standalone audit in this repository is a newly prepared portfolio sample, not a copy of the original training code.
