# Verification

## Archived score

Python 3.15.2. `RUN2` identifies the local reference run. The check used a fresh copy in a temporary directory and exited successfully. The temporary directory was removed.

```sh
cp -R . "$SCRATCH/repo"
cd "$SCRATCH/repo"
diff -u "$RUN2/score-final.txt" benchmarks/swipe/archive/score-final.txt
PYTHONDONTWRITEBYTECODE=1 python3 -B benchmarks/swipe/scripts/verify_score.py
```

```text
Reference vs archive: empty diff
Archive vs recomputed score: empty diff
```

## Replay input

```sh
BENCH_ROOT="$SCRATCH/replay" python3 -B benchmarks/swipe/scripts/select_swipes.py --from-test "$FUTO_TEST"
cmp "$RUN2/swipes-20k.jsonl" "$SCRATCH/replay/swipes-20k.jsonl"
```

```text
20000 swipes, last source line 20552 (zero-based)
SHA-256 36b1e778425de373bb7bf0181fa980ebc1ea60098e2efe42059455392db8ecb6
Replay selection vs RUN2: byte-identical
```

## Command help and syntax

Each Python entry point ran as `python3 -B PATH --help`, and the runner wrapper as `PATH --help`. All 14 exited `0` with help on standard output and empty standard error.

```text
benchmarks/swipe/hex-bakeoff/convert.py: usage: convert.py [-h] src out
benchmarks/swipe/runner/bench.sh: usage: bench.sh <test id> <log> [VAR=value ...]
benchmarks/swipe/scripts/context_check.py: usage: context_check.py
benchmarks/swipe/scripts/diag.py: usage: diag.py {wait,toand,senspre,sens}
benchmarks/swipe/scripts/hex_key_frames.py: usage: hex_key_frames.py <screenshot> <output.tsv>
benchmarks/swipe/scripts/key_boundary_scan.py: usage: key_boundary_scan.py {apple,gboard,keyvox,hex}
benchmarks/swipe/scripts/key_boundary_taps.py: usage: key_boundary_taps.py {apple,gboard,keyvox,hex}
benchmarks/swipe/scripts/misc_diag.py: usage: misc_diag.py {hexref,apple-empty,apple-to,hex-late}
benchmarks/swipe/scripts/refresh_sensitivity.py: usage: refresh_sensitivity.py [-h] run_directory
benchmarks/swipe/scripts/run_main.py: usage: run_main.py
benchmarks/swipe/scripts/score.py: Run 2 scoring, fixed before any Run 2 result existed (2026-11-30).
benchmarks/swipe/scripts/select_swipes.py: usage: select_swipes.py [-h] [--from-test FROM_TEST]
benchmarks/swipe/scripts/verify_score.py: usage: verify_score.py [-h]
tooling/verified_download.py: usage: verified_download.py [-h] url destination sha256
```

Python sources compiled in memory. Shell sources passed `zsh -n PATH`.

## Sensitivity refresh

In a temporary copy, `python3 -B benchmarks/swipe/scripts/refresh_sensitivity.py "$FIXTURE"` exited `1` for a fixture without the completion marker and then exited `0` for a complete 36-file fixture. All 36 resulting archives contained 300 swipes each. The unlisted diagnostic field included in the fixture was absent from the generated archives.

```text
Sensitivity refresh requires diagnostics/SENS-DONE.
Refreshed 36 sensitivity archives (10800 swipes).
```

The archives in `benchmarks/swipe/archive/diagnostics/` were then refreshed from the completed run with the same command, which printed `Refreshed 36 sensitivity archives (10800 swipes).` Rescoring them reproduces every count in the report's placement table.

## iOS runner project

The shared scheme parsed as XML. The project passed `plutil -lint benchmarks/swipe/runner/AppleKeyboardBaseline.xcodeproj/project.pbxproj`.

```text
benchmarks/swipe/runner/AppleKeyboardBaseline.xcodeproj/project.pbxproj: OK
```

The runner builds for any iOS device with signing disabled. Run from the repository root, the command below exited 0 (Xcode 27.2, derived data in a temporary directory that was removed afterwards). The host app holds only what the benchmark uses: the text field, the Clear and context buttons, and the touch logger.

```sh
xcodebuild build-for-testing \
  -project benchmarks/swipe/runner/AppleKeyboardBaseline.xcodeproj \
  -scheme BaselineUITests -destination 'generic/platform=iOS' \
  -derivedDataPath "$SCRATCH/dd" CODE_SIGNING_ALLOWED=NO
```

## Mac Hex bake-off

The device patch passed `git apply --check "$PATCH"` in a temporary extraction of Hex commit `7f2d576bc0e4a4146a4ce9ad197d502e8cb13a86`.

The package and its dependencies were copied into temporary storage. `KEYVOX_SWIPE_PACKAGE` pointed to `Packages/KeyVoxPredictiveKeyboard` from KeyVox commit `83cf891fa6d8181904f0fc861a360d61b4eed36e`, alongside `KeyVoxLinguistics` from the same commit.

```sh
xcrun swift build --scratch-path "$SCRATCH/build"
binary_dir=$(xcrun swift build --scratch-path "$SCRATCH/build" --show-bin-path)
"$binary_dir/HexSwipeAccuracy" --help
```

```text
Build complete! (22.45 sec)
warning: 'nonisolated(unsafe)' is unnecessary for a constant with 'Sendable' type 'SwipeDecoder', consider removing it
Swift build exit 0
usage: HexSwipeAccuracy --swipes PATH --layout PATH --model PATH --never-suggest PATH [--per-swipe PATH] [--language ID] [--letter-layout ID] [--limit COUNT] [--no-context]
```

The build and executable help exited `0`. The temporary build and dependency copy were removed.
