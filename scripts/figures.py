"""Read every figure in a text as a value, however it is written: 48 500, 48,500, 48.500,00, R1.5m, 3 pm, two years.

It uses the standard library only and opens no network connection.
"""
import re
MONTHS = {m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())}, sept=9)
MON = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?"
ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: (i + 2) * 10 for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
SCALE = {"hundred": 1e2, "thousand": 1e3, "k": 1e3, "million": 1e6, "mn": 1e6, "m": 1e6, "billion": 1e9, "bn": 1e9, "lakh": 1e5, "crore": 1e7}
CURRENCY = {name: row.split()[0] for row in """ZAR r rand rands zar|USD us$ usd|$ $ dollars|NAD n$|AUD a$|CAD c$|EUR € eur euro euros|GBP £ gbp pounds
INR ₹ inr rs rs. rupees|JPY ¥ jpy yen|KES ksh kes shillings|NGN ₦ ngn naira|CHF chf francs|BRL r$ brl reais|AED aed|SGD s$ sgd|HKD hk$|PLN zł pln|KRW ₩ won|THB ฿ baht
KR kr sek nok dkk kroner kronor krona krone""".replace("\n", "|").split("|") for name in row.split()[1:]}
UNITS = ("square metre|square meter|square foot|square feet|millisecond|microsecond|working day|business day|calendar day|day|week|fortnight|month|year|hour|minute|second|kilometre|kilometer|metre|meter|mile|gram|litre|liter|"
         "tonne|ton|page|word|copy|copies|seat|person|people|night|gallon|pint|ounce|inch|inche|foot|feet|teaspoon|tablespoon|tsp|tbsp|cup").replace(" ", "[ ]")     # TOKEN ignores a bare space
TECH = r"(?-i:mg/mL|µg/mL|mg/L|µg/L|mg/kg|MB/s|Mb/s|GB/s|Gb/s|KB/s|kB/s|Mbps|Gbps|kbps|KiB|MiB|GiB|TiB|kB|KB|MB|GB|TB|PB|Kb|Mb|Gb|ms|µs|us|ns|secs?|s|mins?|hrs?|h|px|rem|em|pt|°C|°F|kWh|kW|MW|W|V|mA|Hz|kHz|MHz|GHz|rpm|rps|qps|cm|mm|km|m|mg|µg|mcg|kg|g/L|g|mL|ml|cl|L|dB|lbs?|oz|ft)(?![\w/])"
WORDNUM = r"(?:(?:%s|%s|hundred|thousand|million|billion)(?:[ -]|\b)(?:(?<=hundred[ ])and[ ]|(?<=thousand[ ])and[ ])?)+" % ("|".join(sorted(ONES, key=len, reverse=True)), "|".join(TENS))
NUM = r"\d{1,3}(?:[ \u00a0\u202f'’]\d{3})+(?:[.,]\d+)?(?!\d)|\d+(?:[.,]\d+)*"
CUR_PRE = r"(?:US\$|N\$|A\$|C\$|S\$|HK\$|R\$|[$€£₹¥₦₩฿]|\b(?:ZAR|USD|EUR|GBP|INR|KES|KSh|NGN|CHF|JPY|SEK|NOK|DKK|AED|SGD|BRL|PLN|kr|Rs\.?)\s?|\bR\s?(?=\d))"
CUR_POST = r"(?:rands?|euros?|dollars|pounds|rupees|yen|naira|shillings|francs|kroner|kronor|krona|krone|reais|won|baht|ZAR|USD|EUR|GBP|INR|KES|NGN|CHF|JPY|SEK|NOK|DKK|AED|SGD|BRL|PLN|zł|kr|€)"
MAG = r"(?:thousand|million|billion|lakh|crore|mn|bn|k|m)\b"
ORDINALS = {w: i + 1 for i, w in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth".split())}
TOKEN = re.compile(r"""
  (?P<iso>\b(?:19|20)\d\d-\d\d-\d\d\b)
 |(?P<slash>\b\d{1,2}/\d{1,2}/(?:\d{4}|\d\d)\b)
 |(?P<dmy>\b(?P<d1>\d{1,2}|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)(?:st|nd|rd|th)?(?:\ day)?\s+(?:of\s+)?(?P<m1>%(MON)s)(?:,?\s+(?P<y1>(?:19|20)\d\d)\b)?)
 |(?P<mdy>\b(?=(?-i:[A-Z])|(?!ma[ry])|(?<=\bon\ )|(?<=\bby\ )|(?=[a-z]+\s+(?:\d{1,2},?\s+)?(?:19|20)\d\d\b))(?P<m2>%(MON)s)\s+(?P<d2>\d{1,2})(?:st|nd|rd|th)?\b(?!:)(?:,?\s+(?P<y2>(?:19|20)\d\d)\b)?)
 |(?P<my>\b(?=(?-i:[A-Z])|(?!ma[ry])|(?<=\bon\ )|(?<=\bby\ )|(?=[a-z]+\s+(?:\d{1,2},?\s+)?(?:19|20)\d\d\b))(?P<m3>%(MON)s)\s+(?P<y3>(?:19|20)\d\d)\b)
 |(?P<time>\b(?P<h>\d{1,2})(?:[:h](?P<mi>\d\d)|\.(?P<mi2>\d\d)(?=\s?[ap]\.?m))?\s?(?P<ap>[ap]\.?m\b\.?)|\b(?P<h2>\d{1,2})[:h](?P<mi3>\d\d)\b|\b(?P<noon>noon|midday|midnight)\b)
 |(?P<pct>(?P<pn>%(NUM)s|%(WORDNUM)s)\s?(?:%%|percent\b|per\ cent\b))
 |(?P<money>(?P<c1>%(CUR_PRE)s)(?P<n1>%(NUM)s)(?:[ ]?(?P<g1>%(MAG)s))?|(?P<n2>%(NUM)s)(?:[ ]?(?P<g2>%(MAG)s))?\s?(?P<c2>%(CUR_POST)s)(?!\w))
 |(?P<quarter>\bQ[1-4]\b|\b(?:first|second|third|fourth)[ -]quarter\b)
 |(?P<num>(?P<nn>%(NUM)s)(?:[ ](?P<g3>thousand|million|billion|lakh|crore)\b|(?P<g4>(?-i:k))\b)?(?:[ -]?(?:(?P<u1>(?:%(UNITS)s)s?)\b|(?P<u3>%(TECH)s))|(?P<nth>st|nd|rd|th)\b)?)
 |(?P<word>\b(?P<wn>%(WORDNUM)s)(?:[ -]?(?P<u2>(?:%(UNITS)s)s?)\b)?)
 |(?P<wday>\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\b)
""" % globals(), re.I | re.X)

def words_to_number(text):
    total = part = 0
    for w in re.findall(r"[a-z]+", text.lower()):
        part += ONES.get(w, 0) + TENS.get(w, 0)
        if w == "hundred": part = (part or 1) * 100
        elif w in SCALE: total += (part or 1) * SCALE[w]; part = 0
    return total + part or None

def figure(text, money=False):
    """One value however it is written: 48 500, 48,500, 48.500,00 and 1,20,000."""
    s = re.sub(r"[ \u00a0\u202f'’]", "", text).rstrip(".,")
    if not re.search(r"\d", s): return words_to_number(text)
    dot, comma = s.rfind("."), s.rfind(",")
    if dot >= 0 and comma >= 0: s = s.replace("," if dot > comma else ".", "").replace(",", ".")
    elif comma >= 0: s = s.replace(",", "") if re.fullmatch(r"\d{1,3}(?:,\d{2,3})*,\d{3}", s) else s.replace(",", ".", 1).replace(",", "")
    elif s.count(".") > 1 or money and re.fullmatch(r"\d{1,3}\.\d{3}", s): s = s.replace(".", "")
    try: return float(s)
    except ValueError: return None

FRACTIONS = [(r"three[- ]quarters? of an hour", ("figure", (2700.0, "second", 45.0))), (r"half an hour|half[- ]hour", ("figure", (1800.0, "second", 30.0))), (r"(?:a )?quarter of an hour", ("figure", (900.0, "second", 15.0))),
             (r"(?<!and a )half(?! an? )", ("percentage", 50.0)), (r"(?:a|one) year and a half|one and a half years|a year and six months|eighteen months", ("figure", (18.0, "month", 18.0))), (r"(?:one|an hour) and a half(?: hours?)?|ninety minutes", ("figure", (5400.0, "second", 1.5))), (r"(?:a|one) fortnight", ("figure", (14.0, "day", 1.0))),
             (r"a (day|week|month|year)|an (hour)", None), (r"(?:a )?dozen", ("figure", (12.0, "", 12.0))), (r"twice|double[sd]?", ("figure", (2.0, "", 2.0)))]

def lasting(v, u):
    """24 months is two years, and 14 days is two weeks."""
    u = {"millisecond": "ms", "microsecond": "µs", "square feet": "square foot", "square meter": "square metre", "s": "second", "sec": "second", "secs": "second", "min": "minute", "mins": "minute", "h": "hour", "hr": "hour", "hrs": "hour", "mL": "ml", "kB": "KB", "mcg": "µg", "us": "µs", "ft": "foot"}.get(u, u)
    n, to = {"minute": (60, "second"), "hour": (3600, "second"), "ms": (0.001, "second"), "µs": (1e-6, "second"), "ns": (1e-9, "second"), "year": (12, "month"), "week": (7, "day"), "fortnight": (14, "day"),
             "kg": (1000, "g"), "gram": (1, "g"), "km": (1000, "metre"), "m": (1, "metre"), "cm": (0.01, "metre"), "mm": (0.001, "metre"), "L": (1000, "ml"), "litre": (1000, "ml"), "cl": (10, "ml"), "foot": (12, "inch")}.get(u, (1, u))
    return (round(v * n, 10), to, v if u != "ordinal" else "%gth" % v)     # so that fifth never equals a plain 5

def unit(u):
    u = re.sub(r"s$", "", (u or "").lower())
    return {"business day": "working day", "calendar day": "day", "copie": "copy", "people": "person", "kilometre": "km", "kilometer": "km", "meter": "metre", "liter": "litre", "inche": "inch", "feet": "foot", "tsp": "teaspoon", "tbsp": "tablespoon"}.get(u, u)

def said(text):
    """Values in words, and the second amount of a range. They can answer a figure on the other side and are never reported."""
    out = [f or ("figure", lasting(1.0, next(g for g in m.groups() if g).lower())) for p, f in FRACTIONS for m in re.finditer(r"\b(?:%s)\b" % p, text, re.I)]
    for m in re.finditer(r"\b(an?|one|two|three|four|five|seven|nine)[- ](third|quarter|fifth|sixth|eighth|tenth)s?\b", text, re.I):
        out.append(("percentage", round((ONES.get(m.group(1).lower()) or 1) / (4 if m.group(2).lower() == "quarter" else ORDINALS[m.group(2).lower()]) * 100, 2)))
    out += [("figure", lasting(float(ORDINALS[m.group().lower()]), "ordinal")) for m in re.finditer(r"\b(?:%s)\b" % "|".join(ORDINALS), text, re.I)]
    for m in re.finditer(r"(%s) ?\d[\d.,]* ?[-\u2013] ?(\d[\d.,]*)(?: ?(%s))?" % (CUR_PRE, MAG), text, re.I):
        out.append(("amount", (CURRENCY.get(m.group(1).strip().lower()), round((figure(m.group(2), True) or 0) * SCALE.get((m.group(3) or "").lower(), 1), 4))))
    return out

def facts(text):
    """(kind, key, shown, offset) of every figure. Links and heading numbers are left out."""
    text, out = re.sub(r"https?://\S+|^#+[ \t]+\d[\d.]*|^[ \t]*\d+[.)](?=\s)|^\d+(?:\.\d+)+\.?(?=\s+[A-Z][a-z])|\b[a-z]+ point [a-z]+\b", lambda m: " " * len(m.group(0)), text, flags=re.M), []
    shared = {m.start(1): m.group(2).lower() for m in re.finditer(r"(?<![\d.,])(\d[\d.,]{0,20})\s?[-\u2013]\s?[^\s\d]{0,2}\d[\d.,]{0,20}\s(thousand|million|billion)\b", text)}
    for m in TOKEN.finditer(text):
        g, shown, key = m.groupdict(), m.group(0).strip(" ,-"), None
        if g["iso"]: y, mo, d = map(int, g["iso"].split("-")); kind, key = "date", (mo, d, y)
        elif g["slash"]: kind, key = "date", tuple(map(int, g["slash"].split("/"))) + ("/",)     # day or month first: both are tried
        elif g["m1"] or g["m2"] or g["m3"]:
            y, d = g["y1"] or g["y2"] or g["y3"], (g["d1"] or g["d2"] or "").lower()
            kind, key = "date", (MONTHS[(g["m1"] or g["m2"] or g["m3"]).lower()[:3]], ORDINALS.get(d) or int(d or 0) or None, y and int(y))
        elif g["wday"]: kind, key = "weekday", shown.lower().rstrip("s")
        elif g["time"]:
            h, ap = int(g["h"] or g["h2"] or (0 if (g["noon"] or "").lower() == "midnight" else 12)), (g["ap"] or "").lower()[:1]
            kind, key = "time", ((h % 12 + 12 * (ap == "p") if ap else h), int(g["mi"] or g["mi2"] or g["mi3"] or 0))
        elif g["pct"]: kind, key = "percentage", round(figure(g["pn"]) or 0, 2)
        elif g["money"]:
            n, scale, v = ("n1" if g["n1"] else "n2"), g["g1"] or g["g2"], figure(g["n1"] or g["n2"], True)
            c = (g["c1"] or g["c2"]).strip().lower(); kind, key = "amount", (CURRENCY.get(c, c), round((v or 0) * SCALE.get((scale or shared.get(m.start(n)) or "").lower(), 1), 4))
        elif g["quarter"]: kind, key = "quarter", ORDINALS.get(re.split("[ -]", g["quarter"])[0].lower()) or int(g["quarter"][1])
        elif g["num"]: kind, key = "figure", lasting(round((figure(g["nn"]) or 0) * SCALE.get((g["g3"] or g["g4"] or "").lower(), 1), 4), unit(g["u1"]) or g["u3"] or g["nth"] and "ordinal" or "")
        elif g["word"]:
            v, u = words_to_number(g["wn"]), unit(g["u2"])
            if v and (v > 1 or u): kind, key = "figure", lasting(round(v, 4), u)
        if key is not None: out.append((kind, key, shown, m.start()))
    return out

DOLLARS = {"$", "USD", "AUD", "CAD", "NAD", "SGD", "HKD"}
def same(k, a, j, b):
    """A plain 12 also answers R12 and 12%. A third is 33%, and $5 is A$5. Fifth is 5th and nothing else."""
    if k != j: return "figure" in (k, j) and bare(k, a) == bare(j, b)
    if k == "date" and len(a) + len(b) == 7: return {*a[:2]} == {*b[:2]} and (None in (a[2], b[2]) or a[2] % 100 == b[2] % 100)
    if k == "date": return a[:2] == b[:2] and (a[2] == b[2] or None in (a[2], b[2]))
    if k == "figure": return a[:2] == b[:2] or a[2] == b[2] and not (a[1] and b[1])
    if k == "percentage": return a == b or abs(a - b) < 0.35 and any(abs(x - y) < 0.01 for x in (a, b) for y in (33.33, 66.67, 16.67, 12.5))
    return a == b or k == "amount" and a[1] == b[1] and "$" in (a[0], b[0]) and {a[0], b[0]} <= DOLLARS

def bare(k, v): return v[1] if k == "amount" else v[2] if k == "figure" else v
def marks(k, v):
    """Where to look for an equal value."""
    return {v[:2], v[1::-1]} if k == "date" else {n for x in {bare(k, v), v[0] if k == "figure" else None} if isinstance(x, (int, float)) and abs(x) < 1e300 for n in (round(x), int(x))} or {v}
