# On-Device Swipe Typing

The archived run replayed 20,000 recorded English swipes per keyboard on one iPhone 13 Pro. The tested keyboards were Apple on iOS 27.2.1, Gboard 2.3.19, KeyVox at commit `e7b4eb39`, and Hex at commit `7f2d576b`. The KeyVox build reported 1.7.2. Its swipe decoder, model, and word list match release 1.8.0.

KeyVox typed the target word on 90.14% of swipes, Apple 86.05%, Gboard 83.90% and Hex 83.27%. [Report](REPORT.md) · [Method](METHOD.md) · [Verification](VERIFY.md) · [License check](LICENSES-CHECK.md)

## Recompute the archived score

Run from the repository root with Python 3.15. Scoring needs Python's standard library and `diff`.

```sh
python3 benchmarks/swipe/scripts/verify_score.py
```

The command unpacks the scoring inputs into a temporary directory, runs the scorer, and compares its output byte for byte with the archived score. It uses the four main result files and the reduced swipe manifest. The manifest retains the target, distance, swipe index, and a recording-session number. Results retain the keyboard text, parsed suggestions, timing, and recovery fields. Before and after probes, key-boundary observations, and the pre-run mapping checks are included for separate analysis. [Archived score](archive/score-final.txt)

## Rebuild the replay input

```sh
python3 benchmarks/swipe/scripts/select_swipes.py
```

The selector downloads the pinned FUTO English test split and checks its SHA-256. It writes all 20,000 selected records to `benchmarks/swipe/work/swipes-20k.jsonl` and checks the output SHA-256 before putting it in place. To use an existing copy of the pinned split, pass `--from-test PATH`.

## Replay on a dedicated phone

Copy the example configuration to a private `*.local.env` file. Fill in `BENCH_DEVICE_ID`, the signing team if needed, and any local paths, then source the file from the repository root. Install the four keyboards and configure the English globe-menu entries used by the harness. Use a clean device profile and record the starting keyboard state. [Example configuration](config.example.env) · [Keyboard menu names](scripts/common.py)

Rebuild the replay input above using the same `BENCH_ROOT` configuration. Open `runner/AppleKeyboardBaseline.xcodeproj` in Xcode and prepare the **BaselineUITests** scheme for testing on your phone. Use the same Derived Data location in Xcode as `BENCH_DERIVED_DATA`, which defaults to `runner/dd` inside `BENCH_ROOT`. The wrapper runs those prepared products.

```sh
python3 benchmarks/swipe/scripts/run_main.py
```

The harness writes before probes, main results, after probes, and logs under `BENCH_ROOT`, which defaults to `benchmarks/swipe/work/`. It resumes using the swipe IDs already saved in the result files. The included calibration describes the archived configuration. For a new configuration, point `BENCH_CALIBRATION` at a local directory containing `qwerty.json`, the key-frame TSVs, and the Hex fingerprint. Use `benchmarks/swipe/runner/bench.sh BenchSwipeTests/testBench LOG BENCH_MODE=probe BENCH_KEYBOARD=MENU_NAME` from the repository root to obtain `BENCH_KEY` rows for Apple, Gboard and KeyVox. Use `hex_key_frames.py` with a letters-page screenshot to measure Hex's key frames, then `misc_diag.py hexref` to record its reference fingerprint. [Archived calibration](calibration/)

See the scripts for diagnostics, and the Hex bake-off for the Mac decoder comparison. [Scripts](scripts/) · [Hex bake-off](hex-bakeoff/README.md)

## Refresh the sensitivity archive

After the source run writes `diagnostics/SENS-DONE`, run this once from the repository root with its run directory. It checks all nine variants for all four keyboards before replacing any archive file. Each file must contain the same 300 swipe IDs. The command keeps the same result fields as the other archived swipe results.

```sh
python3 benchmarks/swipe/scripts/refresh_sensitivity.py "$RUN2"
```
