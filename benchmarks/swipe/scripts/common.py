"""Run 2 shared pieces: swipe set, key frames, path mapping with frame-accurate timing, chunk runner.

Paths: each FUTO point is placed by a per-axis least-squares fit from FUTO's QWERTY key centers to the
keyboard's own letter-key centers read from the phone (keys whose frame width is more than 10% off the
median are left out of the x fit). Timing: XCTest's event synthesis stretches every segment up to whole
display frames (measured, run2-prep/touchlog-*), so each path is resampled to one point per 1/60 s of
recorded time (linear between recorded samples) and those points are handed to XCTest 16 ms apart, which
the phone delivers one frame (16.67 ms) apart: recorded timing, measured within one frame."""
import json, os, subprocess, time

from config import CALIBRATION, LAYOUT, ROOT, RUNNER, SCRATCH

MENU = {"apple": "English", "gboard": "Gboard", "keyvox": "KeyVox", "hex": "Hex"}
FRAME_MS = 1000 / 60
SEND_MS = 16.0


def swipes():
    return [json.loads(l) for l in open(f"{ROOT}/swipes-20k.jsonl")]


def fit(pairs):
    n = len(pairs); sx = sum(a for a, _ in pairs); sy = sum(b for _, b in pairs)
    sxx = sum(a * a for a, _ in pairs); sxy = sum(a * b for a, b in pairs)
    slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    return slope, (sy - slope * sx) / n


def mapping(keyboard):
    layout = {k["letter"]: k for k in json.load(open(LAYOUT))["keys"]}
    frames = {}
    for line in open(f"{CALIBRATION}/key-frames-{keyboard}.tsv"):
        letter, frame = line.rstrip("\n").split("\t")
        frames[letter] = tuple(map(float, frame.split(",")))
    widths = sorted(f[2] for f in frames.values()); median = widths[len(widths) // 2]
    xs = [(layout[l]["cx"], f[0] + f[2] / 2) for l, f in frames.items() if abs(f[2] - median) < 0.1 * median]
    ys = [(layout[l]["cy"], f[1] + f[3] / 2) for l, f in frames.items()]
    return fit(xs), fit(ys)


def resample(points):
    """points: [[x, y, ms]] recorded; returns [(x, y, sent_ms)] one per recorded frame, sent 16 ms apart."""
    pts = [(x, y, t) for x, y, t in points]
    T = pts[-1][2]
    if len(pts) == 1:
        return [(pts[0][0], pts[0][1], 0.0)]
    out, k, j = [], 0, 0
    while True:
        tt = min(k * FRAME_MS, T)
        while j < len(pts) - 2 and pts[j + 1][2] < tt:
            j += 1
        a, b = pts[j], pts[j + 1]
        f = 0.0 if b[2] == a[2] else max(0.0, min(1.0, (tt - a[2]) / (b[2] - a[2])))
        sent = k * SEND_MS if tt < T else T / FRAME_MS * SEND_MS
        out.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]), round(sent, 3)))
        if tt >= T:
            return out
        k += 1


def screen_path(swipe, keyboard, shift=(0.0, 0.0), scale=1.0):
    """Mapped, resampled path for one keyboard. shift (pt) and scale (about the letter area's centre)
    exist only for the mapping-sensitivity diagnostic."""
    (sx, ox), (sy, oy) = mapping(keyboard)
    out = []
    for x, y, t in resample(swipe["points"]):
        X = sx * ((x - 0.5) * scale + 0.5) + ox + shift[0]
        Y = sy * ((y - 0.5) * scale + 0.5) + oy + shift[1]
        out.append((X, Y, t))
    return out


def line(swipe, keyboard, **variant):
    return f"{swipe['i']}\t{swipe['word']}\t" + " ".join(f"{x:.2f},{y:.2f},{t}" for x, y, t in screen_path(swipe, keyboard, **variant))


def run_chunk(keyboard, chunk, out_path, log_name, extra=(), variant=None, result_bundle=None, timeout=1800):
    """Plays one chunk (list of swipes) on one keyboard. Its results are appended to out_path only when the
    keyboard's key frames (or Hex's reference fingerprint) matched and no more than 30 of its swipes typed
    nothing; otherwise they go to <out>-quarantine.jsonl. Returns (got, match, confirm, empties)."""
    import signal
    variant = variant or {}
    log = f"{SCRATCH}/logs/{log_name}.log"
    os.makedirs(os.path.dirname(log), exist_ok=True)
    started = time.time()
    env = dict(os.environ)
    if keyboard == "hex" and os.path.exists(f"{CALIBRATION}/hex-reference-fingerprint.b64"):
        extra = [*extra, "BENCH_HEX_REFERENCE=" + open(f"{CALIBRATION}/hex-reference-fingerprint.b64").read().strip()]
    if result_bundle:
        subprocess.run(["rm", "-rf", result_bundle]); env["BENCH_RESULT"] = result_bundle
    proc = subprocess.Popen([f"{RUNNER}/bench.sh", "BenchSwipeTests/testBench", log, f"BENCH_KEYBOARD={MENU[keyboard]}",
                             "BENCH_MODE=run", "BENCH_SWIPES=" + "\n".join(line(s, keyboard, **variant) for s in chunk), *extra],
                            env=env, start_new_session=True)
    timed_out = False
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(proc.pid, signal.SIGKILL); proc.wait()
    records, keys, confirm, hexref = [], [], "", None
    if os.path.exists(log):
        for l in open(log, errors="replace"):
            if l.startswith("BENCH_R "):
                rec = json.loads(l[8:]); rec["keyboard"] = keyboard; records.append(rec)
            elif l.startswith("BENCH_KEY "):
                keys.append(l[10:].strip())
            elif l.startswith("BENCH_CONFIRM "):
                confirm = l.strip()
            elif l.startswith("BENCH_HEXREF difference="):
                hexref = float(l.split("=", 1)[1])
    expected = [l.strip() for l in open(f"{CALIBRATION}/key-frames-{keyboard}.tsv")]
    # Hex exposes no key elements: its frames are measured from a screenshot (scripts/hex_key_frames.py),
    # and each chunk's letters page must match the fixed reference fingerprint taken with them.
    match = keys == expected if keyboard != "hex" else (confirm != "" and hexref is not None and hexref < 8)
    empties = sum(1 for r in records if r["text"] == "")
    kept = match and empties <= 30
    with open(out_path if kept else out_path.replace(".jsonl", "-quarantine.jsonl"), "a") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")
    with open(out_path.replace(".jsonl", "-chunks.log"), "a") as f:
        f.write(json.dumps({"keyboard": keyboard, "first": chunk[0]["i"], "asked": len(chunk), "got": len(records),
                            "kept": kept, "secs": round(time.time() - started, 1), "timed_out": timed_out,
                            "confirm": confirm, "keys_match": match, "hex_reference_difference": hexref,
                            "typed_nothing": empties, "variant": variant, "log": log}) + "\n")
    return len(records), match, confirm, empties


def done(out_path):
    return {json.loads(l)["i"] for l in open(out_path)} if os.path.exists(out_path) else set()
