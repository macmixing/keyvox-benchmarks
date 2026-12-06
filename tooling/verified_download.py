"""Download a pinned file and verify its SHA-256."""

import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen


def check_sha256(path, expected):
    with path.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: expected {expected}, got {actual}")


def download(url, destination, expected):
    with tempfile.TemporaryDirectory(dir=destination.parent) as scratch:
        candidate = Path(scratch) / destination.name
        with urlopen(url, timeout=60) as response, candidate.open("wb") as target:
            shutil.copyfileobj(response, target)
        check_sha256(candidate, expected)
        candidate.replace(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("destination", type=Path)
    parser.add_argument("sha256")
    args = parser.parse_args()
    download(args.url, args.destination, args.sha256)


if __name__ == "__main__":
    main()
