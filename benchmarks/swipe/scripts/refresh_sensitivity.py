"""Refresh the public mapping-sensitivity archive from a completed Run 2 directory."""

import argparse
import gzip
import json
from pathlib import Path
import tempfile

from common import MENU
from config import BENCHMARK
from sensitivity_plan import SAMPLE_SIZE, VARIANTS


FIELDS = (
    "i", "word", "text", "bar", "keyboard", "secs", "playSecs", "textReadAfterLift",
    "lettersShowing", "recovered", "hexPageDifference",
)


def project(source, keyboard):
    with source.open(encoding="utf-8") as rows:
        records = [json.loads(line) for line in rows]
    ids = {record["i"] for record in records}
    if len(records) != SAMPLE_SIZE or len(ids) != SAMPLE_SIZE:
        raise ValueError(f"{source.name}: expected {SAMPLE_SIZE} distinct swipes")
    if any(record["keyboard"] != keyboard for record in records):
        raise ValueError(f"{source.name}: keyboard does not match filename")
    return ids, [{field: record[field] for field in FIELDS if field in record} for record in records]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path, help="run directory containing diagnostics/SENS-DONE")
    args = parser.parse_args()
    source = args.run_directory / "diagnostics"
    if not (source / "SENS-DONE").is_file():
        parser.exit(1, "Sensitivity refresh requires diagnostics/SENS-DONE.\n")

    archive = BENCHMARK / "archive" / "diagnostics"
    expected = None
    with tempfile.TemporaryDirectory(prefix=".sensitivity-", dir=archive) as scratch:
        staged = Path(scratch)
        for variant in VARIANTS:
            for keyboard in MENU:
                name = f"sens-{variant}-{keyboard}.jsonl"
                try:
                    ids, records = project(source / name, keyboard)
                    if expected is None:
                        expected = ids
                    if ids != expected:
                        raise ValueError(f"{name}: swipe IDs differ from the other files")
                except (OSError, KeyError, ValueError) as error:
                    parser.exit(1, f"Sensitivity refresh failed for {name} ({type(error).__name__}).\n")
                with (staged / f"{name}.gz").open("wb") as output:
                    with gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0) as compressed:
                        for record in records:
                            compressed.write((json.dumps(record) + "\n").encode("utf-8"))

        for candidate in staged.iterdir():
            candidate.replace(archive / candidate.name)

    count = len(VARIANTS) * len(MENU)
    print(f"Refreshed {count} sensitivity archives ({count * SAMPLE_SIZE} swipes).")


if __name__ == "__main__":
    main()
