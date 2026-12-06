# Swipe typing benchmark: results

Four iOS keyboards, one iPhone 13 Pro, and the same 20,000 real swipes played on each. KeyVox typed the intended word on 90.1% of them, ahead of Apple's keyboard at 86.1%, Gboard at 83.9% and Hex at 83.3%. From December 1 onward, the run was streamed live on YouTube. How it was run is described in [METHOD.md](METHOD.md). This is the second run of the benchmark, after an adversarial review of the first. [METHOD.md](METHOD.md#clean-starting-state) explains what changed.

## Results

| Rank | Keyboard | Right | Missed | Top-1 accuracy | 95% interval |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | KeyVox | 18,029 | 1,971 | **90.14%** | 89.39 to 90.91 |
| 2 | Apple | 17,210 | 2,790 | 86.05% | 84.99 to 87.12 |
| 3 | Gboard | 16,780 | 3,220 | 83.90% | 82.77 to 85.08 |
| 4 | Hex | 16,654 | 3,346 | 83.27% | 81.66 to 84.87 |

Top-1 accuracy is the share of the 20,000 swipes where the keyboard typed the target word. Intervals come from resampling the 308 recording sessions.

## Head to head

Every keyboard played the same swipes, so each pair can be compared swipe by swipe. The table counts the swipes only one of the two keyboards got right.

| Pair | Difference | Only the first right | Only the second right | McNemar p |
| --- | ---: | ---: | ---: | ---: |
| KeyVox vs Apple | +4.09 points | 1,266 | 447 | 1.7e-90 |
| KeyVox vs Gboard | +6.25 points | 1,760 | 511 | 9.5e-160 |
| KeyVox vs Hex | +6.88 points | 1,782 | 407 | 2.4e-204 |
| Apple vs Gboard | +2.15 points | 1,412 | 982 | 1.5e-18 |
| Apple vs Hex | +2.78 points | 1,473 | 917 | 4.0e-30 |
| Gboard vs Hex | +0.63 points | 1,263 | 1,137 | 0.011 |

For each of KeyVox's three comparisons, the session-resampled 95% interval for the difference excludes zero: 3.45 to 4.77 points over Apple, 5.55 to 6.96 over Gboard and 5.82 to 7.96 over Hex. Gboard and Hex are close: the session-resampled interval for their difference runs from -0.23 to +1.43 points and includes zero, so they are effectively tied for third.

## Does the result depend on how it is scored?

| View | KeyVox | Apple | Gboard | Hex |
| --- | ---: | ---: | ---: | ---: |
| Top-1, all 20,000 swipes | 90.14% | 86.05% | 83.90% | 83.27% |
| Every distinct word counted once (6,286 words) | 80.61% | 74.22% | 72.39% | 72.98% |
| Clean subset (19,341 swipes) | 91.00% | 87.01% | 84.88% | 84.73% |
| Without the targets "to" and "and" (19,116 swipes) | 89.84% | 85.61% | 83.36% | 82.81% |

KeyVox leads in every view. Counting every distinct word once is the hardest view for every keyboard, because it gives a rare name the same weight as "the", and it is where KeyVox's lead is largest.

## When the word is in the suggestion bar

When a keyboard did not type the target, it was sometimes offered in the suggestion bar. Counting those as right, the keyboards land closer together: Apple 92.70%, Gboard 92.28%, KeyVox 91.69% and Hex 90.19%. This view rewards keyboards that type the wrong word but offer the right one, so it is reported for completeness rather than as a ranking.

## Most common words

The 30 most frequent target words make up a large part of the set. Top-1 accuracy per keyboard on each:

| Word | Swipes | KeyVox | Apple | Gboard | Hex |
| --- | ---: | ---: | ---: | ---: | ---: |
| the | 1,603 | 99.2% | 98.6% | 91.3% | 97.7% |
| of | 647 | 89.0% | 85.3% | 84.2% | 87.5% |
| and | 509 | 98.6% | 96.3% | 96.3% | 95.3% |
| is | 451 | 91.4% | 88.2% | 95.1% | 87.8% |
| in | 444 | 98.4% | 97.7% | 95.5% | 97.1% |
| to | 375 | 94.4% | 94.7% | 94.4% | 90.4% |
| was | 333 | 98.2% | 95.2% | 96.7% | 85.6% |
| he | 216 | 94.0% | 96.3% | 92.6% | 93.1% |
| it | 190 | 96.3% | 96.8% | 86.3% | 88.9% |
| for | 165 | 94.5% | 93.9% | 83.6% | 82.4% |
| are | 163 | 96.9% | 96.9% | 93.9% | 74.8% |
| his | 154 | 96.1% | 87.0% | 92.9% | 94.8% |
| by | 146 | 99.3% | 97.9% | 96.6% | 95.9% |
| as | 142 | 84.5% | 92.3% | 92.3% | 72.5% |
| also | 137 | 97.8% | 96.4% | 91.2% | 89.8% |
| with | 126 | 97.6% | 97.6% | 97.6% | 86.5% |
| this | 125 | 97.6% | 97.6% | 95.2% | 91.2% |
| on | 124 | 92.7% | 87.9% | 91.1% | 84.7% |
| from | 93 | 100.0% | 97.8% | 95.7% | 94.6% |
| were | 91 | 97.8% | 92.3% | 89.0% | 82.4% |
| at | 85 | 94.1% | 92.9% | 91.8% | 89.4% |
| has | 82 | 80.5% | 84.1% | 65.9% | 61.0% |
| an | 75 | 100.0% | 97.3% | 92.0% | 96.0% |
| its | 72 | 95.8% | 77.8% | 88.9% | 84.7% |
| that | 70 | 97.1% | 100.0% | 98.6% | 98.6% |
| have | 67 | 86.6% | 91.0% | 97.0% | 86.6% |
| be | 64 | 92.2% | 96.9% | 87.5% | 93.8% |
| not | 61 | 88.5% | 90.2% | 85.2% | 78.7% |
| been | 54 | 94.4% | 96.3% | 90.7% | 87.0% |
| she | 54 | 100.0% | 98.1% | 98.1% | 94.4% |

KeyVox is not best on every word. Of these 30, Apple beats it on 10, Gboard on 4 and Hex on 2. Across all 20,000 swipes it comes out ahead.

## Typed nothing

Some swipes produced no text at all within 3 seconds of the lift: KeyVox 66, Apple 61, Hex 9 and Gboard 1. Each counts as a miss.

## Did any keyboard change during the run?

The same 1,000 swipes, every 20th swipe of the set, were played on every keyboard before the main run and again after it.

| Keyboard | Before | After | Typed differently | Right to wrong | Wrong to right | McNemar p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| KeyVox | 89.7% | 89.6% | 1 | 1 | 0 | 1.0 |
| Apple | 86.2% | 86.1% | 42 | 11 | 10 | 1.0 |
| Gboard | 85.8% | 86.2% | 38 | 8 | 12 | 0.50 |
| Hex | 83.2% | 83.3% | 13 | 4 | 5 | 1.0 |

No keyboard's accuracy changed: every difference is under half a point, and none comes close to significance. Apple and Gboard typed some swipes differently on the second play. That happens even with no time in between: in an earlier test, two back-to-back replays of the same 1,000 swipes on Apple's keyboard typed 22 of them differently. KeyVox typed 999 of the 1,000 identically.

On this 1,000-swipe sample Apple and Gboard are within half a point of each other in both plays, so their order on the sample flips from 86.2 against 85.8 to 86.1 against 86.2. Over the full 20,000 swipes Apple's lead over Gboard is 2.15 points. KeyVox led all three on the sample in both plays.

## Does the result depend on where the swipes are placed?

Every keyboard's swipes are placed on its keys by a fit from the recorded layout (see [METHOD.md](METHOD.md#how-a-swipe-is-played)). To check that this choice does not help or hurt any keyboard, 300 swipes picked at random from the 20,000 were played on every keyboard nine ways: as placed in the main run, and with the whole path moved 4 pt up, 4 pt down, 8 pt down, 3 pt left, 3 pt right, up and left together, made 5% smaller and made 5% larger. Each moved play is compared swipe by swipe with the same keyboard's unmoved play.

Swipes right out of 300, with the change from the unmoved play:

| Placement | KeyVox | Apple | Gboard | Hex |
| --- | ---: | ---: | ---: | ---: |
| As in the main run | 270 | 271 | 257 | 257 |
| 4 pt up | 270 (0) | 274 (+3) | 260 (+3) | 257 (0) |
| 4 pt down | 271 (+1) | 268 (-3) | 257 (0) | 255 (-2) |
| 8 pt down | 270 (0) | 266 (-5) | 249 (-8) | 247 (-10) |
| 3 pt left | 271 (+1) | 269 (-2) | 257 (0) | 252 (-5) |
| 3 pt right | 270 (0) | 272 (+1) | 254 (-3) | 256 (-1) |
| Up and left | 271 (+1) | 268 (-3) | 259 (+2) | 252 (-5) |
| 5% smaller | 273 (+3) | 269 (-2) | 257 (0) | 248 (-9) |
| 5% larger | 270 (0) | 269 (-2) | 255 (-2) | 255 (-2) |

No placement raised any keyboard by more than 3 of the 300 swipes, so the placement used in the main run did not hold any keyboard back. KeyVox changed the least: it stayed within 3 swipes of its unmoved score under every placement and never lost more than 2 swipes it had typed right. Gboard and Hex lost the most when the path was moved 8 pt down, and Hex also when it was made 5% smaller. Those three are the only changes with an unadjusted McNemar p under 0.05 (0.021, 0.013 and 0.035). These p values are not corrected for the 32 comparisons in the table; after a Bonferroni correction (0.05 / 32, about 0.0016) none of them is significant, so they point to where each keyboard is most sensitive rather than confirming an effect.

300 swipes are too few to rank keyboards a few points apart. On these 300, Apple was already 2 swipes ahead of KeyVox in the main run itself (271 against 269), so the sample favours Apple before anything is moved. KeyVox stayed ahead of Gboard and Hex under every placement, and ahead of Apple under six of the eight moved placements.

## Is the suggestion bar read correctly?

The runner reads the suggestion bar from the phone's accessibility tree. Before the main run, a sample of bars was checked against screenshots taken at the same moment. Of 116 sampled swipes, 62 could be checked and all 62 matched; one KeyVox bar matched on the visible part of a word the bar had cut off. The other 54 could not be checked: 25 of Apple's saved screenshot crops cut off the bar's text, and the screenshot files for Hex's 29 sampled swipes were not kept. This affects only the suggestion bar figures above. The main scores read the text field, not the bar.

## Hex on its home field

Swipe benchmarks favour the keyboard whose model is closest to the test data, and KeyVox's model was trained on FUTO's dataset (see [METHOD.md](METHOD.md#limits)). To check KeyVox away from its home field, we also ran both KeyVox's and Hex's swipe decoders on the Mac against Hex's own published synthetic test set, which KeyVox never saw. Hex's numbers there reproduce its published ones.

On all 13,181 words of that set, KeyVox was ahead at every neatness level: typical swipes 95.58% against 95.01%, neat swipes 97.64% against 97.15%, sloppy swipes 83.53% against 80.04%. On the 12,461 words Hex's own model contains, Hex was slightly ahead on typical (97.01% against 96.94%) and neat swipes (99.18% against 98.88%), and KeyVox was ahead on sloppy swipes (85.03% against 81.69%).

## What this does and does not show

This shows how the four keyboards turned the same 20,000 real swipes into words on one iPhone, with every keyboard set up the way a person would use it and starting from a clean state. It does not show how they behave mid-sentence, where keyboards can use the words before, on other phones, in other languages, or with a real finger.

## Data and code

Every swipe's result for every keyboard, the runner, and the scoring script are in the benchmark repository. The scoring script reproduces every number above from those results.
