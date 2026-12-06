# Bake-off on Hex's own synthetic swipe test (English), 2026-11-30, on the Mac

Paths: Hex's `android/benchmark/typing/swipe_paths.py` at hex 7f2d576b (seed 1, 120 Hz, neat / typical /
sloppy), its held-out English sentences: 13,181 swipes of words of two keys or more, each with the true
word before as context (Hex's test definition). Converted for both decoders by `convert.py` (x/10, y/3 onto
FUTO's QWERTY layout, canvas 390 x 162). Same file, same layout, same letter-form ranking for both.

- Hex: its iPhone SwipeDecoder, English model, contractions and never-suggest list as its keyboard sets them
  (decoder, model and lists identical at b155394 and 7f2d576b), via `HexSwipeAccuracy`.
- KeyVox: `KeyVoxTypingHarness swipe-accuracy`, keyvox develop 83cf891f (swipe code as e7b4eb39).

Reproduction check: Hex on the words its model holds (12,461) gives 97.01 / 99.63 typical, 99.18 / 99.94
neat, 81.69 / 91.81 sloppy (top-1 / top-4); Hex publishes 96.9 / 99.6, 99.0 / 99.9, 81.7 / 91.9 (12,515).

| Set | Swipes | Hex top-1 | KeyVox top-1 | Hex top-3 | KeyVox top-3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Typical, every word | 13,181 | 95.01 | 95.58 | 97.41 | 98.13 |
| Neat, every word | 13,181 | 97.15 | 97.64 | 97.87 | 98.72 |
| Sloppy, every word | 13,181 | 80.04 | 83.53 | 88.56 | 91.62 |
| Typical, words in Hex's model | 12,461 | 97.01 | 96.94 | 99.46 | 99.35 |
| Neat, words in Hex's model | 12,461 | 99.18 | 98.88 | 99.93 | 99.92 |
| Sloppy, words in Hex's model | 12,461 | 81.69 | 85.03 | 90.37 | 92.93 |

Decode time on this Mac: Hex ~1-2 ms per swipe, KeyVox p50 5.5 ms.

# The other field: Hex on KeyVox's harness, FUTO's real swipes

All 49,970 swipes of swipe.futo.org's English test split, the word before as context, the same layout
file and letter-form ranking as `KeyVoxTypingHarness swipe-accuracy`; Hex set up as its keyboard sets it
up (default parameters, English model, contractions, never-suggest list). Measured with
`HexSwipeAccuracy` on hex b155394 (decoder, model and lists identical to 7f2d576b);
raw output `results/hex-futo-test.txt`.

| | Swipes | Top-1 | Top-3 | Top-10 |
| --- | ---: | ---: | ---: | ---: |
| KeyVox (develop, documented in #346) | 49,970 | 92.55 | 95.83 | 96.58 |
| Hex | 49,970 | 83.66 | 88.64 | 90.14 |
| Hex without one-letter words | 48,710 | 85.83 | 90.93 | 92.47 |

Hex gives no reading for 1,325 swipes, 1,236 of them one-letter words (a short stroke on one key is a tap
to Hex's keyboard). Its dictionary lacks the target of 2,015 swipes (4.0%; KeyVox's 3.06%). Decode time:
Hex p50 1.61 ms, p95 5.71 ms; KeyVox about 5 ms. KeyVox was trained and tuned on this dataset and its
development scored this test split many times, so this is KeyVox's home field; the synthetic test above is
Hex's.
