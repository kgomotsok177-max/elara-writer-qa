#!/usr/bin/env python3
"""Score the figure check on a set of edits: python3 tests/figures_score.py tests/figures-unseen.jsonl [--show]"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from changed_figures import compare
count = {"replaced": [0, 0], "silent": [0, 0]}
for row in map(json.loads, filter(str.strip, open(sys.argv[1], encoding="utf-8"))):
    found = compare(row["before"], row["after"])
    count[row["kind"]][0] += 1; count[row["kind"]][1] += bool(found)
    if "--show" in sys.argv and bool(found) != (row["kind"] == "replaced"):
        print("%s %s\n  before: %s\n  after:  %s\n  found:  %s\n" % (row["id"], row["kind"], row["before"], row["after"], found))
print("edits that replaced a figure: %d, named %d" % tuple(count["replaced"]))
print("edits that did not:           %d, flagged %d" % tuple(count["silent"]))
