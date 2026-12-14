"""One data folder for every repo.

Layout (industry-standard stages):

    <DATA_ROOT>/
        shared/raw|interim|processed/...      data more than one project uses (prices, ...)
        <project>/raw|interim|processed/...   data only one project uses

DATA_ROOT comes from the environment (set it in C:/repos/.secrets/common.env or in CI);
when unset it defaults to ~/OneDrive/data, which is the same on every machine.
"""
from __future__ import annotations

import os
from pathlib import Path

STAGES = ("raw", "interim", "processed")


def data_root() -> Path:
    root = os.getenv("DATA_ROOT")
    if root:
        return Path(root)
    return Path.home() / "OneDrive" / "data"


def data_path(project: str, stage: str, *parts: str, mkdir: bool = False) -> Path:
    """Path under the data folder, e.g. data_path("shared", "raw", "prices").

    project: "shared" or the repo name ("market_watch", "backtest", ...).
    stage:   "raw", "interim" or "processed".
    mkdir:   create the directory (the full path, so pass a folder, not a file).
    """
    if stage not in STAGES:
        raise ValueError(f"stage must be one of {STAGES}, got {stage!r}")
    p = data_root() / project / stage
    for part in parts:
        p = p / part
    if mkdir:
        p.mkdir(parents=True, exist_ok=True)
    return p
