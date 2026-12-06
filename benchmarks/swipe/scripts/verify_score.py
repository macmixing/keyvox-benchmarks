"""Recompute the archived score and print any differences."""

import argparse
import gzip
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    scripts = Path(__file__).resolve().parent
    archive = scripts.parent / "archive"
    with tempfile.TemporaryDirectory(prefix="keyvox-score-") as scratch:
        folder = Path(scratch)
        inputs = [archive / "swipes-20k.jsonl.gz", *sorted(archive.glob("results-*.jsonl.gz"))]
        for source in inputs:
            with gzip.open(source, "rb") as compressed, (folder / source.stem).open("wb") as unpacked:
                shutil.copyfileobj(compressed, unpacked)

        actual = folder / "score.txt"
        with actual.open("wb") as stdout:
            subprocess.run([sys.executable, "-B", scripts / "score.py", folder], stdout=stdout, check=True)

        return subprocess.run(
            ["diff", "-u", archive / "score-final.txt", actual], check=False
        ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
