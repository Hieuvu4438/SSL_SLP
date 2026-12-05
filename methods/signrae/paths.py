"""Default dataset and model asset paths relative to the experiment workspace."""

import os
from pathlib import Path

DATA_ROOT = Path("data/processed/madis")
ASSET_ROOT = Path("third_party/SOKE/deps")


def relocate(path: str | Path, default_root: Path, setting: str) -> Path:
    """Apply a root override to default paths while retaining explicit paths."""
    path = Path(path).expanduser()
    root = os.environ.get(setting)
    if root and path.is_relative_to(default_root):
        return Path(root).expanduser() / path.relative_to(default_root)
    return path


def asset_path(path: str | Path, setting: str) -> Path:
    if override := os.environ.get(setting):
        return Path(override).expanduser()
    return relocate(path, ASSET_ROOT, "SIGNRAE_ASSETS_DIR")
