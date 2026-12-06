"""One-off Run 2 diagnostics (outputs in diagnostics/): Hex reference fingerprint, Apple's typed-nothing
swipes replayed, clean t->o strokes on Apple, Hex's late-word swipes replayed with the text wait."""
import json, os, subprocess, sys
from common import line, run_chunk, swipes
from config import CALIBRATION, ROOT, RUNNER, SCRATCH
if len(sys.argv) <= 1 or sys.argv[1] in {"-h", "--help"}:
    print("usage: misc_diag.py {hexref,apple-empty,apple-to,hex-late}")
    sys.exit(0 if sys.argv[1:] and sys.argv[1] in {"-h", "--help"} else 2)

os.makedirs(SCRATCH / "logs", exist_ok=True)
os.makedirs(ROOT / "diagnostics", exist_ok=True)
sw = {s["i"]: s for s in swipes()}
D = f"{ROOT}/diagnostics"
step = sys.argv[1]
if step not in ('hexref', 'apple-empty', 'apple-to', 'hex-late'):
    sys.exit("usage: misc_diag.py {hexref,apple-empty,apple-to,hex-late}")
if step == "hexref":
    log = f"{SCRATCH}/logs/hexref.log"
    subprocess.run([f"{RUNNER}/bench.sh", "BenchSwipeTests/testBench", log, "BENCH_KEYBOARD=Hex", "BENCH_MODE=run", "BENCH_SWIPES=" + line(sw[2], "hex")])
    fp = [l.split(" ", 1)[1].strip() for l in open(log) if l.startswith("BENCH_HEXPRINT ")]
    open(f"{CALIBRATION}/hex-reference-fingerprint.b64", "w").write(fp[0] + "\n"); print("hex reference saved", len(fp[0]))
elif step == "apple-empty":
    chunk = [sw[i] for i in (5551, 7953, 8681)] * 5
    lines = [line(s, "apple").replace(f"{s['i']}\t", f"{s['i']*10+k}\t", 1) for k, s in enumerate(chunk)]
    log = f"{SCRATCH}/logs/apple-empty.log"
    subprocess.run([f"{RUNNER}/bench.sh", "BenchSwipeTests/testBench", log, "BENCH_KEYBOARD=English", "BENCH_MODE=run", "BENCH_SWIPES=" + "\n".join(lines)])
    with open(f"{D}/apple-empty-replays.jsonl", "w") as f:
        for l in open(log, errors="replace"):
            if l.startswith("BENCH_R "): f.write(l[8:])
    for l in open(f"{D}/apple-empty-replays.jsonl"):
        r = json.loads(l); print(r["i"] // 10, r["word"], repr(r["text"]), "bar", r["bar"][:3])
elif step == "apple-to":
    fr = {l.split("\t")[0]: tuple(map(float, l.split("\t")[1].split(","))) for l in open(f"{CALIBRATION}/key-frames-apple.tsv")}
    c = lambda k: (fr[k][0] + fr[k][2] / 2, fr[k][1] + fr[k][3] / 2)
    lines = []
    for k, ms in enumerate([150, 250, 400, 700] * 3):
        (x0, y0), (x1, y1) = c("t"), c("o"); n = max(2, round(ms / (1000 / 60)))
        pts = []
        for j in range(n + 1):
            u = j / n; s_ = 10 * u**3 - 15 * u**4 + 6 * u**5
            pts.append(f"{x0 + s_ * (x1 - x0):.2f},{y0 + s_ * (y1 - y0):.2f},{j * 16.0:.1f}")
        lines.append(f"{k}\tto-{ms}ms\t" + " ".join(pts))
    log = f"{SCRATCH}/logs/apple-to.log"
    subprocess.run([f"{RUNNER}/bench.sh", "BenchSwipeTests/testBench", log, "BENCH_KEYBOARD=English", "BENCH_MODE=run", "BENCH_SWIPES=" + "\n".join(lines)])
    with open(f"{D}/apple-clean-to-strokes.jsonl", "w") as f:
        for l in open(log, errors="replace"):
            if l.startswith("BENCH_R "): f.write(l[8:])
    for l in open(f"{D}/apple-clean-to-strokes.jsonl"):
        r = json.loads(l); print(r["word"], repr(r["text"]), r["bar"][:3])
elif step == "hex-late":
    out = f"{D}/hex-late-replays.jsonl"
    open(out, "w").close()
    run_chunk("hex", [sw[i] for i in (13248, 13738, 14540, 18180, 19916)] * 2, out, "hex-late")
    for l in open(out):
        r = json.loads(l); print(r["i"], r["word"], repr(r["text"]), "text read", round(r["textReadAfterLift"], 2), "s after lift")
