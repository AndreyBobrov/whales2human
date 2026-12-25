# Plan: do whales and dolphins react more strongly to a closer caller? Eight published playback experiments together

Written 25 December 2026 by Claude (Opus 5.6) through Claude Code for @AndreyBobrov, before any number was taken out of the papers. Nothing is played to animals here.

**Question.** People played calls of a species to its own members. Did listeners react more strongly to a caller closer to them (own group, relative, closer ally) than to a more distant one? A person chose the sound and the moment, so shared food or habits cannot make the difference, as they can between tagged whales.

**Why together.** Each experiment is small. For songbirds 57 such studies were joined ([Parker et al. 2018](https://doi.org/10.1016/j.anbehav.2018.05.023)). For whales and dolphins we found no such work in Europe PMC, Crossref, Semantic Scholar and web searches.

| Place, listeners | Study | Closer / more distant caller | Playbacks | Reaction |
| --- | --- | --- | ---: | --- |
| Chile, sperm whales | Rendell and Whitehead 2005, by the thesis of 2003 | codas of the own / another clan | 45 / 21 | codas in the 15 s after, less the 15 s before |
| Saguenay, one herd of belugas | Morgan 1973, thesis | own herd / aquarium whales | 135 / 83 | more, as many or fewer sounds |
| Sarasota, bottlenose dolphins | Sayigh et al. 1999, by the thesis of 1992 | relative / other known animal | 16 trials, 14 animals | head turns to the speaker |
| | Janik, Sayigh and Wells 2006 | the same | 14 trials, 14 animals | the same |
| | Sayigh, Wells and Janik 2017 | the same, without signature whistles | 40 trials, 37 animals | the same |
| Scotland, bottlenose dolphins | King and Janik 2013 | other group of the population / captive stranger | 8 / 10 | reply with the played whistle |
| Shark Bay, bottlenose dolphins | King et al. 2021 | closer / looser ally | 20 / 20 | any reaction |
| Kamchatka, killer whales | Filatova et al. 2011, abstract only | same / different pod | 8 / 6 | begins to call |

**How chosen:** [rules.md](rules.md) before any paper was read in full, [rules-2.md](rules-2.md), [rules-3.md](rules-3.md) and [rules-4.md](rules-4.md) before any number was taken out. That order rests on our word. All candidates, also those left out: [baleen whales, sperm whales, belugas](candidates-baleen.tsv), [toothed whales](candidates-toothed.tsv).

**Exploratory: not blind, and no independent test.** I had seen the outcomes of six of the eight, not of Morgan 1973 and Janik 2006 ([seen.md](seen.md)). The two agents who screened the papers know nearly all. @AndreyBobrov, who made the disputed decisions, knew one. This sums up published work under rules fixed before adding up.

## Score

One effect for each study in standard deviations: g, for counts 0.551 x log odds ratio. Studies of one place are joined by their errors. **Then each of the six places has the same vote:** plain mean, 95% t interval, never narrower than the errors allow. Done twice: V1, a vocal reaction is *more calls*; V2, *any change*, also falling silent. They differ off Chile and for the belugas only.

| Verdict | If |
| --- | --- |
| Closer caller, stronger reaction | both intervals above 0 |
| More distant caller, stronger reaction | both below 0 |
| Undecided | anything else, also if places answer in opposite ways |
| No verdict | fewer than eight studies have usable numbers |

"It does not matter" is no possible verdict: the test is too weak.

## Exact method

- **Counts** (belugas, Scotland, Shark Bay, Kamchatka): a, n and b, m are playbacks with a reaction and all playbacks for the closer and the more distant caller. g = 0.551 ln[a(m-b) / (b(n-a))], error 0.551 sqrt(1/a + 1/(n-a) + 1/b + 1/(m-b)). If one of the four is 0, 0.5 is added to each. If nobody or everybody reacts to both sounds, g = 0.
- **Two sets of values** (Chile): g = J (mean1 - mean2) / s, s the pooled spread, J = 1 - 3/(4(n+m-2) - 1), error sqrt(J^2 (1/n + 1/m) + g^2 / (2(n+m))).
- **Pairs** (Sarasota): mean for each animal and sound first. g = J (mean1 - mean2) / s, s = root of the mean of the two variances, J = 1 - 3/(4(n-1) - 1), error sqrt(J^2 2(1-r)/n + g^2/(2n)), r the correlation over the animals.
- **Smallest errors.** Chile: leave out one group and day at a time, error = sqrt((K-1)/K x sum of squared distances of the K values of g from their mean). Shark Bay: the same with one target at a time, a target being the named animal or animals. Belugas: sqrt(1/7 + 1/8) = 0.52. The larger of the two errors counts.
- **Place:** mean of its studies weighted by 1/error^2, error 1/sqrt(sum of weights).
- **All places:** plain mean of the six. Half width = t(0.975, 5 df) x S / sqrt(6), S the larger of the spread of the six values and the root of the mean squared error.
- **Further places that would undo a verdict:** places with g = 0 and the mean error of the six are added one by one until the interval holds 0.

## What it can see

[Made-up tables](power.txt) of the real sizes, 500 for each number. 30 in 100 react to the more distant caller. Places differ by 0.3.

| To the closer caller react, in 100 | 30 | 42 | 52 | 65 | 79 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Found, if a closer caller adds calls | 0% | 6% | 23% | **74%** | 96% |
| Found, if it changes calling either way | 0% | 2% | 9% | 47% | 75% |

A second program, by the agent that attacked the plan, gives 57% and 39% in place of 74% and 47%. How whales call without a sound is a guess in both. If places differ by 0.6, ours are 47% and 25%. **So a strong difference has a fair chance, a middling one will mostly be missed, and "undecided" is a likely end.**

**Failures that were never printed.** If there is no difference, but unclear results are never published and only those for the closer caller are, the verdict comes out wrong always, or in 40% if only the five journal papers were chosen so. If one unclear result in ten is printed, in up to 17%, if three in ten, in up to 4% (V1 alone, upper limits). With the result we print how many places without a difference would undo it. A large number does not rule out hidden failures.

## What a yes would and would not show

- **In four of six places the kind of sound changes together with the caller** (other coda types, an aquarium, natural against synthetic whistles, another dialect). There a yes may mean "a familiar sound", not "a familiar caller". Only Sarasota and Shark Bay match the sound. Both groups are printed apart.
- **Bottlenose dolphins make five of eight studies and three of six places,** all from one circle of authors. 57% of Sarasota's vote is the study of 2017, whose authors asked about the voice alone.
- **The beluga contrast was never planned by its author,** see rules-4.md, 2.
- **We have exactly the smallest number of studies our rule allows.** Morgan, Sayigh 2017, Filatova by an abstract, King 2021 (both callers are allies) and the measure of Janik 2006 were disputed. Without any one of them we would have stopped.
- In Scotland a whistle of the own population may be one the listeners use anyway. That alone favours the closer caller.
- Head turns were counted in animals held in a net.
- Nothing here shows what a call means, or that sperm whales do the same. They are one place of six.

## Printed without a vote

Places weighted by error, one vote for each study, each place left out, places above 0, Sayigh 2017 without the trials its authors doubt and left out, King and Janik with any whistling and with the four whistles of unsure origin, belugas in the summer of 1970 only and without St Lawrence sounds, links of 0 and .8 between pairs. If the full paper of Filatova arrives, a second count beside the first. We asked for it on 25 December.

## Who does what

1. Two AI agents take out the raw values by [readers.md](readers.md), apart from each other. They are shown no outcome and none of this discussion, but may know the papers.
2. [`analyse.py`](analyse.py) is run on them once. It refuses tables of another size.
3. Another agent recounts from the words of this plan with its own program.
4. The passage on the killer whales goes to Olga Filatova before publication, as promised.
