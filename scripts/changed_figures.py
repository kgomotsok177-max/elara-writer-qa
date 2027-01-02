#!/usr/bin/env python3
"""List the figures, amounts, percentages, dates and times that an edit replaced: changed_figures.py before.txt after.txt

It speaks only when one figure has gone and another of the same kind stands in its place. It says nothing about wording, a
figure that was only added or cut, or a value that also stands on the other side of another changed passage. The limits are
in specs/003-changed-figures/spec.md. Exit status: 0 nothing replaced, 1 something replaced, 2 could not read. No account and no network.
"""
import os, re, sys
from bisect import bisect_left
from difflib import SequenceMatcher
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figures

def compare(before, after):
    """[{kind, was, now, line}] for every figure that another of its kind replaced."""
    a, b = ([(m.start(), m.group()) for m in re.finditer(r"\S[^\n]*?(?:[.!?;](?=\s+[A-Z0-9\"'(*_-])|$)", t, re.M)] for t in (before, after))
    top, end = 0, 0
    while top < min(len(a), len(b)) and a[top][1] == b[top][1]: top += 1
    while end < min(len(a), len(b)) - top and a[-1 - end][1] == b[-1 - end][1]: end += 1
    a, b = a[top:len(a) - end], b[top:len(b) - end]
    steps, spans = SequenceMatcher(None, [x[1] for x in a], [x[1] for x in b], autojunk=len(a) * len(b) > 10 ** 7).get_opcodes(), []
    words = lambda x: set(re.findall(r"[a-z]{3,}", x[1].lower()))
    for tag, i, j, k, l in steps:       # the same sentences in the same order, as in a table, are compared one by one
        paired = j - i == l - k and all(len(words(x) & words(y)) * 2 >= min(len(words(x)), len(words(y))) for x, y in zip(a[i:j], b[k:l]))
        if tag != "equal": spans += [((i + n, i + n + 1), (k + n, k + n + 1)) for n in range(j - i)] if paired else [((i, j), (k, l))]
    def side(text, cuts, which):
        every, rows, index = figures.facts(text), [], {}
        at = [f[3] for f in every]
        for n, span in enumerate(spans):
            for start, s in cuts[slice(*span[which])]:
                mine = every[bisect_left(at, start):bisect_left(at, start + len(s))]
                rows += [(n, set(w[:5] for w in re.findall(r"[a-z]{3,}", text[max(start, f[3] - 70):min(start + len(s), f[3] + 70)].lower())), f) for f in mine]
                for k, v in [f[:2] for f in mine] + figures.said(s):
                    for m in figures.marks(k, v): index.setdefault(m, []).append((k, v))
        return rows, index
    (ra, ia), (rb, ib) = side(before, a, 0), side(after, b, 1)
    gone, new = ([x for x in rows if not any(figures.same(*x[2][:2], *y) for m in figures.marks(*x[2][:2]) for y in index.get(m, ()))] for rows, index in ((ra, ib), (rb, ia)))
    out, byspan = [], {}
    for x in new: byspan.setdefault(x[0], []).append(x)
    def score(g, n):        # the same passage, or one that moved and still has its words
        f, h, words = g[2], n[2], len(g[1] & n[1])
        if f[0] != h[0] or f[0] == "figure" and f[1][1] != h[1][1] and f[1][2] != h[1][2] and f[1][1] and h[1][1]: return None
        return words if g[0] == n[0] or words > 1 or g[1] and g[1] == n[1] else None
    for near in (True, False):
        for g in list(gone):
            pool = byspan.get(g[0], []) if near else new
            best = max(((w, -k, n) for k, n in enumerate(pool) for w in [score(g, n)] if w is not None), key=lambda x: x[:2], default=None)
            if best: n = best[2]; gone.remove(g); new.remove(n); byspan[n[0]].remove(n); out.append({"kind": g[2][0], "was": g[2][2], "now": n[2][2], "line": after.count("\n", 0, n[2][3]) + 1})
    return sorted(out, key=lambda f: f["line"])

def main(args):
    if len(args) != 2: print(__doc__.strip()); return 2
    try:
        old, new = (open(p, encoding="utf-8").read() for p in args)
    except (OSError, ValueError) as e: print("changed_figures: %s" % e, file=sys.stderr); return 2
    found = compare(old, new)
    for f in found: print("line %-4d %-10s %s  ->  %s" % (f["line"], f["kind"], f["was"], f["now"]))
    if not found: print("No figure, amount, percentage, date or time was replaced. Wording was not checked.")
    return 1 if found else 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
