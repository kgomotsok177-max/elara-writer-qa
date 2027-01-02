#!/usr/bin/env bash
# The figure reader gives equal values however they are written: bash tests/reading.sh
cd "$(dirname "$0")/.." || exit 1
python3 - <<'PY'
import sys; sys.path.insert(0, "scripts")
from figures import facts, said, same
def read(t): return [f[:2] for f in facts(t)] + said(t)
def equal(a, b): return any(same(*x, *y) for x in read(a) for y in read(b))
alike = [("R1 250", "R1,250.00"), ("€48.500,00", "€48,500"), ("₹1,20,000", "₹120 000"), ("$1.5m", "$1,500,000"), ("3,5 million kroner", "3.5m kroner"), ("12", "twelve"), ("one hundred and twenty people", "120 people"),
         ("3 pm", "15:00"), ("noon", "12:00"), ("24 months", "two years"), ("90 minutes", "1.5 hours"), ("14 days", "two weeks"), ("a fortnight", "14 days"), ("14 March 2027", "2027-03-14"), ("March 14, 2027", "14 March"),
         ("a third", "33%"), ("half", "50%"), ("1 kg", "1,000 g"), ("250 ml", "0.25 L"), ("2 tsp", "two teaspoons"), ("third quarter", "Q3"), ("5 business days", "five working days"), ("$5", "A$5"), ("the fifth day", "the 5th day"), ("we finished fifth overall", "we came 5th"), ("the second instalment", "the 2nd instalment"), ("1 ft", "12 inches"), ("3/5/2027", "3 May 2027"), ("3/5/2027", "5 March 2027"), ("jan 5", "5 January"), ("on Mondays", "on Monday"), ("due march 14, 2027", "14 March 2027"), ("due on the fifth.", "due on the 5th."), ("one and a half hours", "90 minutes")]
apart = [("R1 250", "R1 520"), ("R500", "$500"), ("12.2%", "12.3%"), ("5 working days", "5 days"), ("850 square metres", "850 square feet"), ("3 pm", "3 am"), ("14 March", "14 May"), ("5 mg/mL", "5 µg/mL"), ("150 ml", "150 cl"), ("Q3", "Q4"), ("6 days", "6 weeks"), ("Friday", "Monday"), ("100 MB/s", "100 Mb/s"), ("jan 5", "feb 5"), ("pay on may 3", "pay on june 3"), ("due by march 3", "due by april 3"), ("3 litres", "3 gallons"), ("one and a half hours", "50%"), ("a second opinion", "2"), ("a second opinion", "R2"), ("the fifth day", "5 days"), ("the 5th day", "5 days"), ("the 5th", "the 6th"), ("first we met", "1"), ("3/5/2027", "4/5/2027"), ("paid in jan 2027", "paid in feb 2027")]
bad = [("should be equal", p) for p in alike if not equal(*p)] + [("should differ", p) for p in apart if equal(*p)]
none = [t for t in ("## 3. Costs", "1. Sign here", "https://example.com/v1/2027", "seven point five") if facts(t)]
for b in bad: print("FAIL", *b)
for t in none: print("FAIL should hold no figure:", t)
print("ok   %d pairs equal, %d apart, 4 texts without a figure" % (len(alike), len(apart)) if not bad + none else "Some failed.")
sys.exit(bool(bad + none))
PY
