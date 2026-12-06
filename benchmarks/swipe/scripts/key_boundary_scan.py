"""Diagnostic (review-2 N2): taps in 2 pt steps across key boundaries, on the keyboard's own key frames,
to find where the typed letter changes compared with where the frames put the boundary.
Horizontal scans along a row's centre line from one key's centre to its neighbour's (r|t, u|i, s|d, g|h,
x|c, b|n); vertical scans from the top row's centre to the bottom row's centre at a quarter pitch right of
t's and i's centres (t|g|v and i|k|m). usage: key_boundary_scan.py <keyboard>"""
import json, os, subprocess, sys
from common import MENU
from config import CALIBRATION, ROOT, RUNNER, SCRATCH
if len(sys.argv) <= 1 or sys.argv[1] in {"-h", "--help"}:
    print("usage: key_boundary_scan.py {apple,gboard,keyvox,hex}")
    sys.exit(0 if sys.argv[1:] and sys.argv[1] in {"-h", "--help"} else 2)

os.makedirs(SCRATCH / "logs", exist_ok=True)
os.makedirs(ROOT / "diagnostics", exist_ok=True)
kb = sys.argv[1]
if kb not in ('apple', 'gboard', 'keyvox', 'hex'):
    sys.exit("usage: key_boundary_scan.py {apple,gboard,keyvox,hex}")
fr = {l.split("\t")[0]: tuple(map(float, l.split("\t")[1].split(","))) for l in open(f"{CALIBRATION}/key-frames-{kb}.tsv")}
c = lambda k: (fr[k][0] + fr[k][2] / 2, fr[k][1] + fr[k][3] / 2)
pitch = c("w")[0] - c("q")[0]
scans = []
for a, b in [("r", "t"), ("u", "i"), ("s", "d"), ("g", "h"), ("x", "c"), ("b", "n")]:
    (x0, y), (x1, _) = c(a), c(b)
    xs = []; x = x0
    while x <= x1: xs.append(x); x += 2
    scans.append((f"{a}|{b}", [(x, y) for x in xs]))
for top, mid, bot in [("t", "g", "v"), ("i", "k", "m")]:
    x = c(top)[0] + pitch / 4; ys = []; y = c(top)[1]
    while y <= c(bot)[1]: ys.append(y); y += 2
    scans.append((f"{top}|{mid}|{bot}", [(x, y) for y in ys]))
points = [(name, x, y) for name, pts in scans for x, y in pts]
out = f"{ROOT}/diagnostics/key-boundary-scan-{kb}.jsonl"
open(out, "w").close()
for part in range(0, len(points), 90):
    log = f"{SCRATCH}/logs/scan-{kb}-{part}.log"
    lines = [f"{part + k}\t{n}\t{x:.2f},{y:.2f},0" for k, (n, x, y) in enumerate(points[part:part + 90])]
    subprocess.run([f"{RUNNER}/bench.sh", "BenchSwipeTests/testBench", log, f"BENCH_KEYBOARD={MENU[kb]}", "BENCH_MODE=run",
                    "BENCH_TEXT_WAIT=0.8", "BENCH_SWIPES=" + "\n".join(lines)])
    with open(out, "a") as f:
        for l in open(log, errors="replace"):
            if l.startswith("BENCH_R "):
                r = json.loads(l[8:]); n, x, y = points[r["i"]]
                f.write(json.dumps({"scan": n, "x": x, "y": y, "typed": r["text"]}) + "\n")
rows = [json.loads(l) for l in open(out)]
print(kb, len(rows), "taps")
for name, pts in scans:
    seq = [r for r in rows if r["scan"] == name]
    letters = name.split("|")
    if len(letters) == 2:
        frame_edge = fr[letters[0]][0] + fr[letters[0]][2] if kb != "keyvox" and kb != "hex" else (c(letters[0])[0] + c(letters[1])[0]) / 2
        change = [r["x"] for a_, r in zip(seq, seq[1:]) if a_["typed"].strip().lower() == letters[0] and r["typed"].strip().lower() == letters[1]]
        print(f"  {name}: typed switches at x≈{change[0] - 1 if change else None}, frames' boundary {frame_edge:.1f}, typed sequence {''.join((r['typed'].strip() or '_')[:1] for r in seq)}")
    else:
        for a, b in zip(letters, letters[1:]):
            edge = fr[a][1] + fr[a][3] if kb not in ("keyvox", "hex") else (c(a)[1] + c(b)[1]) / 2
            change = [r["y"] for a_, r in zip(seq, seq[1:]) if a_["typed"].strip().lower() == a and r["typed"].strip().lower() == b]
            print(f"  {a}|{b}: typed switches at y≈{change[0] - 1 if change else None}, frames' boundary {edge:.1f}")
        print("   sequence", "".join((r["typed"].strip() or "_")[:1] for r in seq))
