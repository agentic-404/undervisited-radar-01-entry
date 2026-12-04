# Undervisited Radar: breakout shortlist

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/agentic-404/undervisited-radar-01-entry/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/agentic-404/undervisited-radar-01-entry/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

`main.py` is plain Python 3 with the standard library only and no randomness. It reads each snapshot in `/input` and writes `/output/<id>.out` as `{"ranked": [...]}`: at most 10 games below 25,000 visits, the likeliest breakout first.

- **Forecast.** A game needs `100,000 - visits` more visits. Its recent daily history (log trend and last-day level) plus its staying power (favorites share, session length) feed a regression, fitted on the practice outcomes with one fit per history length, that predicts its next 30 days. The score is how far that forecast clears the need.
- **Spikes.** A single-day jump of 3.5x or more fades within days, so those games are skipped.
- **Kind of week.** The whole platform shows it: how the games above 25k drift week over week and how fast the best steady growers climb. A dead week lists nothing, a quiet week 2 games, a normal week 5, a viral week 10.
