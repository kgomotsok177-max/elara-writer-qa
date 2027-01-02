#!/usr/bin/env python3
"""Score the local check on a set of edits: python3 tests/score.py tests/unseen-3.jsonl [--show]"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from changed_facts import compare, firm, say
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
n = {k: [0, 0, 0] for k in ("changed", "faithful")}
for r in rows:
    found = compare(r["before"], r["after"])
    n[r["kind"]][0] += 1; n[r["kind"]][1] += any(map(firm, found)); n[r["kind"]][2] += bool(found)
    if "--show" in sys.argv and bool(found) != (r["kind"] == "changed"):
        print("%s %s\n  before: %s\n  after:  %s\n  found:  %s\n" % ("MISSED" if r["kind"] == "changed" else "FALSE ALARM", r.get("id", ""), r["before"], r["after"], "; ".join(f["kind"] + ": " + say(f) for f in found) or "nothing"))
c, f = n["changed"], n["faithful"]
print("edits that changed a fact:  %d, of which listed as changed %d, listed at all %d, missed %d" % (c[0], c[1], c[2], c[0] - c[2]))
print("edits that changed nothing: %d, of which listed as changed %d, listed at all %d" % (f[0], f[1], f[2]))
