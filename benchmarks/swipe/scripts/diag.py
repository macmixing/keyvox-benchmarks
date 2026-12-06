"""Run 2 pre-run diagnostics on all four keyboards, chunk by chunk with the keyboards in rotating order,
each in its own output file under diagnostics/ (resumable). usage: diag.py <name>
  wait      — 200 random swipes read at 0.8 s and at 3 s after the lift; screenshots of 30 per keyboard
  toand     — 60 swipes of "to" and 60 of "and" (A1)
  senspre   — 200 swipes under 4 pre-run mapping variants
  sens      — 300 random swipes under 9 mapping variants (C1)"""
import json, os, random, sys
from common import done, run_chunk, swipes
from config import ROOT, SCRATCH
from sensitivity_plan import SAMPLE_SIZE, VARIANTS
if len(sys.argv) <= 1 or sys.argv[1] in {"-h", "--help"}:
    print("usage: diag.py {wait,toand,senspre,sens}")
    sys.exit(0 if sys.argv[1:] and sys.argv[1] in {"-h", "--help"} else 2)

name = sys.argv[1]
if name not in ('wait', 'toand', 'senspre', 'sens'):
    sys.exit("usage: diag.py {wait,toand,senspre,sens}")
sw = swipes(); KB = ["apple", "gboard", "keyvox", "hex"]
rng = random.Random(20261130)
jobs = []  # (label, swipes, extra, variant, shots)
if name == "wait":
    pick = sorted(rng.sample(sw, 200), key=lambda s: s["i"])
    shots = ",".join(str(s["i"]) for s in pick[::7][:30])
    for c in range(0, 200, 100):
        jobs.append(("wait", pick[c:c + 100], ["BENCH_SETTLE2=3.0", f"BENCH_SHOTS={shots}"], {}, True))
elif name == "toand":
    norm = lambda w: "".join(ch for ch in w.lower() if ch.isalpha())
    pick = sorted(rng.sample([s for s in sw if norm(s["word"]) == "to"], 60) + rng.sample([s for s in sw if norm(s["word"]) == "and"], 60), key=lambda s: s["i"])
    for c in range(0, 120, 60):
        jobs.append(("toand", pick[c:c + 60], [], {}, False))
elif name == "senspre":
    # Before the run (clean slate): the variants that could change the method, on 200 swipes.
    pick = sorted(rng.sample(sw, SAMPLE_SIZE), key=lambda s: s["i"])[:200]
    for vname in ("base", "down4", "down8", "upleft"):
        for c in range(0, 200, 100):
            jobs.append((f"sens-{vname}", pick[c:c + 100], [], VARIANTS[vname], False))
elif name == "sens":
    pick = sorted(rng.sample(sw, SAMPLE_SIZE), key=lambda s: s["i"])
    for vname, v in VARIANTS.items():
        for c in range(0, SAMPLE_SIZE, 100):
            jobs.append((f"sens-{vname}", pick[c:c + 100], [], v, False))
os.makedirs(f"{ROOT}/diagnostics", exist_ok=True)
for n, (label, chunk, extra, variant, shots) in enumerate(jobs):
    order = KB[n % len(KB):] + KB[:n % len(KB)]
    for kb in order:
        out = f"{ROOT}/diagnostics/{label}-{kb}.jsonl"
        todo = [s for s in chunk if s["i"] not in done(out)]
        if not todo:
            continue
        bundle = f"{SCRATCH}/results/{label}-{kb}-{chunk[0]['i']}.xcresult" if shots else None
        if bundle: os.makedirs(os.path.dirname(bundle), exist_ok=True)
        got, match, confirm, _ = run_chunk(kb, todo, out, f"{label}-{kb}-{chunk[0]['i']}", extra, variant, bundle)
        print(label, kb, chunk[0]["i"], "got", got, "of", len(todo), "keys_match", match, flush=True)
        if not match and got:
            sys.exit(f"key frames changed: {kb}")
