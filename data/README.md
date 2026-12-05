# Dataset preparation

Download the SMPL-X fits from the SOKE project and the corresponding official
split files. Use the published fits for all three training datasets.
[SOKE pose downloads](https://2000zrl.github.io/soke/) ·
[PHOENIX split files](https://drive.google.com/drive/folders/1Z2zjOH5wvwT7x_F6IycWAN-nh2wgJOx1) ·
[CSL-Daily split files](https://drive.google.com/drive/folders/17uPm6r5_DQ9CIYZonfwQLpw1XI8LeNEr) ·
[How2Sign split files](https://drive.google.com/drive/folders/1sPhBwmiWCXLZSHtM3fpotbz3BDgoYmco)

| Dataset | Raw inputs under `data/raw/soke/` |
| --- | --- |
| PHOENIX-2014T | Extract the fits to `Phoenix_2014T/{train,dev,test}/<clip>/*.pkl`. Place `phoenix14t.{train,dev,test}` in `Phoenix_2014T/`. |
| CSL-Daily | Place `csl-daily_pose.zip` in `_downloads/csl_fit/` and `csl_clean.{train,val,test}` in `CSL-Daily/`. |
| How2Sign | Place `{train,val,test}_poses.zip` in `_downloads/h2s_fit/` and the three `how2sign_realigned_<split>_preprocessed_fps.csv` files in `How2Sign/`. |

If an upstream download wraps the split files in extra directories, move the
listed files into the expected locations. Keep the CSL and How2Sign pose
archives zipped. The CSV files for How2Sign need the original `fps` column.

```bash
python -m scripts.prepare_data all
python -m scripts.check_data
```

The packer writes to `data/processed/madis/`. It accepts `phoenix`, `csl`,
or `how2sign` to pack one dataset and `--raw-root` for alternate downloads.
Set `SIGNRAE_DATA_ROOT` to use the same external output root for the packer
and all training and evaluation commands. The packer also accepts
`--packed-root` for a one-off output path. [Path setup](../docs/run.md#workspace-paths)

| Dataset | Train | Dev | Test |
| --- | ---: | ---: | ---: |
| PHOENIX-2014T | 7,092 | 519 | 642 |
| CSL-Daily | 18,399 | 1,077 | 1,176 |
| How2Sign | 30,938 | 1,722 | 2,316 |

The historical How2Sign split uses SOKE frame subsampling above 24 fps and
the SOKE failed-fit exclusion list. These are the clip counts for the
protocol used in the reported SignRAE table.
