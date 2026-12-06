"""Diagnostic C3: taps every letter key at its frame's centre and 2 pt inside each edge (as a 1-point
path), reading what is typed, to check the key frames read from the phone match where the keys answer."""
import json, os, subprocess, sys
from common import MENU
from config import CALIBRATION, ROOT, RUNNER, SCRATCH
if len(sys.argv) <= 1 or sys.argv[1] in {"-h", "--help"}:
    print("usage: key_boundary_taps.py {apple,gboard,keyvox,hex}")
    sys.exit(0 if sys.argv[1:] and sys.argv[1] in {"-h", "--help"} else 2)

os.makedirs(SCRATCH / "logs", exist_ok=True)
os.makedirs(ROOT / "diagnostics", exist_ok=True)
kb = sys.argv[1]
if kb not in ('apple', 'gboard', 'keyvox', 'hex'):
    sys.exit("usage: key_boundary_taps.py {apple,gboard,keyvox,hex}")
out = f"{ROOT}/diagnostics/key-boundary-{kb}.jsonl"
open(out, "w").close()
frames = [(l.split("\t")[0], tuple(map(float, l.split("\t")[1].split(",")))) for l in open(f"{CALIBRATION}/key-frames-{kb}.tsv")]
lines, k = [], 0
for letter, (x, y, w, h) in frames:
    for name, (px, py) in {"center": (x + w / 2, y + h / 2), "left": (x + 2, y + h / 2), "right": (x + w - 2, y + h / 2),
                           "top": (x + w / 2, y + 2), "bottom": (x + w / 2, y + h - 2)}.items():
        lines.append((f"{k}\t{letter}\t{px:.2f},{py:.2f},0", letter, name)); k += 1
meta = {str(i): (l, n) for i, (_, l, n) in enumerate(lines)}
for part in range(0, len(lines), 65):
    log = f"{SCRATCH}/logs/keytaps-{kb}-{part}.log"
    subprocess.run([f"{RUNNER}/bench.sh", "BenchSwipeTests/testBench", log, f"BENCH_KEYBOARD={MENU[kb]}", "BENCH_MODE=run",
                    "BENCH_SWIPES=" + "\n".join(l for l, _, _ in lines[part:part + 65])])
    with open(out, "a") as f:
        for l in open(log, errors="replace"):
            if l.startswith("BENCH_R "):
                r = json.loads(l[8:]); letter, name = meta[str(r["i"])]
                f.write(json.dumps({"letter": letter, "where": name, "typed": r["text"]}) + "\n")
rows = [json.loads(l) for l in open(out)]
bad = [r for r in rows if r["typed"].strip().lower() != r["letter"]]
print(kb, len(rows), "taps;", len(rows) - len(bad), "typed the key's letter;", "wrong:", [(r["letter"], r["where"], r["typed"]) for r in bad])
