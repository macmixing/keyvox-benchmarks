"""Rebuild the exact 20,000 Run 2 swipes from the pinned FUTO English test split."""

import argparse
import json
from pathlib import Path
import sys
import tempfile

from config import ROOT
from scoring_rules import letters

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tooling"))
from verified_download import check_sha256, download


TEST_URL = "https://huggingface.co/datasets/futo-org/swipe.futo.org/resolve/d71bf5fd7f45b3e7c2ed2d76a21b0dbd3b4ba566/test.jsonl"
TEST_SHA256 = "d4e42e34ced1cae925a5ec94672bdaf48b4532598a1e39d72884f9c7b588721e"
SWIPES_SHA256 = "36b1e778425de373bb7bf0181fa980ebc1ea60098e2efe42059455392db8ecb6"


def select(source, destination):
    count = 0
    with source.open(encoding="utf-8") as lines, destination.open("w", encoding="utf-8") as output:
        for line_no, line in enumerate(lines):
            row = json.loads(line)
            if len(letters(row["word"]).encode()) <= 1 or len(row["data"]) <= 2:
                continue
            first_time = row["data"][0]["t"]
            record = {
                "i": count,
                "line": line_no,
                "id": row["id"],
                "session": row["session"],
                "word": row["word"],
                "sentence": row["sentence"],
                "word_idx": row["word_idx"],
                "orientation": row["orientation"],
                "distance": row["distance"],
                "potentially_invalid_sentence": row["potentially_invalid_sentence"],
                "points": [[p["x"], p["y"], p["t"] - first_time] for p in row["data"]],
            }
            output.write(json.dumps(record) + "\n")
            count += 1
            if count == 20000:
                return count, line_no
    raise ValueError(f"The test split produced only {count} eligible swipes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-test", type=Path, help="use an existing copy of the pinned test split")
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    destination = ROOT / "swipes-20k.jsonl"
    with tempfile.TemporaryDirectory(dir=ROOT) as scratch:
        if args.from_test:
            source = args.from_test
            check_sha256(source, TEST_SHA256)
        else:
            source = Path(scratch) / "test.jsonl"
            download(TEST_URL, source, TEST_SHA256)
        selection = Path(scratch) / destination.name
        count, last_line = select(source, selection)
        check_sha256(selection, SWIPES_SHA256)
        selection.replace(destination)
    print(f"{count} swipes, last source line {last_line} (zero-based)")
    print(f"SHA-256 {SWIPES_SHA256}")


if __name__ == "__main__":
    main()
