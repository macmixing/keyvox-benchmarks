"""Diagnostic: the "to"/"and" swipes of diagnostics/toand-*.jsonl again on every keyboard, each after the
word its sentence had before it (put in the field by the host's Ctx button, not typed), to see whether
"to" -> "too" happens only at the start of text. Swipes at a sentence's start are left out."""
import json, os, re, subprocess, sys
from common import MENU, line, swipes
from config import CALIBRATION, ROOT, RUNNER, SCRATCH
if sys.argv[1:]:
    print("usage: context_check.py")
    sys.exit(0 if sys.argv[1:] and sys.argv[1] in {"-h", "--help"} else 2)

os.makedirs(SCRATCH / "logs", exist_ok=True)
os.makedirs(ROOT / "diagnostics", exist_ok=True)
sw = {s["i"]: s for s in swipes()}
ids = sorted({json.loads(l)["i"] for l in open(f"{ROOT}/diagnostics/toand-apple.jsonl")})
def before(s):
    words = s["sentence"].split()
    return words[s["word_idx"] - 1] if s["word_idx"] > 0 and s["word_idx"] - 1 < len(words) else None
items = [(sw[i], before(sw[i])) for i in ids if before(sw[i])]
print(len(items), "swipes with a word before")
for kb in ["apple", "gboard", "keyvox", "hex"]:
    out = f"{ROOT}/diagnostics/context-check-{kb}.jsonl"; open(out, "w").close()
    for part in range(0, len(items), 60):
        chunk = items[part:part + 60]
        log = f"{SCRATCH}/logs/context-{kb}-{part}.log"
        extra = []
        if kb == "hex" and os.path.exists(f"{CALIBRATION}/hex-reference-fingerprint.b64"):
            extra = ["BENCH_HEX_REFERENCE=" + open(f"{CALIBRATION}/hex-reference-fingerprint.b64").read().strip()]
        subprocess.run([f"{RUNNER}/bench.sh", "BenchSwipeTests/testBench", log, f"BENCH_KEYBOARD={MENU[kb]}", "BENCH_MODE=run",
                        "BENCH_CONTEXTS=" + "\n".join(b for _, b in chunk), "BENCH_SWIPES=" + "\n".join(line(s, kb) for s, _ in chunk), *extra])
        ctx = {s["i"]: b for s, b in chunk}
        with open(out, "a") as f:
            for l in open(log, errors="replace"):
                if l.startswith("BENCH_R "):
                    r = json.loads(l[8:]); r["context"] = ctx[r["i"]]; f.write(json.dumps(r) + "\n")
    rows = [json.loads(l) for l in open(out)]
    L = lambda s: "".join(c for c in s.lower() if c.isalpha())
    last = lambda r: L(r["text"][len(r["context"]):]) if r["text"].lower().startswith(r["context"].lower()) else L(r["text"].split()[-1] if r["text"].split() else "")
    for w in ("to", "and"):
        s_ = [r for r in rows if L(r["word"]) == w]
        print(kb, w, len(s_), "right", sum(last(r) == w for r in s_), "examples", [(r["context"], r["text"]) for r in s_[:3]])
