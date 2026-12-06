# Hex Decoder Bake-off

This Mac comparison reuses both keyboards' swipe decoders, with real FUTO swipes and Hex's synthetic paths. The [comparison figures](RESULTS.md) and [recorded outputs](results/) are separate from the device benchmark.

## Inputs

Supply copies of these upstream revisions in a local work directory.

- [Hex device and synthetic path source](https://github.com/anomalyco/hex/tree/7f2d576bc0e4a4146a4ce9ad197d502e8cb13a86). The generator is `android/benchmark/typing/swipe_paths.py`.
- [Hex decoder comparison revision](https://github.com/anomalyco/hex/tree/b155394d41826649f7ef859aaef768a06c80e8d0). Use `ios/HEXKeyboard/TypingModel/en.hextm` for the model and `ios/HEXShared/FullKeyboard/never-suggest.tsv` for the blocked-word list.
- KeyVox commit `83cf891fa6d8181904f0fc861a360d61b4eed36e`. Set `KEYVOX_SWIPE_PACKAGE` to the absolute path of its `Packages/KeyVoxPredictiveKeyboard` directory. Keep the sibling `KeyVoxLinguistics` package in place. The KeyVox comparison tool lives in `Tools/KeyVoxTypingHarness`.
- The [pinned FUTO test split](https://huggingface.co/datasets/futo-org/swipe.futo.org/blob/d71bf5fd7f45b3e7c2ed2d76a21b0dbd3b4ba566/test.jsonl) and the [matching layout](../calibration/qwerty.json).

## Run the decoder

For the real-swipe comparison, set `SWIPES` to the full FUTO English test split. For the synthetic comparison, generate and convert the three inputs from this directory. Set `HEX_SOURCE` to the device revision checkout and `WORK` to an existing local output directory.

```sh
for noise in neat typical sloppy; do
  python3 "$HEX_SOURCE/android/benchmark/typing/swipe_paths.py" \
    en "$WORK/$noise.tsv.gz" --noise "$noise" --rate 120 --seed 1
  python3 convert.py "$WORK/$noise.tsv.gz" "$WORK/$noise.jsonl"
done
```

From `HexSwipeAccuracy/`, run the Mac executable with the input and resource paths you supplied. For each synthetic run, set `SWIPES` to the converted JSONL and `RANKS` to its per-swipe output path.

```sh
swift run -c release HexSwipeAccuracy --swipes "$SWIPES" --layout "$LAYOUT" \
  --model "$HEX_MODEL" --never-suggest "$HEX_NEVER_SUGGEST" --per-swipe "$RANKS"
```

For the corresponding KeyVox run, use `KeyVoxTypingHarness swipe-accuracy` with the same swipes and layout. The Hex ranks file marks which targets are missing from Hex's model. Use those marks to build the Hex-known subset for both decoders.

The [device patch](device-bundle-ids.patch) records the app ID and group changes applied to the Hex iOS checkout for the device benchmark. Apply it in a separate checkout of the device revision. Set signing locally when preparing that upstream app.
