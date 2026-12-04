"""Undervisited Radar: rank the games under 25k visits most likely to pass 100k within 30 days.

Each game gets a score from a log-growth regression fitted on the practice outcomes (one fit per history length);
one-day spikes are dropped, and the kind of week read from the platform decides how many picks to list.
"""
import json
import math
import os
import sys
from statistics import median

# Per history-length bucket: regression weights for log(30-day visits / (30 * level)) and residual sigma.
MODEL = (
    ([0.3619, 0.3267, -0.0843], 0.890),
    ([-0.2480, 0.1590, 1.1579, 0.0005, -0.2399], 0.809),
    ([-0.3031, 0.0833, 3.9506, 0.7422, -0.1807], 0.788),
    ([-0.1076, 0.0683, 7.2539, 0.6215, -0.0606], 0.542),
    ([0.0389, 0.0451, 6.7963, 0.9697], 0.496),
)
OFFSET = (-0.948, -1.675, -0.819)
SCALE = 0.956
PICKS = {"dead": 0, "quiet": 2, "normal": 5, "viral": 10}
G_ANCHORS = ((0.052, 0.0), (0.106, 1.0), (0.159, 2.0), (0.229, 3.0))
D_ANCHORS = ((0.855, 0.0), (0.941, 1.0), (1.010, 2.0), (1.220, 3.0))


def clip(v, lo, hi):
    return max(lo, min(hi, v))


def fit_line(ys):
    n = len(ys)
    mid = (n - 1) / 2
    mean = sum(ys) / n
    var = sum((i - mid) ** 2 for i in range(n))
    slope = sum((i - mid) * (y - mean) for i, y in enumerate(ys)) / var
    return slope, mean + slope * (n - 1 - mid)


def features(g):
    # Trend (log-linear slope), level at the last day, biggest one-day jump, and staying power from the
    # favorites share and session length, over the days since release (at most the 14 given).
    days = [float(v) for v in g["daily_visits"]]
    n = max(1, min(int(g["days_since_release"]), len(days)))
    days = days[len(days) - n:]
    logs = [math.log(max(v, 1.0)) for v in days]
    jump = max([days[i] / max(days[i - 1], 1.0) for i in range(1, n)] or [1.0])
    slope, end = 0.0, logs[0]
    if n > 1:
        slope, end = fit_line(logs)
        slope = clip(slope, -0.4, 0.4)
    fav = g["favorites"] / max(g["visits"], 1)
    qual = clip((fav - 0.0525) / 0.0298 + (g["avg_session_min"] - 13.9) / 7.7, -3.5, 3.5)
    bucket = 0 if n == 1 else 1 if n <= 3 else 2 if n <= 6 else 3 if n <= 13 else 4
    x = [1.0, qual]
    if n > 1:
        x += [slope, slope * qual]
    if n < 14:
        x.append(end - 6.5)
    return bucket, x, end, jump, slope


def score(g):
    # z-like margin between the expected 30-day visits and the visits still needed to reach 100k.
    bucket, x, end, jump, _ = features(g)
    if bucket and jump >= 3.5:
        return None  # a one-day spike fades within days
    w, sigma = MODEL[bucket]
    margin = end + math.log(30) + sum(a * b for a, b in zip(w, x)) - math.log(100000 - g["visits"])
    return OFFSET[0 if bucket == 0 else 1 if bucket < 4 else 2] + SCALE * margin / sigma


def scale(x, anchors):
    i = 0
    while i < len(anchors) - 2 and x > anchors[i + 1][0]:
        i += 1
    (x0, y0), (x1, y1) = anchors[i], anchors[i + 1]
    return clip(y0 + (y1 - y0) * (x - x0) / (x1 - x0), -0.5, 3.5)


def week_kind(games):
    # Platform drift (week-over-week change of games above 25k) and the pace of the fastest steady growers
    # both rise from a dead week to a viral one.
    ratios, slopes = [], []
    for g in games:
        days = g["daily_visits"]
        if len(days) != 14 or g["days_since_release"] < 14:
            continue
        if g["visits"] >= 25000:
            if sum(days[:7]) > 0:
                ratios.append(sum(days[7:]) / sum(days[:7]))
        elif min(days) > 0:
            _, _, _, jump, slope = features(g)
            if jump < 3.5:
                slopes.append(slope)
    if len(ratios) < 10 or len(slopes) < 6:
        return "normal"
    slopes.sort(reverse=True)
    index = (scale(sum(slopes[:6]) / 6, G_ANCHORS) + scale(median(ratios), D_ANCHORS)) / 2
    return "dead" if index < 0.5 else "quiet" if index < 1.5 else "normal" if index < 2.5 else "viral"


def solve(snapshot):
    games = snapshot["games"]
    limit = PICKS[week_kind(games)]
    ranked = []
    for g in games:
        if g["visits"] < 25000:
            s = score(g)
            if s is not None:
                ranked.append((-s, g["id"]))
    ranked.sort()
    return [i for _, i in ranked[:limit]]


def main():
    src, dst = "/input", "/output"
    if len(sys.argv) > 2 and os.path.isdir(sys.argv[1]):
        src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for name in sorted(os.listdir(src)):
        if not name.endswith(".in"):
            continue
        try:
            with open(os.path.join(src, name), encoding="utf-8-sig") as f:
                answer = solve(json.load(f))
        except Exception:
            answer = []
        with open(os.path.join(dst, name[:-3] + ".out"), "w", encoding="utf-8") as f:
            json.dump({"ranked": answer}, f)


if __name__ == "__main__":
    main()
