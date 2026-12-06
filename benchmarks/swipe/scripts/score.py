"""Run 2 scoring, fixed before any Run 2 result existed (2026-11-30).
usage: score.py <folder with swipes-20k.jsonl and results-<keyboard>.jsonl> [keyboard ...]

Primary top-1: the typed text equals the target after FUTO's evaluation tool's normalization (lowercase,
keep letters only; infer_jsonl.cpp normalize_word). Secondary top-1 (Run 1's rule): lowercase, strip
non-word characters at both ends only. Bar measure, per keyboard, its own bar: the target is not the typed
word but is one of the bar's word entries (letters-only); reported per keyboard, never compared with
FUTO's top-4. Pre-registered clean subset: FUTO scored the recording's distance (< 100000) and the target
has no character other than letters and an apostrophe inside it. Intervals: 95% bootstrap over recording
sessions (2,000 resamples, seed 1); the word-averaged figure, over distinct targets. Keyboard comparisons:
paired on the same swipes, with a session-bootstrap interval and an exact two-sided McNemar p-value
(added 2026-11-30 at 100 main swipes per keyboard, reporting only). Also reported, fixed in advance: every figure without the targets "to" and "and"
(device state, review-2 N3); swipes whose bar showed no word entries (Apple's clipboard banner, review-2
N1); bar entries that are interface controls are not words (CONTROLS)."""
import json, os, random, re, sys, collections
from scoring_rules import letters, mcnemar

if len(sys.argv) == 1 or sys.argv[1] in {"-h", "--help"}:
    print(__doc__)
    sys.exit(0 if len(sys.argv) > 1 else 2)

folder = sys.argv[1]
keyboards = sys.argv[2:] or ["apple", "gboard", "keyvox", "hex"]
strict = lambda s: re.sub(r"^[^\w]+|[^\w]+$", "", s.strip()).lower()
sw = {json.loads(l)["i"]: json.loads(l) for l in open(f"{folder}/swipes-20k.jsonl")}
clean = {i for i, s in sw.items() if s["distance"] < 100000 and not re.search(r"[^A-Za-z']", strict(s["word"]))}
# Bar entries that are interface controls, not words, as seen on each keyboard's bar (bar-check screenshots
# and raw bars, 2026-11-30); entries with no letters (emoji) are dropped too. Fixed before any Run 2 result.
CONTROLS = {"activate google search", "translate", "search emoji, gif, and more.", "open search", "search emojis",
            "start recording", "dictate with hex", "paste", "settings",
            # KeyVox's toolbar, shown in the bar's place when it has no suggestions (raw bars, 2026-11-30)
            "gear shape, filled", "speak copied text", "volume high", "dictionary", "align left", "paragraphs",
            "lists", "numbered list", "caps lock", "none"}
def bar_words(bar):
    return [b for b in bar if b.strip().lower() not in CONTROLS and letters(b)]
# Pre-registered second table: without the targets "to" and "and" (Apple's device state; review-2 N3).
DEVICE_STATE_TARGETS = {"to", "and"}
res = {}
for kb in keyboards:
    p = f"{folder}/results-{kb}.jsonl"
    if os.path.exists(p):
        res[kb] = {json.loads(l)["i"]: json.loads(l) for l in open(p)}

def ok(r):
    return letters(r["text"]) == letters(r["word"])

def boot(ids, value, n=2000, seed=1):
    by = collections.defaultdict(list)
    for i in ids: by[sw[i]["session"]].append(i)
    keys = list(by); rng = random.Random(seed); vals = []
    for _ in range(n):
        pick = [i for _ in keys for i in by[rng.choice(keys)]]
        vals.append(sum(value(i) for i in pick) / len(pick))
    vals.sort(); return vals[int(.025 * n)], vals[int(.975 * n)]

for kb, r in res.items():
    ids = sorted(r); n = len(ids)
    p1 = sum(ok(r[i]) for i in ids); s1 = sum(strict(r[i]["text"]) == strict(r[i]["word"]) for i in ids)
    bar = sum((not ok(r[i])) and letters(r[i]["word"]) in [letters(b) for b in bar_words(r[i]["bar"])] for i in ids)
    lo, hi = boot(ids, lambda i: ok(r[i]))
    c = [i for i in ids if i in clean]
    print(f"{kb}: {n} swipes, {len({sw[i]['session'] for i in ids})} sessions")
    print(f"  top-1 (letters-only, primary) {100*p1/n:.2f}%  [{100*lo:.2f}, {100*hi:.2f}]  ({p1})")
    print(f"  top-1 (Run 1 rule)            {100*s1/n:.2f}%  ({s1})")
    clo, chi = boot(c, lambda i: ok(r[i])) if c else (0, 0)
    print(f"  clean subset ({len(c)})        {100*sum(ok(r[i]) for i in c)/max(1,len(c)):.2f}%  [{100*clo:.2f}, {100*chi:.2f}]")
    nd = [i for i in ids if letters(sw[i]["word"]) not in DEVICE_STATE_TARGETS]
    dlo, dhi = boot(nd, lambda i: ok(r[i])) if nd else (0, 0)
    print(f"  without targets to/and ({len(nd)}) {100*sum(ok(r[i]) for i in nd)/max(1,len(nd)):.2f}%  [{100*dlo:.2f}, {100*dhi:.2f}]")
    eb = [i for i in ids if not bar_words(r[i]["bar"])]
    print(f"  empty bar after the swipe: {len(eb)} swipes, top-1 on them {100*sum(ok(r[i]) for i in eb)/max(1,len(eb)):.2f}%, typed nothing {sum(r[i]['text']=='' for i in eb)}")
    print(f"  target in bar when not typed  {bar} -> top-1 or bar {100*(p1+bar)/n:.2f}%")
    words = collections.defaultdict(list)
    for i in ids: words[letters(r[i]["word"])].append(ok(r[i]))
    wavg = lambda ws: sum(sum(v) / len(v) for v in ws) / len(ws)
    rng = random.Random(2); keys = list(words); wb = sorted(wavg([words[rng.choice(keys)] for _ in keys]) for _ in range(2000))
    print(f"  averaged over {len(words)} distinct targets: {100*wavg(list(words.values())):.2f}%  [{100*wb[50]:.2f}, {100*wb[1949]:.2f}] (bootstrap over targets)")
common = sorted(set.intersection(*[set(r) for r in res.values()])) if len(res) > 1 else []
kbs = list(res)
for a in range(len(kbs)):
    for b in range(a + 1, len(kbs)):
        A, B = res[kbs[a]], res[kbs[b]]
        d = lambda i: ok(A[i]) - ok(B[i])
        lo, hi = boot(common, d)
        print(f"paired {kbs[a]} - {kbs[b]} on {len(common)} common swipes: {100*sum(d(i) for i in common)/len(common):+.2f} points [{100*lo:+.2f}, {100*hi:+.2f}]; only {kbs[a]} right {sum(d(i)==1 for i in common)}, only {kbs[b]} right {sum(d(i)==-1 for i in common)}; McNemar p={mcnemar(sum(d(i)==1 for i in common), sum(d(i)==-1 for i in common)):.3g}; sessions {len({sw[i]['session'] for i in common})}")
for a in range(len(kbs)):
    for b in range(a + 1, len(kbs)):
        A, B = res[kbs[a]], res[kbs[b]]
        cc = [i for i in common if letters(sw[i]["word"]) not in DEVICE_STATE_TARGETS]
        if cc:
            d = lambda i: ok(A[i]) - ok(B[i]); lo, hi = boot(cc, d)
            print(f"paired {kbs[a]} - {kbs[b]} without targets to/and, {len(cc)} swipes: {100*sum(d(i) for i in cc)/len(cc):+.2f} points [{100*lo:+.2f}, {100*hi:+.2f}]; McNemar p={mcnemar(sum(d(i)==1 for i in cc), sum(d(i)==-1 for i in cc)):.3g}")
if common:
    freq = collections.Counter(letters(sw[i]["word"]) for i in common).most_common(30)
    print("30 most frequent targets, top-1 per keyboard:")
    for w, c in freq:
        ids = [i for i in common if letters(sw[i]["word"]) == w]
        print(f"  {w:10s} {c:5d}  " + "  ".join(f"{kb} {100*sum(ok(res[kb][i]) for i in ids)/len(ids):5.1f}%" for kb in kbs))
