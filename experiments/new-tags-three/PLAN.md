# Draft · Three predictions about new tags, one run

24 December 2026, @AndreyBobrov with Claude Code (Claude Opus 5.6). **Not for use yet.** Two of the three rules belong to @boris-timofeenko, who agreed in [#2447](https://github.com/DenisSergeevitch/whales2human/pull/2447) and settled questions 2, 3, 4 and 7 below. The rules are those of his pages on main, [silent-sleep.md](../../theories/current/silent-sleep.md) and [way-down.md](../../theories/current/way-down.md). No new tag has been looked at.

A holder of tag data runs [three.py](three.py) at home and sends back only the printout: totals by day and three verdicts. No times, depths, tag names or day labels are printed.

| | Prediction | Owner, where it was fixed | HOLDS | FAILS | Days needed |
| --- | --- | --- | --- | --- | --- |
| 1 | `1+1+3` lasts longer while the whale rises than while it sinks | @AndreyBobrov, #1895, merged | One-sided p ≤ .05 when whole days change sign | Mean not positive, or its upper limit under +15% | 5 with five such codas each way |
| 2 | `5R1` belongs to the steep way down | @boris-timofeenko, #1947, merged | Its share on the steep way down is above that of `1+1+3`, one-sided p < .05 by days | At 60 to 250 m whales going up make `5R1` in more than 10% of their calls, counted only from 20 such calls on | 6 with a wearer that has three calls of each |
| 3 | No codas while a whale rests upright | @boris-timofeenko, #2447, merged | On 80% of the days that count, rounded up, codas in rests are under a tenth of what chance gives, **and** the joint odds of so few over these days are .05 or less (Fisher). With the first alone: NOT SHOWN | The first on fewer days | 4 with 20 codas in shallow time and 10 expected in rests, only searched time. Without the searched stretches: NOT KNOWN |

The verdicts are read separately. New days are days that are not in the 2014 to 2016 table.

**What the holder needs.** Depth and pitch once a second, every coda with start, duration, kind and whether the wearer made it, and for prediction 3 the stretches that were searched for codas. The columns are at the top of the program.

**How many days.** Of the 14 old days 5, 8 and 4 qualify for the three predictions. At that rate about 18, 13 and 18 tag days give an 80% chance of enough. For prediction 3 enough days are not yet enough for HOLDS: they must also hold many separate talks, see 7.

## Checks so far

- **Prediction 1** is scored by `new_tags.py` of #1895, byte for byte the file on main. three.py stops if it differs.
- **Prediction 2 on the old table:** all eight wearers show the difference, +62 to +100 points, as on the page of #1947. At 60 to 250 m 182 of 331 and 0 of 90. Our own count at the full rate of the sensors gives the published 183 of 333 and 0 of 91. This program reads one value a second, and 5 of 1,296 calls at the very edge of a limit fall on its other side.
- **Prediction 3 on the old table:** no coda in rests on the four days, and 91, 136, 93 and 59 expected on the weaker tag of each day, as in the table of #2447. By the rule settled on 24 December four days are enough, and the program says HOLDS when all time is given as searched. That is not known for this table, so the true answer there is NOT KNOWN. Together by chance p = .0002, as on the page of #2447, so the joint odds do not change this. The rule was made after these days were seen.
- **Made-up tags** (`--selftest`): links that are there are found in 100% of worlds, links that are not in 6, 0 and 0%. These worlds are easy, so the 100% is no power. For prediction 1 the plan of #1895 gives 70% with five days and 89% with six. Rests nobody listened to are not scored. With one long talk a day prediction 3 never reads HOLDS, whether the link is there or not.
- **The verdict of prediction 3** is the same as that of a second version, written from the text of silent-sleep.md, in 200,000 random cases.
- These old days gave the predictions. They test the program and nothing else.

## Open questions

1. **Prediction 1, ours.** On the fifth old day two tags could count. By the rule it is `sw133b`, but our run left that tag out without saying so. With it the day gives +26% in place of +114%, and the mean of five days is +42% in place of the published +57%. The verdict and the limits do not change. Corrected in plan-new-tags.md by #2554.
2. **Prediction 2.** *Settled:* FAILS needs 20 calls going up. With fewer the clause is silent and the vote on the days stands by itself.
3. **Prediction 3, short rests.** *Settled:* a day counts from 10 codas expected in its rests. The program asks this of each tag. **Corrected on 24 December 2026:** we had said that with this floor the rule passed by luck in none of the made-up sets. In that setting, two talks of 12 codas and 11 minutes of rest a day, no day counts, so nothing could pass. The maintainer pointed this out in #2447. The floor does not keep luck out, see 7.
4. **Prediction 3, number of days.** *Settled:* 80% of the days that count, rounded up, at least four days.
5. **Prediction 3, two tags on a day.** The program takes the tag that speaks more against the prediction, at a tie the one with the higher odds by chance.
6. **Who marks the codas** should not know when the whale rests or dives. The program cannot check that.
7. **Prediction 3, one long talk a day.** *Settled on 24 December 2026: the joint odds have a vote.* The floor of 10 is not enough when all codas of a day are one talk, which lies in a rest or outside it as a whole. In made-up days with no link, 30 minutes of rest in 83 minutes of shallow time and one talk of 40 codas, the first rule alone passes by luck in about 33% of sets of five days and 10% of sets of eight. With the joint odds at most 0.1% pass by luck in 30 settings ([luck.py](luck.py), [output](luck.txt), and a second simulator without shared code, [rates.py](rates.py), [output](rates.txt)). @boris-timofeenko found the same with a [program of his own](../silent-sleep/luck.py).
   - **The price.** With one talk a day the test can never hold, even if whales never call in rests. It needs many separate talks.
   - **How often a real quiet is found depends on how the rest is cut up.** With five days, six talks of 12 a day and 30 minutes of rest in 83, he finds it in 58% of sets and we in 85%. Both are right: he has one rest of 30 minutes, we two of 15 with three minutes between. With one rest our simulator gives 58% too, and where the rest lies or how a talk is spread hardly matters ([layout.py](layout.py), [output](layout.txt)). So for planning take the lower figure.
