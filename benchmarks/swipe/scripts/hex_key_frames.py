"""Hex's keyboard exposes no key elements to XCTest, so its letter-key frames are measured from a
screenshot of its letters page: a key is a run of key-coloured pixels (brighter than the keyboard's
backdrop), rows found where many columns are key-coloured. Writes key-frames-hex.tsv in points."""
import sys
if len(sys.argv) <= 2 or sys.argv[1] in {"-h", "--help"}:
    print("usage: hex_key_frames.py <screenshot> <output.tsv>")
    sys.exit(0 if sys.argv[1:] and sys.argv[1] in {"-h", "--help"} else 2)

from PIL import Image
img = Image.open(sys.argv[1]).convert("L"); W, H = img.size; scale = W / 390
px = img.load()
backdrop = px[5, int(560 * scale)]
iskey = lambda v: v > backdrop + 25
# rows: scan the keyboard area between the strip and the space row
rows, inrow, start = [], False, 0
for y in range(int(540 * scale), int(760 * scale)):
    n = sum(1 for x in range(0, W, 3) if iskey(px[x, y]))
    on = n > W / 3 * 0.45
    if on and not inrow: inrow, start = True, y
    if not on and inrow: inrow = False; rows.append((start, y))
letters = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
out = []
for (y0, y1), row in zip(rows[:3], letters):
    ym = (y0 + y1) // 2; runs, x, keys = [], 0, []
    while x < W:
        if iskey(px[x, ym]):
            s = x
            while x < W and iskey(px[x, ym]): x += 1
            runs.append((s, x))
        x += 1
    runs = [r for r in runs if (r[1] - r[0]) > 20 * scale]
    if len(row) == 7: runs = [r for r in runs if (r[1] - r[0]) < 38 * scale]  # drop shift and delete (44 pt)
    assert len(runs) == len(row), (row, len(runs), runs)
    for (x0, x1), letter in zip(runs, row):
        out.append(f"{letter}\t{x0/scale:.2f},{y0/scale:.2f},{(x1-x0)/scale:.2f},{(y1-y0)/scale:.2f}")
order = {c: i for i, c in enumerate("qwertyuiopasdfghjklzxcvbnm")}
out.sort(key=lambda l: order[l[0]])
open(sys.argv[2], "w").write("\n".join(out) + "\n")
print("\n".join(out[:3]), "...", out[10], out[19], sep="\n")
