#!/usr/bin/env python3
"""Summarise PresentMon CSV logs (v1, v2 and current column names).

usage: frametime.py LOG.csv [AFTER.csv] [--app NAME]
"""
import csv, math, sys
from collections import Counter

FRAME = ["msbetweenpresents", "frametime", "msbetweenappstart"]
GPU = ["msgpubusy", "gpubusy", "msgpuactive"]
CPU = ["mscpubusy", "cpubusy"]
SHOWN = ["msbetweendisplaychange", "displayedtime"]


def col(names, wanted):
    low = {n.lower().strip(): n for n in names}
    for w in wanted:
        if w in low:
            return low[w]
    return None


def num(row, key):
    try:
        v = float(row[key])
        return v if math.isfinite(v) else None
    except (KeyError, ValueError, TypeError):
        return None


def pct(sorted_vals, p):
    if not sorted_vals:
        return 0.0
    i = min(len(sorted_vals) - 1, max(0, int(round(p / 100 * (len(sorted_vals) - 1)))))
    return sorted_vals[i]


def load(path, app):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        rd = csv.DictReader(f)
        names = rd.fieldnames or []
        rows = list(rd)
    fcol = col(names, FRAME)
    if not fcol:
        sys.exit(f"{path}: no frame time column (looked for {', '.join(FRAME)})")
    acol = col(names, ["application"])
    if acol:
        apps = Counter(r[acol] for r in rows)
        pick = app or apps.most_common(1)[0][0]
        rows = [r for r in rows if r[acol].lower() == pick.lower()]
        if not rows:
            sys.exit(f"{path}: no rows for {pick}; found {', '.join(apps)}")
    else:
        pick = "?"
    ft = [v for v in (num(r, fcol) for r in rows) if v is not None and v > 0]
    if len(ft) < 10:
        sys.exit(f"{path}: fewer than 10 frames")
    def series(wanted):
        c = col(names, wanted)
        if not c:
            return None
        vals = [v for v in (num(r, c) for r in rows) if v is not None]
        return vals or None
    dcol = col(names, ["dropped"])
    dropped = sum(1 for r in rows if dcol and str(r.get(dcol, "0")).strip() == "1")
    return dict(path=path, app=pick, ft=ft, gpu=series(GPU), cpu=series(CPU),
                shown=series(SHOWN), dropped=dropped)


def analyse(d):
    ft = d["ft"]
    s = sorted(ft)
    n = len(ft)
    total = sum(ft)
    avg = total / n
    med = pct(s, 50)
    k1 = max(1, n // 100)
    k01 = max(1, n // 1000)
    low1 = sum(s[-k1:]) / k1
    low01 = sum(s[-k01:]) / k01
    limit = max(2.5 * med, med + 4.0)
    t, spikes = 0.0, []
    for v in ft:
        t += v
        if v > limit:
            spikes.append((t / 1000, v))
    pacing = sum(abs(ft[i] - ft[i - 1]) for i in range(1, n)) / (n - 1) / avg * 100
    r = dict(n=n, secs=total / 1000, avg=avg, med=med, p95=pct(s, 95), p99=pct(s, 99),
             low1=low1, low01=low01, worst=s[-1], spikes=spikes, pacing=pacing,
             dropped=d["dropped"], limit="unknown", gpu_share=None, regular=None)
    if d["gpu"]:
        g = sum(d["gpu"]) / len(d["gpu"])
        r["gpu_share"] = g / avg
        r["limit"] = "GPU" if g / avg > 0.9 else ("CPU or a frame cap" if g / avg < 0.75 else "mixed")
    if len(spikes) >= 4:
        gaps = [spikes[i][0] - spikes[i - 1][0] for i in range(1, len(spikes))]
        m = sum(gaps) / len(gaps)
        sd = (sum((x - m) ** 2 for x in gaps) / len(gaps)) ** 0.5
        if m > 0.2 and sd / m < 0.25:
            r["regular"] = m
    return r


def fps(ms):
    return 1000 / ms if ms else 0.0


def show(d, r):
    print(f"{d['path']}  ({d['app']})  {r['n']} frames, {r['secs']:.1f} s")
    print(f"  average   {r['avg']:6.2f} ms  {fps(r['avg']):6.1f} fps")
    print(f"  median    {r['med']:6.2f} ms   p95 {r['p95']:.2f}   p99 {r['p99']:.2f}   worst {r['worst']:.1f}")
    print(f"  1% low    {fps(r['low1']):6.1f} fps   0.1% low {fps(r['low01']):.1f} fps")
    per_min = len(r["spikes"]) / max(r["secs"], 1e-9) * 60
    print(f"  spikes    {len(r['spikes'])} ({per_min:.1f} per minute), counted above {max(2.5*r['med'], r['med']+4):.1f} ms")
    if r["spikes"]:
        top = sorted(r["spikes"], key=lambda x: -x[1])[:5]
        print("  worst at  " + ", ".join(f"{t:.1f}s {v:.0f}ms" for t, v in top))
    if r["regular"]:
        print(f"  pattern   spikes about every {r['regular']:.1f} s: timer, garbage collection or autosave")
    note = "even" if r["pacing"] < 8 else ("uneven" if r["pacing"] < 20 else "very uneven")
    print(f"  pacing    {r['pacing']:.1f}% frame-to-frame change ({note})")
    if r["gpu_share"] is not None:
        print(f"  limit     {r['limit']} (GPU busy {r['gpu_share']*100:.0f}% of the frame)")
    else:
        print("  limit     unknown: log has no GPU busy column (PresentMon v1 needs -track_gpu)")
    if r["dropped"]:
        print(f"  dropped   {r['dropped']} frames never shown")
    if r["secs"] < 30:
        print("  note      under 30 s: too short to trust the 1% low")


def compare(a, b):
    print("change, first to second:")
    rows = [("average ms", a["avg"], b["avg"], True), ("1% low fps", fps(a["low1"]), fps(b["low1"]), False),
            ("p99 ms", a["p99"], b["p99"], True),
            ("spikes per min", len(a["spikes"]) / a["secs"] * 60, len(b["spikes"]) / b["secs"] * 60, True),
            ("pacing %", a["pacing"], b["pacing"], True)]
    for name, x, y, lower_is_better in rows:
        ch = (y - x) / x * 100 if x else 0.0
        better = (y < x) == lower_is_better
        word = "same" if abs(ch) < 3 else ("better" if better else "worse")
        print(f"  {name:15} {x:8.2f} -> {y:8.2f}  {ch:+6.1f}%  {word}")
    print("  under 3% counts as the same; compare against two runs of the same build to know your noise")


def main(argv):
    app = None
    if "--app" in argv:
        i = argv.index("--app")
        app = argv[i + 1]
        del argv[i:i + 2]
    if not argv or argv[0] in ("-h", "--help") or len(argv) > 2:
        print(__doc__.strip())
        return 0 if argv else 2
    res = []
    for p in argv:
        d = load(p, app)
        r = analyse(d)
        show(d, r)
        res.append(r)
    if len(res) == 2:
        compare(*res)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
