# VLA fine-tuning and evaluation portfolio

Two work samples in robot learning. The first documents a VLA-Adapter supervised fine-tuning and evaluation workflow. The second is a technical study note for OpenPI π0.5; it does **not** claim a completed π0.5 training run.

| Sample | What it demonstrates |
| --- | --- |
| [VLA-Adapter / LIBERO-Spatial](vla-adapter.md) · [run evidence](vla-evidence.md) | LoRA checkpoint assembly, restart checks, and per-task evaluation auditing |
| [OpenPI π0.5](pi05.md) | Dataset and normalization preflight, checkpoint verification, and evaluation design |

## Run the small evaluation audit

The standalone Python utility in this portfolio checks the plain-text LIBERO summary format. It verifies that there is exactly one task summary per expected task, that each rate is compatible with integer success counts, and that the resulting counts agree with the final report. It rejects incomplete logs instead of treating them as failed robot trials. No GPU or external dependencies are needed.

```sh
python audit_libero.py examples/synthetic.log --tasks 2 --trials-per-task 5
python -m unittest discover -s tests
```

The bundled example is synthetic, not a benchmark result. This portfolio contains no source trees, model weights, internal logs, or lab datasets. The upstream implementations are [VLA-Adapter](https://github.com/OpenHelix-Team/VLA-Adapter), [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO), and [OpenPI](https://github.com/Physical-Intelligence/openpi).
