# VLA-Adapter fine-tuning evidence

This page summarizes a completed supervised LoRA fine-tuning run and the evaluation of its final assembled checkpoint. The values below were transcribed from saved training and evaluation records; they are not synthetic examples.

## Training and checkpoint

| Setting | Value |
| --- | --- |
| Task suite | LIBERO-Spatial |
| Adaptation | LoRA, rank 64, dropout 0 |
| Learning rate | 0.0002 |
| Configured batch size / accumulation | 4 / 4 |
| Inputs and objective | Proprioception enabled, image augmentation enabled, L1 action loss |
| Final training segment | Resumed at the logged step 90,000 |
| Final logged step | 150,000 |
| Checkpoint interval | 2,000 steps |

Selected fields from the saved end-of-run training summary:

```text
_step: 150000
VLA Train/Loss: 0.02554321
VLA Train/Learning Rate: 0.0002
```

The training pipeline recorded completion and a subsequent merge. The evaluation configuration identifies the same training run and specifies checkpoint step **150,000**. The loss is a logged training value, not a validation metric. The restart step does not establish that every optimizer or sampler state was restored exactly.

## Final checkpoint evaluation

LIBERO-Spatial simulation, using the suite's default initial states and 50 trials per task, in benchmark task order:

| Task index | Successes | Trials |
| ---: | ---: | ---: |
| 0 | 50 | 50 |
| 1 | 50 | 50 |
| 2 | 50 | 50 |
| 3 | 50 | 50 |
| 4 | 49 | 50 |
| 5 | 49 | 50 |
| 6 | 49 | 50 |
| 7 | 50 | 50 |
| 8 | 50 | 50 |
| 9 | 50 | 50 |
| **Total** | **497** | **500** |

**Success rate: 99.4%.** The standalone [evaluation audit](audit_libero.py) was checked against all 500 recorded episode outcomes. This is a single post-fine-tuning checkpoint result, not a measured gain over a matched baseline or a real-robot result. Raw logs, run IDs, weights, and training data are not included. See the [engineering write-up](vla-adapter.md) for the checkpoint-assembly failure and the checks it motivated.
