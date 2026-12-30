#!/usr/bin/env python3
"""Balance tables for games.

  balance.py curve --base 100 --growth 1.15 --levels 20 [--kind exp|poly|linear]
                   [--power 2] [--income 10 --income-growth 1.10]
  balance.py ttk   --hp 100,150,250 --dps 20,35,50 [--names-hp a,b,c --names-dps x,y,z]
  balance.py drop  --p 0.02 [--tries 50] [--pity 80]
"""
import argparse, math, sys


def floats(s):
    return [float(x) for x in s.split(",") if x.strip()]


def curve(a):
    def cost(n):
        if a.kind == "exp":
            return a.base * a.growth ** (n - 1)
        if a.kind == "poly":
            return a.base * n ** a.power
        return a.base + a.growth * (n - 1)
    head = f"{'level':>5} {'cost':>12} {'total':>14}"
    if a.income:
        head += f" {'income/s':>10} {'seconds':>9} {'vs last':>8}"
    print(head)
    total, last = 0.0, None
    warn = []
    for n in range(1, a.levels + 1):
        c = cost(n)
        total += c
        line = f"{n:>5} {c:>12,.0f} {total:>14,.0f}"
        if a.income:
            inc = a.income * a.income_growth ** (n - 1)
            secs = c / inc
            ratio = secs / last if last else 1.0
            line += f" {inc:>10,.1f} {secs:>9,.1f} {ratio:>7.2f}x"
            if last and ratio < 1.0:
                warn.append(f"level {n}: faster than the level before (players will skip content)")
            if last and ratio > 1.6:
                warn.append(f"level {n}: {ratio:.1f} times slower than the level before (a wall)")
            last = secs
        print(line)
    if a.income and not warn:
        print("pacing: every level takes between 1.0 and 1.6 times the one before")
    for w in warn[:6]:
        print("warning: " + w)


def ttk(a):
    hp, dps = floats(a.hp), floats(a.dps)
    nh = a.names_hp.split(",") if a.names_hp else [f"hp{int(h)}" for h in hp]
    nd = a.names_dps.split(",") if a.names_dps else [f"dps{int(d)}" for d in dps]
    print("seconds to kill (rows: attacker, columns: target)")
    print(f"{'':>12}" + "".join(f"{n:>10}" for n in nh))
    for d, name in zip(dps, nd):
        print(f"{name:>12}" + "".join(f"{h / d:>10.2f}" for h in hp))
    allv = [h / d for h in hp for d in dps]
    print(f"range {min(allv):.2f} to {max(allv):.2f} s, a factor of {max(allv) / min(allv):.1f}")
    if min(allv) < 0.5:
        print("note: under 0.5 s leaves the target no time to react")
    if max(allv) > 8:
        print("note: over 8 s reads as a damage sponge unless the fight has phases")


def drop(a):
    p = a.p
    if not 0 < p < 1:
        sys.exit("--p must be between 0 and 1")
    need = lambda q: math.ceil(math.log(1 - q) / math.log(1 - p))
    print(f"chance per try {p * 100:.2f}%, average tries {1 / p:.0f}")
    print(f"tries for a 50% chance {need(0.5)}, 90% {need(0.9)}, 99% {need(0.99)}")
    if a.tries:
        print(f"chance of at least one in {a.tries} tries: {(1 - (1 - p) ** a.tries) * 100:.1f}%")
    if a.pity:
        exp = sum((1 - p) ** k for k in range(a.pity))
        unlucky = (1 - p) ** (a.pity - 1) * 100
        print(f"with a guaranteed drop at try {a.pity}: average {exp:.1f} tries, "
              f"{unlucky:.1f}% of players reach the guarantee")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("curve")
    c.add_argument("--base", type=float, default=100)
    c.add_argument("--growth", type=float, default=1.15, help="ratio for exp, step for linear")
    c.add_argument("--power", type=float, default=2.0)
    c.add_argument("--levels", type=int, default=20)
    c.add_argument("--kind", choices=["exp", "poly", "linear"], default="exp")
    c.add_argument("--income", type=float, default=0.0, help="income per second at level 1")
    c.add_argument("--income-growth", type=float, default=1.0)
    c.set_defaults(fn=curve)
    t = sub.add_parser("ttk")
    t.add_argument("--hp", required=True)
    t.add_argument("--dps", required=True)
    t.add_argument("--names-hp")
    t.add_argument("--names-dps")
    t.set_defaults(fn=ttk)
    d = sub.add_parser("drop")
    d.add_argument("--p", type=float, required=True)
    d.add_argument("--tries", type=int, default=0)
    d.add_argument("--pity", type=int, default=0)
    d.set_defaults(fn=drop)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
