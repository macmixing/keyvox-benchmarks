"""Runtime paths for a swipe benchmark run."""

import os
from pathlib import Path


BENCHMARK = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("BENCH_ROOT", BENCHMARK / "work")).resolve()
RUNNER = BENCHMARK / "runner"
SCRATCH = ROOT / "runner"
CALIBRATION = Path(os.environ.get("BENCH_CALIBRATION", BENCHMARK / "calibration")).resolve()
LAYOUT = CALIBRATION / "qwerty.json"
