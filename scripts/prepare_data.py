"""Pack the SOKE frame-level fits into the clip layout consumed by SignRAE."""

from __future__ import annotations

import argparse
import pickle
import shutil
from collections import defaultdict
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

import numpy as np

from methods.signrae.data import SMPLX_KEYS
from methods.signrae.paths import DATA_ROOT, relocate


def read_frame(path: Path) -> dict:
    with path.open("rb") as handle:
        return pickle.load(handle)


def write_clip(frames, destination: Path) -> None:
    values = list(frames)
    packed = {key: np.stack([frame[key] for frame in values]).astype(np.float32)
              for key in SMPLX_KEYS}
    with NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            pickle.dump(packed, handle)
            handle.close()
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)


def pack_phoenix(raw: Path, packed: Path) -> None:
    raw, packed = raw / "Phoenix_2014T", packed / "Phoenix_2014T"
    for split in ("train", "dev", "test"):
        directory = packed / "poses_video_level" / split
        directory.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(raw / f"phoenix14t.{split}", packed / f"phoenix14t.{split}")
        count = 0
        for clip in sorted((raw / split).iterdir()):
            target = directory / f"{clip.name}.pkl"
            if target.is_file():
                continue
            frames = sorted(clip.glob("*.pkl"))
            if frames:
                write_clip((read_frame(path) for path in frames), target)
                count += 1
        print(f"PHOENIX {split}: {count} clips packed", flush=True)


def pack_zip(archive_path: Path, directory: Path, suffix: str) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive_path) as archive:
        clips: dict[str, list[str]] = defaultdict(list)
        for member in archive.namelist():
            parts = PurePosixPath(member).parts
            if len(parts) == 3 and parts[1] != ".." and parts[2].endswith(suffix):
                clips[parts[1]].append(member)
        if not clips:
            raise ValueError(f"No pose frames matching {suffix!r} in {archive_path}")
        for clip, frames in sorted(clips.items()):
            target = directory / f"{clip}.pkl"
            if not target.is_file():
                write_clip((pickle.loads(archive.read(member)) for member in sorted(frames)), target)
    print(f"{archive_path.name}: {len(clips)} clip files available", flush=True)


def pack_csl(raw: Path, packed: Path) -> None:
    output = packed / "CSL-Daily"
    output.mkdir(parents=True, exist_ok=True)
    for split in ("train", "val", "test"):
        name = f"csl_clean.{split}"
        shutil.copyfile(raw / "CSL-Daily" / name, output / name)
    pack_zip(raw / "_downloads/csl_fit/csl-daily_pose.zip", output / "poses_video_level", ".pkl")


def pack_how2sign(raw: Path, packed: Path) -> None:
    output = packed / "How2Sign"
    for split in ("val", "test", "train"):
        name = f"how2sign_realigned_{split}_preprocessed_fps.csv"
        annotations = output / split / "re_aligned"
        annotations.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(raw / "How2Sign" / name, annotations / name)
        pack_zip(raw / "_downloads/h2s_fit" / f"{split}_poses.zip",
                 output / "poses_video_level" / split / "poses", "_3D.pkl")


def main() -> None:
    packers = {"phoenix": pack_phoenix, "csl": pack_csl, "how2sign": pack_how2sign}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("all", *packers))
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/soke"))
    parser.add_argument("--packed-root", type=Path,
                        default=relocate(DATA_ROOT, DATA_ROOT, "SIGNRAE_DATA_ROOT"))
    args = parser.parse_args()
    for pack in packers.values() if args.dataset == "all" else (packers[args.dataset],):
        pack(args.raw_root, args.packed_root)


if __name__ == "__main__":
    main()
