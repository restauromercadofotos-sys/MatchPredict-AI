"""Read-only multiple diagnostics. Neither forecasts nor journal entries change."""

from collections import defaultdict
from datetime import date
from itertools import combinations
from math import fsum
import numpy as np
import journal

DRAWS = 2000


def _estimate(values):
    """Ratio of totals with resampling of intact dates, not individual tickets."""
    n = sum(count for _, count in values)
    result = dict(days=len(values), n=n, mean=None, lo=None, hi=None)
    if not n:
        return result
    result["mean"] = fsum(x for x, _ in values) / n
    if len(values) < 30:
        return result
    total, size = np.array(values, dtype=float).T
    rng = np.random.default_rng(20261215)
    # Bound peak memory for multi-season collections.
    draws = []
    for _ in range(DRAWS // 100):
        chosen = rng.integers(len(values), size=(100, len(values)))
        draws.extend(total[chosen].sum(1) / size[chosen].sum(1))
    lo, hi = np.quantile(draws, [.025, .975])
    if hi > lo:
        result.update(lo=float(lo), hi=float(hi))
    return result


def _calibration(rows):
    unique = {(r["date"], r["key"]): r for r in rows}.values()
    by_day = defaultdict(list)
    spreads = []
    for row in unique:
        by_day[row["date"]].append(row["hit"] - row["p"])
        estimates = [v for k, v in row["models"].items()
                     if k not in ("Frequência", "Mercado sem margem")]
        if len(estimates) >= 2:
            spreads.append(max(estimates) - min(estimates))
    residual = _estimate([(fsum(group), len(group)) for group in by_day.values()])
    metric = journal.metrics(unique)
    if not metric:
        return residual
    # Bootstrap cannot observe rare hits missing from the sample.
    if min(metric["hits"], metric["n"] - metric["hits"]) < 5:
        residual.update(lo=None, hi=None)
    return dict(
        **residual,
        predicted=fsum(x["p"] for x in unique) / len(unique),
        observed=metric["accuracy"],
        hits=metric["hits"],
        brier=metric["brier"],
        loss=metric["loss"],
        ece=fsum(b["n"] * abs(b["p"] - b["y"]) for b in metric["bins"]) / len(unique),
        bins=metric["bins"],
        spread=fsum(spreads) / len(spreads) if spreads else None,
    )


def _walk(days):
    """Replay I locally for each size. Lag by two full dates for reporting delays."""
    past = defaultdict(dict)
    ordered = sorted(days)
    cursor = changed = attempted = duplicate = paired = 0
    diff = []
    for day in ordered:
        cutoff = date.fromisoformat(day).toordinal() - 2
        while cursor < len(ordered) and date.fromisoformat(ordered[cursor]).toordinal() < cutoff:
            prior = ordered[cursor]
            for code, item in days[prior].items():
                if code not in ("D", "I"):
                    past[code][prior] = int(item["hit"])
            cursor += 1
        current = days[day]
        if "A" not in current:
            continue
        base = current["A"]
        if "D" in current:
            paired += 1
            duplicate += int(base["key"] == current["D"]["key"])
        if len(past["A"]) < 80:
            continue
        picked = journal.adaptive_choice(past)
        candidate = current.get(picked, base)
        attempted += int(picked is not None)
        changed += int(candidate["key"] != base["key"])
        diff.append((int(candidate["hit"]) - int(base["hit"]), 1))
    return dict(paired=paired, duplicate=duplicate, attempted=attempted,
                changed=changed, delta=_estimate(diff))


def _report(rows, retrospective):
    sizes = defaultdict(list)
    for row in rows:
        sizes[row["size"]].append(row)
    results = []
    for size, batch in sorted(sizes.items()):
        report = dict(size=size, **_calibration(batch))
        if retrospective:
            days = defaultdict(dict)
            for row in batch:
                days[row["date"]][row["strategy"]] = row
            report["adaptive"] = _walk(days)
        results.append(report)
    return results


def _dependence(matches):
    """Average product of distinct favourite residuals, by pair type and date."""
    groups = defaultdict(dict)
    for m in matches:
        y = journal.outcome(m.get("result"))
        if (m["kind"] != "backtest" or m.get("stale") or y is None
                or m["trainedThrough"] >= m["date"]):
            continue
        i = int(np.argmax(m["p"]))
        groups[m["date"]][m["id"]] = (m["league"], {m["home"], m["away"]},
                                       float(i == y) - m["p"][i])
    values = {"same": [], "different": []}
    for daily in groups.values():
        products = defaultdict(list)
        for (l1, t1, u), (l2, t2, v) in combinations(daily.values(), 2):
            if t1.isdisjoint(t2):
                products["same" if l1 == l2 else "different"].append(u * v)
        for group, sample in products.items():
            values[group].append((fsum(sample), len(sample)))
    return {k: _estimate(v) for k, v in values.items()}


def evaluate(result, path=None):
    matches = result["matches"]
    return dict(draws=DRAWS, dependence=_dependence(matches),
                backtest=_report(journal.retrospective_rows(matches), True),
                live=_report(journal.settled_rows(path), False))
