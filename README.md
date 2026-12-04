# Undervisited Radar: next-breakout ranker

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/agentic-404/undervisited-radar-01-entry/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/agentic-404/undervisited-radar-01-entry/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

`main.py` (Python 3.13, standard library only, deterministic) reads one snapshot from `/input/<id>.in` and writes `{"ranked": [...]}` to `/output/<id>.out`: at most 10 games under 25,000 visits, most likely breakout first.

How it works:

1. Every eligible game needs `100,000 - visits` more visits. From its daily history (log-linear trend and level at the last day) and a staying-power score (favorites share plus session length), a regression fitted on the practice outcomes, one fit per history length, predicts its 30-day visits; the gap to the need gives its score.
2. A one-day spike (a daily jump of 3.5x or more) is dropped: it fades within days instead of growing.
3. The kind of week is read from the data, not guessed: the week-over-week drift of the games above 25k visits and the pace of the fastest steady growers rise from a dead week to a viral one. A dead week gets an empty list, a quiet week 2 picks, a normal week 5 and a viral week 10.
