# Model assets

Use the SOKE normalization tensors and compact mBART encoder with its token
ID map, plus the neutral SMPL-X model. Download these assets separately and
place them at the paths below.

| Asset | Path under the repository |
| --- | --- |
| Pose normalization | `third_party/SOKE/deps/stats/mean.pt` and `std.pt` |
| Compact mBART | `third_party/SOKE/deps/mbart-h2s-csl-phoenix/` |
| SMPL-X neutral rig | `third_party/SOKE/deps/smpl_models/smplx/SMPLX_NEUTRAL.npz` |

Download the entire mBART directory, including the model weights,
`config.json`, tokenizer files, and `map_ids.pkl`. Use the SMPL-X
distributor's download for access to the neutral rig.
[SOKE pose mean](https://drive.google.com/file/d/1NH-eVtS0nNjMjCwae-A1ii5sxj44C3bo/view) ·
[SOKE pose standard deviation](https://drive.google.com/file/d/1FHHWS0GPM2s6S2PB2JHv4ufdEbzezuKW/view) ·
[SOKE compact mBART](https://drive.google.com/drive/folders/1GnaHrI0PC4ZRr-GK3FS2GXcQwlrpA5Gi) ·
[SMPL-X](https://smpl-x.is.tue.mpg.de/)

Set `SIGNRAE_ASSETS_DIR` to point to an external `deps/` directory. For
individual paths, use `SLP_SOKE_STATS` for the folder with the two tensors,
`SIGNRAE_MBART` for the mBART directory, or `SLP_SMPLX_DIR` for the directory
containing `smplx/`. Individual overrides take precedence. The mBART path
can be relocated while retaining the model identifier in a saved checkpoint.

```bash
python -m scripts.check_data --assets-only
```
