"""Hex's synthetic swipe paths (swipe_paths.py: key pitches from the layout's top left, q's centre at
(0.5, 0.5), seconds) -> KeyVoxTypingHarness's swipe lines (word, previous newest first, w, h, points
[t ms, x, y] normalized over the three letter rows). x / 10 columns and y / 3 rows put Hex's grid on
FUTO's QWERTY layout (q 0.05, a 0.10, z 0.20 across; rows 1/6, 1/2, 5/6). Canvas 390 x 162 pt (39 pt
per key, 54 pt per row) for both decoders. The context is Hex's own: the true word before, only."""
import argparse
import gzip, json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("src", help="Hex synthetic swipe TSV gzip")
parser.add_argument("out", help="destination for KeyVox JSONL")
args = parser.parse_args()
src, out = args.src, args.out
n = 0
with gzip.open(src, "rt") as f, open(out, "w") as o:
    for line in f:
        if line.startswith("#"):
            continue
        sentence, position, word, previous, points = line.rstrip("\n").split("\t")
        pts = [[float(t) * 1000, float(x) / 10, float(y) / 3] for x, y, t in (p.split(",") for p in points.split(" "))]
        o.write(json.dumps({"word": word, "previous": [previous] if previous else [], "w": 390, "h": 162,
                            "points": pts, "sentence": int(sentence), "position": int(position)}) + "\n")
        n += 1
print(out, n)
