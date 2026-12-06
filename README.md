# KeyVox Benchmarks

Open, reproducible benchmarks of mobile keyboards, run on real devices with every result published. Each benchmark lives in its own folder with its method, its report, the recorded results, and the tools to rescore or rerun it.

## Benchmarks

| Benchmark | Run | Compared | Results |
| --- | --- | --- | --- |
| [Swipe typing](benchmarks/swipe/README.md) | December 2026 | Apple, Gboard, KeyVox and Hex on an iPhone 13 Pro, 20,000 real swipes each | [Report](benchmarks/swipe/REPORT.md) · [Method](benchmarks/swipe/METHOD.md) |

## Check a result

Every benchmark's README starts with the command that recomputes its published numbers from the recorded results, and its `VERIFY.md` records the checks run before publishing. For swipe typing, from the repository root:

```sh
python3 benchmarks/swipe/scripts/verify_score.py
```

## Layout

Each benchmark folder under `benchmarks/` is self-contained and follows the same shape:

| Path | Contents |
| --- | --- |
| `README.md` | What was tested, and how to rescore and rerun it |
| `REPORT.md` | Results |
| `METHOD.md` | How the benchmark was run, including incidents during the run |
| `VERIFY.md` | Checks of the archive and tools before publishing |
| `LICENSES-CHECK.md`, `licenses/` | Terms and notices for the upstream data and code it includes |
| `archive/` | Recorded results |
| `scripts/` | Scoring, replay and diagnostic scripts |

A benchmark adds any folders its method needs, such as the device runner or calibration data. `tooling/` holds helpers shared across benchmarks.

## License and contributing

The source code is available under the MIT License. Upstream data and code keep their own terms, listed in each benchmark's license check. [MIT License](LICENSE)

Issues and pull requests are welcome, including reproductions on your own devices. [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Code of Conduct](CODE_OF_CONDUCT.md)
