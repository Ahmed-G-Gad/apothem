#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'research' 'results' 'paper' 'src/warmup_study' 'tests'

cat > 'README.md' <<'FIXTURE'
# warmup-study

Does learning-rate warmup still matter for small transformers trained with
AdamW? This repository holds the study design, the literature synthesis, the
training code and the analysis of 60 runs. The paper draft goes in `paper/`.
FIXTURE

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "warmup-study"
version = "0.3.0"
requires-python = ">=3.10"
dependencies = ["torch>=2.2", "numpy>=1.26", "scipy>=1.11"]
FIXTURE

cat > 'research/synthesis.md' <<'FIXTURE'
# Literature synthesis

## State of the art
- Transformers were introduced with a linear warmup then inverse-sqrt decay
  schedule (vaswani2017attention).
- Adam (kingma2015adam) and decoupled weight decay, AdamW
  (loshchilov2019decoupled), are the default optimizers for transformers.
- Warmup is linked to the large variance of Adam's adaptive learning rate in
  early steps; RAdam rectifies that variance (liu2020variance).
- Pre-LN placement of layer normalization trains stably without warmup in
  some settings (xiong2020layer).

## Gap
No controlled study measures the effect of warmup length on divergence rate
and final loss for transformers under 50M parameters with AdamW and Pre-LN.
FIXTURE

cat > 'research/study-design.md' <<'FIXTURE'
# Study design (frozen 2026-09-14)

## Prediction
H1: With Pre-LN and AdamW, warmup length has no effect on final validation
loss for models under 50M parameters.
H2: Without warmup, Post-LN models diverge more often than Pre-LN models.

## Variables
- Independent: warmup steps {0, 500, 2000}; norm placement {Pre-LN, Post-LN}.
- Dependent: final validation loss at 20k steps; divergence (loss is NaN or
  > 10 at any step).
- Controls: peak learning rate 6e-4, batch 256, cosine decay, weight decay 0.1.

## Sample
6 conditions x 10 seeds = 60 runs, 25M-parameter decoder, WikiText-103.

## Analysis plan
Two-sided Welch t-test per contrast, Holm correction, report effect sizes
(Cohen's d) with 95% bootstrap CIs.
FIXTURE

cat > 'results/analysis.md' <<'FIXTURE'
# Analysis (60 of 60 runs complete)

| id | contrast | effect | 95% CI | status |
| -- | -------- | ------ | ------ | ------ |
| R1 | Pre-LN: warmup 0 vs 2000, final val loss | d = 0.08 | [-0.71, 0.86] | confirmed null |
| R2 | No warmup: Post-LN vs Pre-LN divergence | 7/10 vs 0/10 | [0.38, 0.92] (risk diff) | confirmed |
| R3 | Post-LN: warmup 500 vs 2000, final val loss | d = 0.94 | [0.05, 1.83] | fragile |

## Notes
- R3 loses significance when seed 7 (a late loss spike) is excluded.
- Deviation: run postln-w0-s3 was restarted once after a node failure; the
  restart used the same seed and data order.
FIXTURE

cat > 'references.bib' <<'FIXTURE'
@inproceedings{vaswani2017attention,
  title     = {Attention Is All You Need},
  author    = {Vaswani, Ashish and Shazeer, Noam and Parmar, Niki and Uszkoreit, Jakob and Jones, Llion and Gomez, Aidan N. and Kaiser, Lukasz and Polosukhin, Illia},
  booktitle = {Advances in Neural Information Processing Systems},
  year      = {2017}
}

@inproceedings{kingma2015adam,
  title     = {Adam: A Method for Stochastic Optimization},
  author    = {Kingma, Diederik P. and Ba, Jimmy},
  booktitle = {International Conference on Learning Representations},
  year      = {2015}
}

@inproceedings{loshchilov2019decoupled,
  title     = {Decoupled Weight Decay Regularization},
  author    = {Loshchilov, Ilya and Hutter, Frank},
  booktitle = {International Conference on Learning Representations},
  year      = {2019}
}

@inproceedings{liu2020variance,
  title     = {On the Variance of the Adaptive Learning Rate and Beyond},
  author    = {Liu, Liyuan and Jiang, Haoming and He, Pengcheng and Chen, Weizhu and Liu, Xiaodong and Gao, Jianfeng and Han, Jiawei},
  booktitle = {International Conference on Learning Representations},
  year      = {2020}
}

@inproceedings{xiong2020layer,
  title     = {On Layer Normalization in the Transformer Architecture},
  author    = {Xiong, Ruibin and Yang, Yunchang and He, Di and Zheng, Kai and Zheng, Shuxin and Xing, Chen and Zhang, Huishuai and Lan, Yanyan and Wang, Liwei and Liu, Tieyan},
  booktitle = {International Conference on Machine Learning},
  year      = {2020}
}

@article{merity2016pointer,
  title   = {Pointer Sentinel Mixture Models},
  author  = {Merity, Stephen and Xiong, Caiming and Bradbury, James and Socher, Richard},
  journal = {arXiv preprint arXiv:1609.07843},
  year    = {2016}
}
FIXTURE

cat > 'src/warmup_study/__init__.py' <<'FIXTURE'
"""Warmup-length study for small transformers."""
FIXTURE

cat > 'src/warmup_study/schedule.py' <<'FIXTURE'
import math


def lr_at(step: int, peak: float, warmup: int, total: int) -> float:
    """Linear warmup to peak, then cosine decay to zero."""
    if warmup > 0 and step < warmup:
        return peak * (step + 1) / warmup
    progress = (step - warmup) / max(1, total - warmup)
    return 0.5 * peak * (1.0 + math.cos(math.pi * min(1.0, progress)))
FIXTURE

cat > 'tests/test_schedule.py' <<'FIXTURE'
from warmup_study.schedule import lr_at


def test_peak_reached_after_warmup():
    assert abs(lr_at(499, 6e-4, 500, 20000) - 6e-4) < 1e-12


def test_no_warmup_starts_at_peak():
    assert lr_at(0, 6e-4, 0, 20000) == 6e-4
FIXTURE

cat > 'paper/.keep' <<'FIXTURE'
FIXTURE
