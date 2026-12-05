"""Verify the SignRAE assets, packed splits and expected clip counts."""

from __future__ import annotations

import argparse

import numpy as np

from methods.signrae.cli import load_release_config
from methods.signrae.data import load_split, load_stats
from methods.signrae.paths import ASSET_ROOT, asset_path


def main() -> None:
    config = load_release_config()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", default="all", choices=("all", *config["datasets"]))
    parser.add_argument("--assets-only", action="store_true")
    args = parser.parse_args()
    stats = asset_path(ASSET_ROOT / "stats", "SLP_SOKE_STATS")
    mbart = asset_path(config["method"]["text"]["model"], "SIGNRAE_MBART")
    smplx = asset_path(ASSET_ROOT / "smpl_models", "SLP_SMPLX_DIR")
    required = [stats / "mean.pt", stats / "std.pt", mbart / "config.json",
                mbart / "map_ids.pkl", mbart / "sentencepiece.bpe.model",
                smplx if smplx.is_file() else smplx / "smplx/SMPLX_NEUTRAL.npz"]
    if not any((mbart / name).is_file() for name in ("pytorch_model.bin", "model.safetensors")):
        required.append(mbart / "pytorch_model.bin")
    missing = [path for path in required if not path.is_file()]
    if missing:
        parser.exit(1, "Missing SignRAE assets:\n" + "\n".join(str(path) for path in missing) + "\n")
    mean, std = load_stats(stats)
    if mean.shape != (133,) or std.shape != (133,) or not np.isfinite(mean).all() or not (
            np.isfinite(std).all() and (std > 0).all()):
        parser.exit(1, "Expected finite 133-D normalization statistics with positive scales\n")
    print("SOKE and SMPL-X assets found")
    if args.assets_only:
        return

    datasets = config["datasets"]
    names = datasets if args.dataset == "all" else (args.dataset,)
    for name in names:
        dataset = datasets[name]
        for split, expected in dataset["expected_clips"].items():
            clips = load_split(dataset, split, stats)
            actual = len(clips)
            if actual != expected:
                parser.exit(1, f"{name} {split}: found {actual:,} clips, expected {expected:,}\n")
            pose = clips.targets[0]
            if pose.ndim != 2 or pose.shape[1] != 133 or not np.isfinite(pose).all():
                parser.exit(1, f"{name} {split}: invalid packed pose\n")
            print(f"{name:21} {split:5} {actual:6,} clips")


if __name__ == "__main__":
    main()
