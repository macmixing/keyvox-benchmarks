"""Run 2 main benchmark, resumable. Phases, in order:
  probe-before: swipes 0, 20, 40, ... (1,000) on every keyboard  -> probe-before-<kb>.jsonl
  main:         all 20,000 swipes                                 -> results-<kb>.jsonl
  probe-after:  the same 1,000 again                              -> probe-after-<kb>.jsonl
Each phase goes 100 swipes at a time; for chunk n the keyboards take turns starting with KB[n % 4], so
every keyboard has done the same swipes after each round. A keyboard whose key frames changed, or a chunk
that fails three times in a row, stops the run (STOPPED file) instead of carrying on. A chunk where the
picked keyboard was not the active one (its confirmation shows another keyboard; first seen 2026-11-30,
keyvox chunk 300 ran on Apple's keyboard) is quarantined as always and retried, not counted as changed frames."""
import os, subprocess, sys, time
from common import done, line, run_chunk, swipes
from config import CALIBRATION, ROOT

KB = ["apple", "gboard", "keyvox", "hex"]
if sys.argv[1:] == ["--help"] or sys.argv[1:] == ["-h"]:
    print("usage: run_main.py")
    sys.exit(0)

if not os.environ.get("BENCH_DEVICE_ID"):
    sys.exit("Set BENCH_DEVICE_ID before starting the device run.")
sw = swipes()
probe = [s for s in sw if s["i"] % 20 == 0]
phases = [("probe-before", probe), ("main", sw), ("probe-after", probe)]
stop = f"{ROOT}/STOPPED"
# The swipes reach the phone's test runner as one launch value, and iOS refuses a launch past about 256 KB
# ("Argument list too long"; first hit 2026-12-04 by main chunk 16200 at 290 KB). A chunk over LAUNCH_BYTES
# is played in consecutive launches of the same swipes in the same order, the same way on every keyboard.
LAUNCH_BYTES = 245_000  # chunks that already ran in one launch (largest 248 KB with Hex's fingerprint) are done

def launches(kb, todo):
    # Hex's launch also carries its reference fingerprint, so that counts toward the limit too.
    extra = len(open(f"{CALIBRATION}/hex-reference-fingerprint.b64").read().strip()) if kb == "hex" else 0
    parts, part, size = [], [], extra
    for s in todo:
        n = len(line(s, kb)) + 1
        if part and size + n > LAUNCH_BYTES:
            parts.append(part); part, size = [], extra
        part.append(s); size += n
    return parts + [part]

def play(kb, todo, out, phase):
    got, match, confirm, empties = 0, True, "", 0
    for part in launches(kb, todo):
        g, m, c, e = run_chunk(kb, part, out, f"{phase}-{kb}-{part[0]['i']}-{int(time.time())}")
        got, match, confirm, empties = got + g, match and m, confirm or c, empties + e
        if g < len(part) or not m:
            break
    return got, match, confirm, empties

def log(msg):
    with open(f"{ROOT}/run.log", "a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")

if os.path.exists(stop):
    log("STOPPED file present; not running"); sys.exit(0)
def active(kb, confirm):
    """Whether the runner's confirmation line shows the requested keyboard was the active one."""
    f = dict(x.split("=", 1) for x in confirm.split() if "=" in x)
    others = {"gboard": "gboardLogo", "keyvox": "keyvoxShift", "hex": "hexDictate"}
    if kb == "apple":
        return int(f.get("systemKeyboardKeys", "0")) > 20 and all(f.get(v) == "false" for v in others.values())
    return f.get(others[kb]) == "true"

def log_versions():
    """Every keyboard's app version and the iOS version, so an update during the run shows up."""
    hex_bundle = os.environ.get("BENCH_HEX_BUNDLE_ID") or "org.keyvox.bench.hexmobile"
    out = subprocess.run(["xcrun", "devicectl", "device", "info", "apps", "--device", os.environ["BENCH_DEVICE_ID"],
                          "--include-all-apps"], capture_output=True, text=True).stdout
    keep = [l for l in out.splitlines() if any(k in l for k in ("com.google.keyboard ", "com.cueit.keyvox.ios ", hex_bundle + " "))]
    os_ = subprocess.run(["xcrun", "devicectl", "device", "info", "details", "--device", os.environ["BENCH_DEVICE_ID"]],
                         capture_output=True, text=True).stdout
    keep += [l.strip() for l in os_.splitlines() if "OS Version" in l or "OS Build" in l]
    log("versions: " + " | ".join(" ".join(l.split()) for l in keep))

for phase, items in phases:
    out_name = (lambda kb: f"{ROOT}/results-{kb}.jsonl") if phase == "main" else (lambda kb, p=phase: f"{ROOT}/{p}-{kb}.jsonl")
    for n, c in enumerate(range(0, len(items), 100)):
        chunk = items[c:c + 100]
        if n % 10 == 0:
            log_versions()
        for kb in KB[n % 4:] + KB[:n % 4]:
            out = out_name(kb)
            for attempt in range(3):
                done_ids = done(out)
                todo = [s for s in chunk if s["i"] not in done_ids]
                if not todo:
                    break
                got, match, confirm, empties = play(kb, todo, out, phase)
                log(f"{phase} {kb} chunk {chunk[0]['i']} got {got}/{len(todo)} keys_match {match} typed_nothing {empties}")
                if got and not match and not active(kb, confirm):
                    log(f"wrong keyboard active ({confirm}); chunk quarantined, retrying"); time.sleep(60); continue
                if got and not match:
                    open(stop, "w").write(f"{phase} {kb} chunk {chunk[0]['i']}: key frames changed\n"); log("STOP: key frames changed"); sys.exit(0)
                if empties > 30:
                    open(stop, "w").write(f"{phase} {kb} chunk {chunk[0]['i']}: {empties} swipes typed nothing\n"); log("STOP: too many typed-nothing swipes"); sys.exit(0)
                if got == len(todo):
                    break
                time.sleep(60)
            else:
                if [s for s in chunk if s["i"] not in done(out)]:
                    open(stop, "w").write(f"{phase} {kb} chunk {chunk[0]['i']}: failed three times\n"); log("STOP: chunk failed three times"); sys.exit(0)
    log(f"phase {phase} done")
log("ALL DONE")
open(f"{ROOT}/DONE", "w").write(time.strftime("%Y-%m-%d %H:%M:%S\n"))
