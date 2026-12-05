# Running SignRAE

Run the commands from the repository root after
[installing the package](../README.md#install) and preparing the
[datasets](../data/README.md) and [model assets](../third_party/README.md).

## Workspace paths

The default data, model and output roots are relative to the repository.
To use shared storage with the same subdirectory layout:

```bash
export SIGNRAE_DATA_ROOT=/path/to/packed/madis
export SIGNRAE_ASSETS_DIR=/path/to/SOKE/deps
export SIGNRAE_OUTPUT_DIR=/path/to/outputs/signrae
```

`SIGNRAE_DATA_ROOT` contains `Phoenix_2014T/`, `CSL-Daily/` and `How2Sign/`.
`SIGNRAE_ASSETS_DIR` contains `stats/`, `mbart-h2s-csl-phoenix/` and
`smpl_models/`. The preparation, validation and benchmark scripts use the
same roots. Use `--raw-root` with the preparation script to point it at your
source downloads.

If the datasets have a different layout, copy `configs/`, edit the dataset
roots under `data/` inside the copy, and point `SIGNRAE_CONFIG_DIR` to that
configuration directory. Use absolute paths for individually relocated data.
Individual asset overrides are listed [under third_party](../third_party/README.md).

## Check the inputs

```bash
python -m scripts.check_data
```

Use `--assets-only` before packing data. After packing, the command verifies
the train, dev and test clip counts and opens a pose from each split.
The two motion stages pool the training splits in the order shown in
[`configs/signrae.yaml`](../configs/signrae.yaml). The training commands open
train and dev. Prediction and scoring take an explicit split.

## Train and score in stages

```bash
bash scripts/reproduce.sh pretrain
bash scripts/reproduce.sh train all
bash scripts/reproduce.sh evaluate all val
bash scripts/reproduce.sh evaluate all test
```

Replace `all` in the train or evaluate command with `phoenix`, `csl`, or
`how2sign` to run one dataset. Both representation stages use all three
datasets. `pretrain jepa` and `pretrain ae` run the motion stages individually.

| Stage | Updates | Main output |
| --- | ---: | --- |
| Union Sign-JEPA | 60,000 | `outputs/signrae/jepa/jepa.pt` |
| Union autoencoder | 30,000 | `outputs/signrae/ae/ae.pt` |
| PHOENIX flow | 30,000 | `outputs/signrae/phoenix/checkpoints/model.pt` |
| CSL first flow | 60,000 | `outputs/signrae/csl_stage1/checkpoints/` |
| CSL continuation | 40,000 | `outputs/signrae/csl/checkpoints/model.pt` |
| How2Sign flow | 40,000 | `outputs/signrae/how2sign/checkpoints/model.pt` |

The flow uses per-dataset training latent statistics. The CSL continuation
loads both the stage-one autoencoder and generator to preserve those
statistics. The final flow uses its lowest dev flow-loss EMA checkpoint.
Sampling takes five Euler steps with predicted durations and temperature 1.0
for PHOENIX and How2Sign, or 0.7 for CSL.

Each training directory holds the resolved `config.yaml`, weights and
`metrics_history.jsonl`. Evaluation writes `predictions-val.npz` and
`metrics-val.json`, or the corresponding `test` files, in the same directory.
Use `SIGNRAE_OUTPUT_DIR=outputs/second-run` to launch another run with fresh
stage directories. `SIGNRAE_DEVICE=cuda:0` selects a GPU. The default seed is
0 and can be set with `SIGNRAE_SEED`.

## Reuse a checkpoint

Use a run directory containing its `config.yaml` and
`checkpoints/model.pt`. For example:

```bash
signrae predict --run outputs/signrae/csl --split test \
  --out outputs/signrae/csl/predictions-test.npz
signrae evaluate csl_smplx --split test \
  --predictions outputs/signrae/csl/predictions-test.npz
```

For your own inputs, create a JSONL file with one sentence per line.
`de_DGS`, `zh_CSL` and `en_ASL` are supported signing language codes.
Use the checkpoint trained for the corresponding dataset.

```json
{"name":"sample-1","text":"Good morning.","lang":"en_ASL"}
```

```bash
signrae predict --run outputs/signrae/how2sign --input sentences.jsonl \
  --out outputs/signrae/example.npz
```

The NPZ contains one float32 array of shape `[frames, 133]` for each input.
Keys are the input names with slashes replaced by double underscores.
