# SSL_SLP · SignRAE

SignRAE generates 3D signing motion from text. This release contains the
implementation used for the reported SignRAE results on PHOENIX-2014T,
CSL-Daily and How2Sign.

## Install

```bash
git clone https://github.com/Hieuvu4438/SSL_SLP.git
cd SSL_SLP
python -m venv .venv
source .venv/bin/activate
python -m pip install -c configs/constraints.txt -e .
signrae --help
```

The pinned dependencies match the verified Python 3.13 environment. Full
training uses a CUDA-enabled PyTorch build and a GPU with bfloat16 support.

## Reproduce the results

Download the official [pose fits and annotations](data/README.md) and
[SOKE and SMPL-X assets](third_party/README.md), then run:

```bash
python -m scripts.prepare_data all
bash scripts/reproduce.sh all all test
```

The second command checks the split sizes, pretrains the shared Sign-JEPA
encoder and autoencoder, trains each dataset-specific flow, and saves
predictions and evaluation results under `outputs/signrae/`. The
[run guide](docs/run.md) covers separate stages, existing checkpoints,
development evaluation, inference from your own sentences, and paths for
data and model assets stored outside the clone.

| Test split | Clips | Body DTW-JPE ↓ | Hand DTW-JPE ↓ | Body DTW-PA-JPE ↓ | Hand DTW-PA-JPE ↓ |
| --- | ---: | ---: | ---: | ---: | ---: |
| PHOENIX-2014T | 642 | 4.88 | 6.44 | 4.31 | 1.28 |
| CSL-Daily | 1,176 | 6.08 | 8.07 | 5.43 | 1.46 |
| How2Sign | 2,316 | 6.99 | 10.03 | 6.22 | 2.33 |

These are the original seed-0 test results. Body PA is fitted on the 12
upper-body joints. The hand score averages separate left and right hand
errors. [Original test log](https://github.com/Hieuvu4438/SLP/blob/c3f512cf3af6f0a3cb4e75a4e2a87da8f7cf956e/results/test_access_log.jsonl)

| Directory | Contents |
| --- | --- |
| [methods/signrae](methods/signrae) | Model, training, data loader, sampler and evaluator |
| [configs](configs) | Benchmark hyperparameters, dataset paths and dependency constraints |
| [scripts](scripts) | Data preparation, split checks and training and evaluation commands |
| [docs](docs) | Run guide |
| [data](data) | Dataset setup and location for local data |
| [third_party](third_party) | Instructions for the assets used by SignRAE |
| [outputs](outputs) | Local checkpoints, training logs, predictions and metrics |
