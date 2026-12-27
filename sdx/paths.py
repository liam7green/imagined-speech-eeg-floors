"""Storage locations. Inside Modal containers the volume is mounted at /vol."""

import os
from pathlib import Path

ROOT = Path(os.environ.get("SD_DATA", "/vol"))
RAW = ROOT / "raw"  # untouched downloads (untrusted input)
STD = ROOT / "std"  # standardized datasets (see sdx.schema)
RESULTS = ROOT / "results"  # experiment outputs
MODELS = ROOT / "models"  # model weights / caches
