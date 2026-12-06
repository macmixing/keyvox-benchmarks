# Swipe typing benchmark: method

This document describes how the December 2026 swipe typing benchmark was run: what was tested, on what, how each swipe was played and read, how results were scored, and what was checked to make sure the comparison was fair. The rules below were written down before the main run started. Where something changed during the run, the change and its reason are listed under [Incidents](#incidents-during-the-run).

## What was compared

Four iOS keyboards, each tested on the same phone with the same swipes:

| Keyboard | Version |
| --- | --- |
| Apple (system keyboard) | iOS 27.2.1 (24B156) |
| Gboard | 2.3.19 |
| KeyVox | 1.8.0 |
| Hex | source commit 7f2d576b |

The phone was an iPhone 13 Pro on iOS 27.2.1. Automatic iOS updates were turned off for the duration of the run, and every keyboard's installed version was recorded every ten chunks so that any change would show up in the log. None changed.

Each keyboard ran with its settings as found, swipe typing on and English as the only language. Gboard ran with glide typing, multilingual typing and emoji suggestions on, and Full Access on. Hex ran with "Learn how I type" on, which is its default. Every keyboard was allowed to learn during the run, as it would for a real user.

The KeyVox build on the phone reports 1.7.2 (6) internally. It was built from a commit whose swipe decoder, model and word list are identical to the 1.8.0 release; the differences between the two do not touch swipe decoding. Hex was built from its public source at the commit above, with only its bundle identifiers, app group and signing team changed so it could be installed.

## Clean starting state

Before any swipe of this run, the phone was cleared of personal state so that nothing about its owner could help or hurt any keyboard. It was signed out of iCloud, all contacts were deleted, and Apple's keyboard dictionary was reset. Text replacements were deleted, Gboard's dictionary was cleared, everything Hex had learned was deleted, and KeyVox's learned words and custom dictionary were cleared. The keyboard list and system keyboard settings were checked afterwards and were unchanged apart from these resets.

This is the second run. We stopped a first run on the same phone before KeyVox had been tested and had the whole setup reviewed adversarially, with one job: find anything that made the comparison unfair. Every problem it found was fixed or disclosed before this run started, and the phone was updated from iOS 26.6 to the latest stable release, iOS 27.2.1. The biggest problem was that Apple's keyboard carried what it had learned from the phone's owner. It typed "too" for every "to" and often "Andrew" for "and", which alone cost Apple about 3.8 points. Scoring with FUTO's own rule added about another point. Apple went from 80.6% in the first run to 86.1% in this one. The rest of the difference came with the corrected swipe timing and the iOS update, whose effects can't be separated. No result from the first run is used.

## The swipes

The swipes come from FUTO's public swipe typing dataset: real swipes recorded by real people typing real sentences. The benchmark uses the first 20,000 records of the English test split that FUTO's own evaluation tool scores, meaning the target word is longer than one letter and the swipe has more than two recorded points. The 20,000 swipes come from 308 recording sessions and cover 6,286 distinct words.

Every keyboard received the same 20,000 swipes in the same order.

## How a swipe is played

Each recorded swipe is a list of points with timestamps on FUTO's reference QWERTY layout. To play it on a keyboard:

1. **Placing the path on the keyboard.** The runner reads the position of every letter key from the keyboard on the phone. A straight-line fit, one per axis, maps FUTO's key centres onto that keyboard's key centres, and every point of the swipe is moved through that fit. Each keyboard gets its own fit, made from its own keys.
2. **Timing.** The path is resampled to one point per display frame (60 Hz) and the points are sent 16 ms apart, so the swipe takes as long on the phone as it did when it was recorded. Measured on the phone with a touch logger, the delivered duration matched the recorded duration with a median ratio of 0.999 (0.958 to 1.042 across 177 paths), and positions landed within 0.8 pt of the target at the median.
3. **Playing.** The runner clears the text field, waits 0.35 s, and plays the path as one continuous touch using XCTest's touch synthesis.
4. **Reading.** After the finger lifts, the runner waits 0.8 s and then reads the text field. If the field is still empty, it keeps reading every 0.25 s until text appears or 3 s have passed since the lift. This rule is the same for every keyboard. It exists because one keyboard sometimes inserts its word late, and every late word that was replayed with this rule typed correctly. The suggestion bar is read at the same moment and saved as parsed words and as the raw elements on screen, so it can be checked again later.
5. **Recovery.** A stray path can press a key that leaves the letters page, such as the emoji or numbers key. After every swipe the runner checks that the letters page is showing and brings it back if not, so one bad path cannot spoil the swipes after it.

Synthetic touches are not fingers. XCTest gives every touch a fixed contact radius of 22.8 pt and no pressure. That is the same for every keyboard.

## Order and fairness controls

The swipes were played in chunks of 100. For each chunk, all four keyboards played the same 100 swipes before the run moved to the next chunk, and the keyboard that went first rotated from chunk to chunk. At any moment, every keyboard had played the same swipes.

Before every chunk, the runner picked the keyboard from the globe key's menu and confirmed it was the active one with a check that only that keyboard passes. It then compared the keyboard's key positions with the reference positions recorded at the start. For Hex, which exposes no key elements, a fixed image fingerprint of its letters page was compared instead. A chunk was kept only if its keyboard's key positions matched its reference exactly. A chunk played on the wrong keyboard, or with moved keys, was set aside and never scored. More than 30 swipes typing nothing in one chunk would also set the chunk aside.

## Scoring

A swipe counts as right when the typed text matches the target word after both are lowercased and reduced to their letters, so capitals and punctuation at either end do not matter. This is the rule FUTO's own evaluation tool uses. The main score for each keyboard is the share of its 20,000 swipes that typed the target word: top-1 accuracy.

Results are reported with:

- **Paired comparisons.** For each pair of keyboards, the number of swipes only one of the two got right, with an exact McNemar test.
- **Session bootstrap intervals.** Swipes recorded by the same person in the same session are not independent, so 95% intervals are computed by resampling whole sessions (308 sessions).
- **Views that change the weighting.** A score with every distinct word counted equally, so common words like "the" do not dominate. A score on a clean subset, made of the swipes whose recording FUTO scores as close to the word (distance under 100,000) and whose target is letters and apostrophes only. A score without the targets "to" and "and", which was set up before the run because of the earlier run's problems with those two words.
- **The suggestion bar.** How often the target was not typed but was offered in the bar, reported per keyboard only, since the keyboards show different numbers of suggestions.

## Checks for a fair comparison

These checks were planned before the main run. Results are in the report.

- **Before and after check.** The same 1,000 swipes (every 20th swipe) were played on every keyboard before the main run and again after it. If a keyboard changed during the run, by learning or otherwise, its two plays would differ.
- **Mapping sensitivity.** The benchmark has to decide where on each keyboard a recorded point lands. To make sure the result does not hinge on that decision, 300 swipes were played on every keyboard with the whole path nudged in nine ways: unchanged, 4 pt up, 4 pt down, 8 pt down, 3 pt left, 3 pt right, up and left together, 5% smaller and 5% larger. Four of the nine were played before the main run, on 200 of the 300 swipes. The rest were played after it.
- **Key taps.** Every letter key's centre was tapped on every keyboard to confirm the mapped key positions type the expected letter.
- **Wait time.** 200 swipes per keyboard were read at 0.8 s and again at 3 s after the lift, to confirm the read time does not cut any keyboard short.
- **Suggestion bar reading.** The parsed suggestion bar was checked against screenshots.

## Limits

This is one phone, one iOS version, one language, and one dataset. Every swipe goes into an empty text field with no sentence before it, which is harder than typing mid-sentence for keyboards that use context. Synthetic touches have no pressure and a fixed size.

KeyVox's swipe model was trained on FUTO's dataset and tuned while measuring on its English test split, the split these 20,000 swipes come from. No swipe from the test split was used for training, but the split was scored many times during KeyVox's development. No other keyboard in this comparison was trained on this dataset. A separate comparison on the Mac, on Hex's own synthetic test set that KeyVox never saw, is published alongside this report.

## Incidents during the run

The main run started on 2026-11-30 and finished on 2026-12-05 at 02:28 MST. It stopped itself twice. Neither stop affected any scored swipe.

**2026-11-30, wrong keyboard.** For one chunk, picking KeyVox from the globe menu left Apple's keyboard active. The key position check caught it, and the 100 swipes were set aside and never scored. From then on, such a chunk was retried instead of stopping the run.

**2026-12-04, chunk too large to launch.** The swipes for a chunk are passed to the phone in one launch, and iOS refuses a launch larger than about 256 KB. One chunk, swipes 16,200 to 16,299, came to 290 KB, mostly because of one very long swipe. The phone refused it three times and the run stopped itself. No swipe had been played, so nothing was recorded or lost. From then on, a chunk too large for one launch was played in two back-to-back launches of the same swipes in the same order, on every keyboard. Only that one chunk was split. The run resumed one minute after the stop.

## Reproducing the results

The runner, the scripts that place and play the swipes, the scoring script and every keyboard's per-swipe results are published in the benchmark repository. The scoring script reproduces every number in the report from the per-swipe results.
