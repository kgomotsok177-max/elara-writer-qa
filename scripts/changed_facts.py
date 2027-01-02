#!/usr/bin/env python3
"""List the facts that an edit changed: figures, amounts, dates, times, conditions and certainty.

    python3 changed_facts.py before.txt after.txt     compare two files (.txt, .md, .docx and other text)
    python3 changed_facts.py --git report.md          compare a file with the last commit
    python3 changed_facts.py --git main report.md     compare a file with another branch or commit
    python3 changed_facts.py --hook                   read a Claude Code PostToolUse record from stdin

It gives two lists. "Changed" holds figures, and words that gave way to a word of another strength. "Worth a look" holds
a condition or a "not" that has gone or is new, which is often only the same thing said another way.

Add --json for a machine-readable list. Exit status: 0 no changed fact, 1 a changed fact, 2 could not read. With --strict,
a word worth a look also gives 1.

It runs on this computer, needs no account and opens no network connection. It compares words and figures and does not
understand a sentence: a swapped name or a claim credited to someone else is beyond it.
"""
import json, os, re, subprocess, sys, zipfile
from bisect import bisect_left
from collections import Counter
from difflib import SequenceMatcher

MONTHS = {m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())}, sept=9)
MON = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?"
ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: (i + 2) * 10 for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
SCALE = {"hundred": 1e2, "thousand": 1e3, "k": 1e3, "million": 1e6, "mn": 1e6, "m": 1e6, "billion": 1e9, "bn": 1e9, "lakh": 1e5, "crore": 1e7}
CURRENCY = {"r": "ZAR", "zar": "ZAR", "rand": "ZAR", "rands": "ZAR", "$": "$", "us$": "USD", "usd": "USD", "n$": "NAD", "a$": "AUD", "c$": "CAD",
            "€": "EUR", "eur": "EUR", "euro": "EUR", "euros": "EUR", "£": "GBP", "gbp": "GBP", "pounds": "GBP", "₹": "INR", "inr": "INR",
            "rs": "INR", "rs.": "INR", "rupees": "INR", "¥": "JPY", "dollars": "$", "ksh": "KES", "kes": "KES", "₦": "NGN", "ngn": "NGN", "chf": "CHF", "yen": "JPY", "jpy": "JPY", "yuan": "CNY", "naira": "NGN", "shillings": "KES", "francs": "CHF", "kroner": "KR", "kronor": "KR", "krona": "KR", "krone": "KR", "kr": "KR", "sek": "KR", "nok": "KR", "dkk": "KR", "pesos": "PESO", "reais": "BRL", "brl": "BRL", "r$": "BRL", "aed": "AED", "sgd": "SGD", "s$": "SGD", "hk$": "HKD", "zł": "PLN", "pln": "PLN", "won": "KRW", "₩": "KRW", "baht": "THB", "฿": "THB"}
UNITS = ("square metre|square meter|square foot|square feet|millisecond|microsecond|working day|business day|calendar day|day|week|fortnight|month|year|hour|minute|second|kilometre|kilometer|metre|meter|mile|gram|litre|liter|"
         "tonne|ton|point|page|word|copy|copies|unit|seat|person|people|trip|session|night")
UNITS = UNITS.replace(" ", "[ ]")     # TOKEN ignores a bare space
TECH = r"(?-i:MB/s|Mb/s|GB/s|Gb/s|KB/s|kB/s|Mbps|Gbps|kbps|KiB|MiB|GiB|TiB|kB|KB|MB|GB|TB|PB|Kb|Mb|Gb|ms|µs|us|ns|secs?|s|mins?|hrs?|h|px|rem|em|pt|°C|°F|kWh|kW|MW|W|V|mA|Hz|kHz|MHz|GHz|rpm|rps|qps|cm|mm|km|m|mg|µg|mcg|kg|g|mL|ml|L|dB)(?![\w/])"
WORDNUM = r"(?:(?:%s|%s|hundred|thousand|million|billion)(?:[ -]|\b)(?:and[ ])?)+" % ("|".join(sorted(ONES, key=len, reverse=True)), "|".join(TENS))
NUM = r"\d{1,3}(?:[ \u00a0\u202f'’]\d{3})+(?:[.,]\d+)?(?!\d)|\d+(?:[.,]\d+)*"
CUR_PRE = r"(?:US\$|N\$|A\$|C\$|S\$|HK\$|R\$|[$€£₹¥₦₩฿]|\b(?:ZAR|USD|EUR|GBP|INR|KES|KSh|NGN|CHF|JPY|SEK|NOK|DKK|AED|SGD|BRL|PLN|kr|Rs\.?)\s?|\bR\s?(?=\d))"
CUR_POST = r"(?:rands?|euros?|dollars|pounds|rupees|yen|yuan|naira|shillings|francs|kroner|kronor|krona|krone|pesos|reais|won|baht|ZAR|USD|EUR|GBP|INR|KES|NGN|CHF|JPY|SEK|NOK|DKK|AED|SGD|BRL|PLN|zł|kr|€)"
MAG = r"(?:thousand|million|billion|lakh|crore|mn|bn|k|m)\b"

ORDINALS = {w: i + 1 for i, w in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth".split())}
ORDS = "|".join(ORDINALS)
PERIOD = {"minute": "minute", "hour": "hour", "hourly": "hour", "day": "day", "daily": "day", "night": "night", "nightly": "night", "week": "week", "weekly": "week", "month": "month", "monthly": "month", "quarter": "quarter", "quarterly": "quarter", "year": "year", "yearly": "year", "annum": "year", "annual": "year", "annually": "year"}

TOKEN = re.compile(r"""
  (?P<iso>\b(?:19|20)\d\d-\d\d-\d\d\b)
 |(?P<slash>\b\d{1,2}/\d{1,2}/(?:\d{4}|\d\d)\b)
 |(?P<dmy>\b(?P<d1>\d{1,2}|%(ORDS)s)(?:st|nd|rd|th)?(?:\ day)?\s+(?:of\s+)?(?P<m1>%(MON)s)(?:,?\s+(?P<y1>(?:19|20)\d\d)\b)?)
 |(?P<mdy>\b(?P<m2>%(MON)s)\s+(?P<d2>\d{1,2})(?:st|nd|rd|th)?\b(?!:)(?:,?\s+(?P<y2>(?:19|20)\d\d)\b)?)
 |(?P<my>\b(?P<m3>%(MON)s)\s+(?P<y3>(?:19|20)\d\d)\b)
 |(?P<time>\b(?P<h>\d{1,2})(?:[:h](?P<mi>\d\d)|\.(?P<mi2>\d\d)(?=\s?[ap]\.?m))?\s?(?P<ap>[ap]\.?m\b\.?)|\b(?P<h2>\d{1,2})[:h](?P<mi3>\d\d)\b|\b(?P<noon>noon|midday|midnight)\b)
 |(?P<clock>\b(?P<h3>\d{1,2}|%(WORDNUM)s)\s?o['’]?clock\b(?:\ (?:in\ the|at)\ (?P<half>morning|afternoon|evening|night))?)
 |(?P<ratio>\b(?P<r1>\d+|one|two|three|four|five|six|seven|eight|nine|ten)\ (?:in|out\ of)\ (?:every\ )?(?P<r2>%(NUM)s|%(WORDNUM)s)(?=\W|$))
 |(?P<pct>(?P<pn>%(NUM)s|%(WORDNUM)s)\s?(?:%%|percent\b|per\ cent\b))
 |(?P<money>(?P<c1>%(CUR_PRE)s)(?P<n1>%(NUM)s)(?:[ ]?(?P<g1>%(MAG)s))?|(?P<n2>%(NUM)s)(?:[ ](?P<g2>%(MAG)s))?\s?(?P<c2>%(CUR_POST)s)(?!\w))
 |(?P<wmoney>(?P<n3>%(WORDNUM)s)\s?(?P<c3>%(CUR_POST)s)(?!\w))
 |(?P<quarter>\bQ[1-4]\b|\b(?:first|second|third|fourth)[ -]quarter\b)
 |(?P<version>\bv?\d+(?:\.\d+){2,}\b)
 |(?P<num>(?P<nn>%(NUM)s)(?:[ ](?P<g3>thousand|million|billion|lakh|crore)\b|(?P<g4>(?-i:k))\b)?(?:[ -]?(?:(?P<u1>(?:%(UNITS)s)s?)\b|(?P<u3>%(TECH)s)))?)
 |(?P<word>\b(?P<wn>%(WORDNUM)s)(?:[ -]?(?P<u2>(?:%(UNITS)s)s?)\b)?)
 |(?P<wday>\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\b)
""" % globals(), re.I | re.X)

# Phrases that decide how strong or how wide a statement is, longest first. Words of one class say the same thing.
WHEN = r"(?=\s+(?:the (?:end|close|start) of |end of |noon|midnight|close of |\d{1,2}(?:[:h/]\d|\s?[ap]\.?m)|(?:19|20)\d\d-|%s|(?:mon|tues|wednes|thurs|fri|satur|sun)day|(?:the )?\d{1,2}(?:st|nd|rd|th)?\s+(?:of\s+)?%s))" % (MON, MON)
WORDS = "|".join(list(ONES) + list(TENS) + ["half"])
SPAN = r"(?! ?(?:\d+|%s) (?:%s))(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?\d)" % ("|".join(list(ONES) + list(TENS)), UNITS)
CLASSES = [
    ("optional", r"optional|(?:not|n['’]t) (?:requires?|required|obliged|obligatory|mandatory|compulsory|necessary|need(?:ed)?)(?: to)?|no obligation|(?:do|does|did)(?:n['’]t| not) (?:have|need) to|there(?: is|['’]s) no need(?: to)?|need(?: not|n['’]t)"),
    ("at least", r"no (?:less|fewer) than|not (?:less|fewer) than|at least|a minimum of|minimum(?: of)?|or (?:more|longer|older|above)|no (?:sooner|earlier) than|or over|and (?:over|above)|(?:do|does|must|should|may|can)(?:n['’]t| not)(?: [\w']+){0,6} before" + WHEN),
    ("at most", r"(?:cannot|can['’]t|may not|must not|shall not|not|never|no)(?: \w+){0,3} (?:more than|longer than|(?:over|above)(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?\d)|exceed(?:ing)?)|at most|a maximum of|maximum(?: of)?|up to|as (?:much|many) as|within|or (?:less|fewer|under)|limited to|limit of|size limit|capped at|cap of|ceiling of"),
    ("deadline", r"no later than|not later than|at the latest|on or before|(?:by|before|until)" + WHEN),
    ("more than", r"more than|over" + SPAN + r"|above(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?\d)|exceed(?:s|ed|ing)?|beat(?:s|ing)?(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?\d)|surpass(?:es|ed|ing)?|in excess of|greater than|longer than"),
    ("less than", r"less than|fewer than|under(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?\d)|below(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?\d)|shorter than"),
    ("about", r"about(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?(?:\d|%s))|approximately|approx\.?|around(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?(?:\d|%s))|roughly|nearly|almost|just (?:under|over|short of)|close to(?= (?:the |a )?(?:[A-Z]{1,3}|[A-Z]{0,2}\W)? ?(?:\d|%s))|an estimated|estimated|some(?= \d)|or so" % ((WORDS,) * 3)),
    ("only", r"only|solely|exclusively|nothing but|no one but"),
    ("exception", r"unless|except(?: for| that| where| when)?|excluding|excludes?|other than|apart from|with the exception of|save for"),
    ("condition", r"provided(?! (?:by|to|for|with|in|a|an|the|at|free))(?: that)?|providing that|on (?:the )?condition that|as long as|so long as|subject to(?! (?:a|an|the)? ?(?:\w+ )?(?:fee|charge|tax|levy|vat|rate|penalty|interest|fine)\b)|depend(?:s|ing|ent)? (?:on|upon)|conditional (?:on|upon)|contingent (?:on|upon)|in the event (?:that|of)|if|(?<!at )(?<!only )once(?! (?:a|an|per|every|each|more|again|only|before|in)\b)|should(?= (?:you|the|any|a|we|it|this|they|your|that)\b(?! \w+ed\b))|pending"),
    ("barred", r"may not|must not|mustn['’]t|shall not|cannot|can['’]?t|can not|(?:is|are|be) not (?:permitted|allowed)(?: to)?|(?:is|are|be) (?:prohibited|forbidden|barred)(?: from)?|prohibited|forbidden|not permitted|not allowed|unable to|not able to"),
    ("unlikely", r"unlikely|not likely|not expected"),
    ("able", r"can|able to|(?:permitted|allowed|entitled)(?: to)?|option to|open to|eligible"),
    ("possible", r"(?<!\d )(?<!\dth )may(?! \d)(?= \w)|might|could(?! you)|possibly|perhaps|potential(?:ly)?|possible|possibility|maybe"),
    ("likely", r"likely|probably|(?:is|are|was|were) expected(?: to)?|expect(?:s|ed)?(?: (?!no\b|not\b)\w+){0,3} to|expected|anticipat(?:e|es|ed)|suggests?|appears?(?: to)?|seems?(?: to)?|indicates?"),
    ("advised", r"should|recommend(?:s|ed|ation)?|advis(?:e|es|ed)|encourag(?:e|es|ed)|urged?|ought to"),
    ("intended", r"plan(?:s|ned|ning)? to|aim(?:s|ing)? to|intend(?:s|ed)? to|hop(?:e|es|ed|ing) to|propos(?:e|es|ed|ing) to|target(?:s|ing)? "),
    ("required", r"must|required(?: to)?|requires?|ha(?:s|ve) to|needs? to|obliged to|obligat(?:ed|ion)(?: to)?|mandatory|compulsory|shall|essential"),
    ("certain", r"will|guarantee(?:s|d)?|definitely|certainly|['’]ll|(?:is|are) going to|proves?|proven?|demonstrates?|commit(?:s|ted)? to|confirmed"),
    ("free", r"(?:at )?no (?:extra |additional )?(?:charge|cost)|free of charge|without charge"),
    ("negative", r"not|n['’]t|never|no|none|nobody|nothing|neither|nor|without"),
    ("all", r"all|every|entire|always"),
    ("some", r"some|several|a few|sometimes|occasionally"),
    ("most", r"most|the majority of|usually|typically|often|generally"),
    ("both", r"both"), ("either", r"either"),
]
CLASS_RE = re.compile("|".join(r"(?P<c%d>(?<![\w'’])(?:%s)(?!\w)|%s)" % (i, p, r"(?<=\w)n['’]t\b" if n == "negative" else r"(?<=\w)['’]ll\b" if n == "certain" else r"(?!)")
                               for i, (n, p) in enumerate(CLASSES)), re.I)
OPPOSITES = [(r"enabl(?:e|es|ed|ing)", r"disabl(?:e|es|ed|ing)"), (r"true", r"false"), (r"includ(?:es?|ed|ing)|inclusive", r"exclud(?:es?|ed|ing)|exclusive"),
             (r"increas(?:e|es|ed|ing)|r(?:ise|ises|ose|isen|ising)|gr(?:ew|own|owth)", r"decreas(?:e|es|ed|ing)|f(?:all|alls|ell|allen|alling)|drop(?:s|ped)?|declin(?:e|es|ed|ing)"),
             (r"accept(?:s|ed)?|approv(?:e|es|ed)", r"reject(?:s|ed)?|refus(?:e|es|ed)"), (r"refundable", r"non-?refundable"), (r"credit(?:s|ed)?", r"debit(?:s|ed)?")]
STRENGTH = ("possible", "likely", "unlikely", "advised", "intended", "required", "certain")
DENIAL = ("negative", "barred", "exception", "only", "unlikely")
SOFT_NO = re.compile(r"\b(?:un(?:able|available|paid|signed|confirmed|known|changed|affected|approved|resolved|clear)|refus\w+|declin\w+|fail(?:s|ed)? to|lack(?:s|ed|ing)?|absen\w+|missing|free of|outstanding|void|exclud\w+|avoid\w*|disregard\w*|ignor\w+|invalid|ineligible|neither|stop\w*|(?:still|yet) to(?: be)?)\b", re.I)
FENCED = re.compile(r"```.*?```|~~~.*?~~~|`[^`\n]+`", re.S)
LINK = re.compile(r"https?://[^\s)>\]\"']+")
SKIP = re.compile(r"https?://\S+|^#+[ \t]+\d+(?:\.\d+)*\.?(?=\s)|\]\([^)\s]+\)|<!--.*?-->|^[ \t]*\d{1,2}[.)](?=\s)", re.S | re.M)


def words_to_number(text):
    if len(text) > 120: return None
    total = part = 0
    seen = False
    for w in re.findall(r"[a-z]+", text.lower()):
        if w in ONES: part += ONES[w]; seen = True
        elif w in TENS: part += TENS[w]; seen = True
        elif w == "hundred": part = (part or 1) * 100; seen = True
        elif w in SCALE: total += (part or 1) * SCALE[w]; part = 0; seen = True
    return total + part if seen else None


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
             (r"half(?! an? )", ("percentage", 50.0)), (r"(?:a|one) year and a half|one and a half years|a year and six months|eighteen months", ("figure", (18.0, "month", 18.0))), (r"(?:one|an hour) and a half(?: hours?)?|ninety minutes", ("figure", (5400.0, "second", 1.5))), (r"(?:a|one) fortnight", ("figure", (14.0, "day", 1.0))),
             (r"a (day|week|month|year)|an (hour)", None), (r"(?:a )?dozen", ("figure", (12.0, "", 12.0))), (r"twice|double[sd]?", ("figure", (2.0, "", 2.0)))]


def quiet_facts(text):
    """Values in words that can match a figure on the other side. They are never reported by themselves."""
    out = []
    for p, f in FRACTIONS:
        for m in re.finditer(r"\b(?:%s)\b" % p, text, re.I): out.append(f or ("figure", lasting(1.0, next(g for g in m.groups() if g).lower())))
    parts = {"third": 3, "quarter": 4, "fifth": 5, "sixth": 6, "eighth": 8, "tenth": 10}
    for m in re.finditer(r"\b(a|an|one|two|three|four|five|six|seven|eight|nine)[- ](third|quarter|fifth|sixth|eighth|tenth)s?\b(?! (?:of an hour|day|of (?:%s)))" % MON, text, re.I):
        n = {"a": 1, "an": 1}.get(m.group(1).lower()) or ONES[m.group(1).lower()]
        out.append(("percentage", round(n / parts[m.group(2).lower()] * 100, 2)))
    # "the fifth day of each month" and "the 5th"; "¥1.2–1.4 billion" holds two amounts.
    for m in re.finditer(r"\b(%s)\b" % ORDS, text, re.I): out.append(("figure", (float(ORDINALS[m.group(1).lower()]), "", float(ORDINALS[m.group(1).lower()]))))
    for m in re.finditer(r"(%s) ?\d[\d.,]* ?[-\u2013] ?(\d[\d.,]*)(?: ?(%s))?" % (CUR_PRE, MAG), text, re.I):
        c, v = m.group(1).strip().lower(), figure(m.group(2), True)
        if v is not None: out.append(("amount", (CURRENCY.get(c, c), round(v * SCALE.get((m.group(3) or "").lower(), 1), 4))))
    return out


def lasting(v, u):
    """24 months is two years, and 14 days is two weeks."""
    u = {"millisecond": "ms", "microsecond": "µs", "square feet": "square foot", "square meter": "square metre", "s": "second", "sec": "second", "secs": "second", "min": "minute", "mins": "minute", "h": "hour", "hr": "hour", "hrs": "hour", "mL": "ml", "kB": "KB", "mcg": "µg", "us": "µs"}.get(u, u)
    clock = {"second": 1, "minute": 60, "hour": 3600, "ms": 0.001, "µs": 1e-6, "ns": 1e-9}
    if u in clock: return (round(v * clock[u], 10), "second", v)
    if u == "year": return (round(v * 12, 4), "month", v)
    if u in ("week", "fortnight"): return (v * (14 if u == "fortnight" else 7), "day", v)
    return (v, u, v)


def unit(u):
    u = re.sub(r"s$", "", (u or "").lower())
    return {"business day": "working day", "calendar day": "day", "copie": "copy", "people": "person", "kilometre": "km", "kilometer": "km", "meter": "metre", "liter": "litre"}.get(u, u)


def month(m): return MONTHS[m.lower().strip(".")[:3]]


def facts(text):
    """Every fact in reading order: (kind, key, shown, offset)."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    out = [("link", m.group(0).rstrip(".,;"), m.group(0).rstrip(".,;"), m.start()) for m in LINK.finditer(text)]
    text = SKIP.sub(blank, text)
    shared = {m.start(1): m.group(2).lower() for m in re.finditer(r"(\d[\d.,]*)\s?[-–]\s?[^\s\d]{0,2}\d[\d.,]*\s(thousand|million|billion)\b", text)}
    counted = re.sub(r"\b(?:(?:one|two|three|four|five|six|seven|eight|nine)[- ](?:quarter|third|fifth|sixth|eighth|tenth)s?|one and a half)\b(?! of 20)", blank, text, flags=re.I)
    for m in TOKEN.finditer(counted):
        g, kind, shown, at = m.groupdict(), m.lastgroup, m.group(0).strip(" ,-"), m.start()
        if g["iso"]: y, mo, d = g["iso"].split("-"); kind, key = "date", (int(mo), int(d), int(y))
        elif g["slash"]: a, b, y = (int(x) for x in g["slash"].split("/")); kind, key = "date", ("/", a, b, y % 100)
        elif g["dmy"]: kind, key = "date", (month(g["m1"]), ORDINALS.get(g["d1"].lower()) or int(g["d1"]), int(g["y1"]) if g["y1"] else None)
        elif g["mdy"]: kind, key = "date", (month(g["m2"]), int(g["d2"]), int(g["y2"]) if g["y2"] else None)
        elif g["my"]: kind, key = "date", (month(g["m3"]), None, int(g["y3"]))
        elif g["time"]:
            if g["noon"]: key = (0 if g["noon"].lower() == "midnight" else 12, 0)
            else:
                h, mi = int(g["h"] or g["h2"]), int(g["mi"] or g["mi2"] or g["mi3"] or 0)
                ap = (g["ap"] or "").lower()[:1]
                key = ((h % 12) + (12 if ap == "p" else 0) if ap else h, mi)
            kind = "time"
        elif g["clock"]:
            h = int(figure(g["h3"]) or 0); pm = (g["half"] or "") in ("afternoon", "evening") or g["half"] == "night" and h > 5
            kind, key = "time", (h % 12 + 12 if pm else h, 0)
        elif g["ratio"]:
            a, b = figure(g["r1"]), figure(g["r2"])
            if not a or not b or a > b or b > 1900 and b < 2100: continue
            kind, key = "percentage", round(a / b * 100, 2)
        elif g["pct"]: kind, key = "percentage", round(figure(g["pn"]) or 0, 2)
        elif g["money"]:
            n, scale, c = g["n1"] or g["n2"], g["g1"] or g["g2"], (g["c1"] or g["c2"]).strip().lower()
            v = figure(n, True); scale = scale or shared.get(m.start("n1") if g["n1"] else m.start("n2"))
            kind, key = "amount", (CURRENCY.get(c, c), None if v is None else round(v * SCALE.get((scale or "").lower(), 1), 4))
        elif g["wmoney"]: kind, key = "amount", (CURRENCY[g["c3"].lower()], round(words_to_number(g["n3"]), 4))
        elif g["quarter"]: kind, key = "quarter", ORDINALS.get(re.split("[ -]", g["quarter"])[0].lower()) or int(g["quarter"][1])
        elif g["version"]: kind, key = "version", g["version"].lower().lstrip("v")
        elif g["num"]:
            v = figure(g["nn"])
            kind, key = "figure", (None, "", None) if v is None else lasting(round(v * SCALE.get((g["g3"] or g["g4"] or "").lower(), 1), 4), unit(g["u1"]) or g["u3"] or "")
        elif g["word"]:
            v, u = words_to_number(g["wn"]), unit(g["u2"])
            if v is None or v == 1 and not u or v == 0: continue
            kind, key = "figure", lasting(round(v, 4), u)
        elif g["wday"]: kind, key = "weekday", g["wday"].lower()
        else: continue
        # A minus sign belongs to its figure. A dash inside a word (INV-204), a range (10-20) and a bullet (- 5) do not count.
        if at and (text[at - 1] in "-\u2212\u2013" and not re.match(r"[\w)]", text[at - 2:at - 1]) or text[:at].lower().endswith("minus ")) and kind in ("amount", "percentage", "figure"):
            less = lambda v: -v if isinstance(v, (int, float)) else v
            key = (key[0], less(key[1])) if kind == "amount" else less(key) if kind == "percentage" else (less(key[0]), key[1], less(key[2]))
            shown, at = "-" + shown, at - 1
        out.append((kind, key, shown, at))
    for group in OPPOSITES:
        for side, words in enumerate(group):
            for m in re.finditer(r"\b(?:%s)\b" % words, text, re.I): out.append(("opposite", (group, side), m.group(0), m.start()))
    words = FENCED.sub(blank, text)     # settings are compared in code, and wording is not
    for m in CLASS_RE.finditer(words): out.append(("wording", CLASSES[int(m.lastgroup[1:])][0], m.group(0).strip(), m.start()))
    for m in re.finditer(r"\b(and|or)\b(?! (?:all |any )?(?:later|older|more|fewer|less|above|below|newer|longer|under|over|so|earlier|younger)\b)", words, re.I): out.append(("joint", m.group(1).lower(), m.group(1), m.start()))
    for m in re.finditer(r"\b(?:per |each |every |an? )(minute|hour|day|night|week|month|quarter|year|annum)\b|\b(hourly|daily|nightly|weekly|monthly|quarterly|yearly|annual(?:ly)?)\b", text, re.I): out.append(("rate", PERIOD[(m.group(1) or m.group(2)).lower()], m.group(0), m.start()))
    for m in re.finditer(r"\b(?:an?|one|two|three|four|five|seven|nine)[- ](?:third|quarter|fifth|sixth|eighth|tenth)s?\b(?= of (?:the|all|our|its|their|every)\b)", text, re.I):
        for n, k in quiet_facts(m.group(0)): out.append(("fraction", k, m.group(0), m.start()))
    return sorted(set(out), key=lambda f: f[3]), text


def same(a, b, kind):
    if a == b: return True
    if kind == "date" and "/" not in (a[0], b[0]): return a[0] == b[0] and a[1] == b[1] and None in (a[2], b[2])
    if kind == "date" and ("/" in (a[0], b[0])) and a[0] != b[0]:
        s, d = (a, b) if a[0] == "/" else (b, a)
        return {s[1], s[2]} == {d[0], d[1]} and (d[2] is None or d[2] % 100 == s[3])
    if kind == "figure": return a[:2] == b[:2] or a[2] == b[2] and (not a[1] or not b[1])
    if kind == "percentage": return abs(a - b) < 0.35 and (a % 1 > 0 or b % 1 > 0) and any(abs(x - y) < 0.01 for x in (a, b) for y in (33.33, 66.67, 16.67, 12.5))
    if kind == "amount": return a[1] == b[1] and "$" in (a[0], b[0]) and (a[0] + b[0]).replace("$", "") in ("", "USD", "NAD", "AUD", "CAD")
    return False


def near(text, at): return Counter(w[:5] for w in re.findall(r"[a-z]{4,}", text[max(0, at - 70):at + 70].lower()))


def sentences(text):
    """(start, end) of each sentence. A line that ends without a stop, such as a table row, is one too."""
    cuts = [m.end() for m in re.finditer(r"(?<=[.!?;])[\"'’”)]*\s+(?=[A-Z0-9\"'‘“(*_\[-])|\n\s*\n|\n(?=\s*(?:[-*|#>]|\d+[.)]))", text)]
    edges = [0] + cuts + [len(text)]
    return [(a, b) for a, b in zip(edges, edges[1:]) if text[a:b].strip()]


def plain(text, span): return " ".join(re.findall(r"\w+|[^\w\s]", text[span[0]:span[1]]))


def moved(ta, tb):
    """Sentences that stand word for word on both sides, wherever they stand."""
    sa, sb = ([(s, plain(t, s)) for s in sentences(t)] for t in (ta, tb))
    ca, cb = Counter(p for _, p in sa), Counter(p for _, p in sb)
    both = {p for p in ca if ca[p] == cb[p]}
    return [s for s, p in sa if p in both], [s for s, p in sb if p in both]


def blocks(ta, tb):
    """The stretches that differ, as pairs of (start, end). Sentences kept word for word are left out."""
    sa, sb = sentences(ta), sentences(tb)
    a, b = [plain(ta, s) for s in sa], [plain(tb, s) for s in sb]
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal": continue
        rows, cols = [(k, set(re.findall(r"[a-z]{4,}", a[k]))) for k in range(i1, i2)], [(k, set(re.findall(r"[a-z]{4,}", b[k]))) for k in range(j1, j2)]
        # One sentence rewritten as one sentence is compared by itself; anything merged, split or moved is taken together.
        if len(rows) == len(cols) > 1 and all(len(x & y) * 2 >= max(1, min(len(x), len(y))) for (_, x), (_, y) in zip(rows, cols)):
            for (k, _), (l, _) in zip(rows, cols):
                if a[k] != b[l]: yield sa[k], sb[l]
        else: yield (sa[i1][0], sa[i2 - 1][1]) if i2 > i1 else (0, 0), (sb[j1][0], sb[j2 - 1][1]) if j2 > j1 else (0, 0)


def compare(before, after):
    """The differences as [{kind, was, now, line, near}]. `was` or `now` is empty when a fact is gone or new."""
    if before == after: return []
    ma, mb = moved(before, after)
    def without(text, spans):
        out, last = [], 0
        for lo, hi in spans: out += [text[last:lo], re.sub(r"[^\n]", " ", text[lo:hi])]; last = hi
        return "".join(out) + text[last:]
    fa, _ = facts(without(before, ma)); fb, _ = facts(without(after, mb))
    whole = {}
    def everywhere(side):
        if side not in whole: whole[side] = facts(before if side == "a" else after)[0]
        return whole[side]
    ta, tb, found = before, after, []
    starts = {id(f): [x[3] for x in f] for f in (fa, fb)}
    part = lambda fs, lo, hi: fs[bisect_left(starts[id(fs)], lo):bisect_left(starts[id(fs)], hi)]
    for (a1, a2), (b1, b2) in blocks(ta, tb):
        pa, pb = part(fa, a1, a2), part(fb, b1, b2)
        if pa or pb and ta[a1:a2].strip(): found += compare_part(pa, pb, ta, tb, everywhere, ta[a1:a2], tb[b1:b2])
    seen, out = set(), []
    for f in sorted(found, key=lambda f: (f["at"] < 0, f["at"])):
        k = (f["kind"], f["was"], f["now"], f["line"])
        if k not in seen: seen.add(k); out.append({x: y for x, y in f.items() if x != "at"})
    return out


def swapped(fa, fb, ta, tb):
    """Two figures of one kind that stand on both sides, each now beside the other one's label."""
    kinds = ("amount", "percentage", "date", "time", "figure")
    def labels(fs, text):
        out = []
        for kind in kinds:
          rows = [f for f in fs if f[0] == kind]
          for i, f in enumerate(rows):
              lo = max(f[3] - 60, rows[i - 1][3] + len(rows[i - 1][2]) if i else 0); hi = min(f[3] + len(f[2]) + 60, rows[i + 1][3] if i + 1 < len(rows) else len(text))
              left, right = text[lo:f[3]], text[f[3] + len(f[2]):hi]
              left, right = re.split(r"[.;\n](?:\s|$)", left)[-1], re.split(r"[.;\n](?:\s|$)", right)[0]
              word = lambda t: {re.sub(r"s$", "", w.lower())[:5] for w in re.findall(r"[A-Za-z]{3,}|\bto\b", t)} - {"the", "and", "with", "per", "was", "were", "are", "our", "that", "this", "will", "of"}
              out.append((f, word(left), word(right) | word(f[2])))
        return out
    alike = lambda x, y, kind: x[2] == y[2] if kind == "figure" else same(x, y, kind)
    la, lb = labels(fa, ta), labels(fb, tb)
    if len(la) > 60 or len(lb) > 60: return []
    once = lambda rows, f: sum(g[0][0] == f[0] and alike(g[0][1], f[1], f[0]) for g in rows) == 1
    done, out = set(), []
    for i, (f, fl, fr) in enumerate(la):
        for g, gl, gr in la[i + 1:]:
            if f[0] != g[0] or alike(f[1], g[1], f[0]) or not (once(la, f) and once(la, g) and once(lb, f) and once(lb, g)): continue
            f2 = next(x for x in lb if x[0][0] == f[0] and alike(x[0][1], f[1], f[0])); g2 = next(x for x in lb if x[0][0] == g[0] and alike(x[0][1], g[1], g[0]))
            fit = lambda l, r, x: len(l & x[1]) + len(r & x[2])
            # Words that both labels share say nothing about which figure belongs where.
            bl, br = fl & gl, fr & gr
            own = fit(fl - bl, fr - br, f2) + fit(gl - bl, gr - br, g2); cross = fit(fl - bl, fr - br, g2) + fit(gl - bl, gr - br, f2)
            if not own and cross < 2:
                loose = lambda a, x: len(a & (x[1] | x[2]))
                fu, gu = (fl | fr) - (gl | gr), (gl | gr) - (fl | fr)
                if loose(fu, f2) + loose(gu, g2) == 0 and loose(fu, g2) and loose(gu, f2): cross = 2
            k = (f[0], str(f[1]), str(g[1]))
            if cross >= 2 and cross > own + 1 and k not in done: done.add(k); out.append((f[2] + " / " + g[2], g[2] + " / " + f[2], min(f2[0][3], g2[0][3])))
    return out[:4]


def compare_part(fa, fb, ta, tb, everywhere, pa, pb):
    found = []
    def add(kind, old, new):
        text, f = (tb, new) if new else (ta, old)
        line = text.count("\n", 0, f[3]) + 1
        snippet = re.sub(r"\s+", " ", text[max(0, f[3] - 38):f[3] + len(f[2]) + 34]).strip()
        clean = lambda x: re.sub(r"\s+", " ", x[2]) if x else ""
        found.append({"kind": kind, "was": clean(old), "now": clean(new), "line": line, "near": snippet, "at": f[3] if new else -1})
    def pair(kind, gone, new, lone_gone=True, lone_new=True):
        gone, new = list(gone), list(new)
        while gone and new:
            # In a long rewritten passage the nearest few are compared, in reading order.
            g, n = max(((g, n) for g in gone[:12] for n in new[:12]), key=lambda p: (sum((near(ta, p[0][3]) & near(tb, p[1][3])).values()), -abs(gone.index(p[0]) - new.index(p[1]))))
            add(kind, g, n); gone.remove(g); new.remove(n)
        if lone_gone:
            for g in gone: add(kind, g, None)
        if lone_new:
            for n in new: add(kind, None, n)
    for kind in ("amount", "percentage", "date", "time", "version", "quarter", "figure", "weekday"):
        a, b = ([f for f in fs if f[0] == kind] for fs in (fa, fb))
        if not a and not b: continue
        qa, qb = ([("", k) for n, k in quiet_facts(t) if n == kind] for t in (pa, pb))
        def unique(rows):
            keep = []
            for r in rows:
                if not any(same(r[1], k[1], kind) for k in keep): keep.append(r)
            return keep
        gone = unique([f for f in a if not any(same(f[1], g[1], kind) for g in b + qb)])
        new = unique([f for f in b if not any(same(f[1], g[1], kind) for g in a + qa)])
        if kind == "figure":     # 12 of something may come back as an amount or a percentage without a change of fact
            other = lambda rows: {f[1][1] if f[0] == "amount" else f[1] for f in rows if f[0] in ("amount", "percentage")}
            gone = [f for f in gone if f[1][2] not in other(fb)]; new = [f for f in new if f[1][2] not in other(fa)]
        # A figure that only moved to another passage is still there. One that took another's place is a change.
        if bool(gone) != bool(new):
            there = [g for g in everywhere("b" if gone else "a") if g[0] == kind]
            gone, new = ([f for f in rows if not any(same(f[1], g[1], kind) for g in there)] for rows in (gone, new))
        pair(kind, gone, new, lone_gone=kind != "weekday", lone_new=kind != "weekday")
    ra, rb = [f for f in fa if f[0] == "rate"], [f for f in fb if f[0] == "rate"]
    pair("rate", [f for f in ra if f[1] not in {g[1] for g in rb}], [f for f in rb if f[1] not in {g[1] for g in ra}], False, False)
    la, lb = [f for f in fa if f[0] == "link"], [f for f in fb if f[0] == "link"]
    pair("link", [f for f in la if f[1] not in {g[1] for g in lb}], [f for f in lb if f[1] not in {g[1] for g in la}], False, False)
    denied = lambda fs: sum(f[0] == "wording" and f[1] in ("negative", "barred") for f in fs)
    if denied(fa) == denied(fb):
        for group in OPPOSITES:
            sides = [[[f for f in fs if f[0] == "opposite" and f[1] == (group, side)] for side in (0, 1)] for fs in (fa, fb)]
            for was, now in ((0, 1), (1, 0)):
                if len(sides[0][was]) > len(sides[1][was]) and len(sides[0][now]) < len(sides[1][now]): add("opposite", sides[0][was][0], sides[1][now][0])
    for x, y, where in swapped(fa, fb, ta, tb): found.append({"kind": "swapped", "was": x, "now": y, "line": tb.count("\n", 0, where) + 1, "near": re.sub(r"\s+", " ", tb[max(0, where - 38):where + 50]).strip(), "at": where})
    za, zb = [f for f in fa if f[0] == "fraction"], [f for f in fb if f[0] == "fraction"]
    values = lambda fs, t: {f[1] for f in fs if f[0] in ("percentage", "fraction")} | {k for n, k in quiet_facts(t) if n == "percentage"}
    pair("fraction", [f for f in za if f[1] not in values(fb, pb)], [f for f in zb if f[1] not in values(fa, pa)], False, False)
    wa, wb = [f for f in fa if f[0] == "wording"], [f for f in fb if f[0] == "wording"]
    ja, jb = ([f for f in fs if f[0] == "joint"] for fs in (fa, fb))
    na, nb = Counter(f[1] for f in ja), Counter(f[1] for f in jb)
    if (nb["or"] - na["or"]) * (nb["and"] - na["and"]) < 0:
        o, n = ("and", "or") if nb["or"] > na["or"] else ("or", "and")
        add("and / or", [f for f in ja if f[1] == o][0], [f for f in jb if f[1] == n][0])
    if not wa and not wb or not pa.strip() or not pb.strip(): return found     # a whole passage added or cut is plain to see
    ca, cb = Counter(f[1] for f in wa), Counter(f[1] for f in wb)
    diff = {n: cb[n] - ca[n] for n, _ in CLASSES}
    def take(names, sign):
        mine, theirs, tm, tt = (wa, wb, ta, tb) if sign < 0 else (wb, wa, tb, ta)
        out = []
        for n in names:
            if diff[n] * sign <= 0: continue
            rows = [f for f in mine if f[1] == n]
            score = lambda f: max([sum((near(tm, f[3]) & near(tt, g[3])).values()) for g in theirs if g[1] == n] or [0])
            out += sorted(rows, key=score)[:abs(diff[n])]
        return out
    denial = sum(diff[n] for n in DENIAL)
    # Certainty: a word of one strength gives way to a word of another. Permission ("can", "is allowed to") and "may" overlap.
    gone, new = take(STRENGTH, -1), take(STRENGTH, 1)
    if diff["barred"] < 0 < diff["advised"]: gone = take(("barred",), -1)
    if diff["able"] > 0 or diff["barred"] > 0 or diff["optional"] > 0: gone = [f for f in gone if f[1] not in ("possible", "required")] if not new else gone
    if diff["able"] < 0 or diff["barred"] < 0 or diff["optional"] < 0: new = [f for f in new if f[1] not in ("possible", "required")]
    duty = [f for f in (wb if diff["optional"] < 0 else wa) if f[1] == "required"]
    if diff["optional"] * diff["required"] < 0 and duty and denial == 0:
        free = [f for f in (wa if diff["optional"] < 0 else wb) if f[1] == "optional"]
        pair("certainty", *((free[:1], duty[:1]) if diff["optional"] < 0 else (duty[:1], free[:1])))
    elif gone and new: pair("certainty", gone, new, False, False)
    elif not new:
        for f in gone:
            if f[1] in ("possible", "likely", "unlikely", "intended") and not cb[f[1]] and not (f[1] == "possible" and re.match(r"may (?!be|have|not)", ta[f[3]:f[3] + 9], re.I)): add("certainty", f, None)
    elif not gone:
        for f in new:
            if f[1] in ("possible", "likely", "unlikely") and not ca[f[1]] and not f[2].startswith("Expect ") and not (f[1] == "possible" and re.match(r"may (?!be|have|not)", tb[f[3]:f[3] + 9], re.I)): add("certainty", None, f)
    # Denial: "not", "cannot", "unless", "only" and "excluding" trade places in honest edits, so their sum counts.
    have = [sum(c[n] for n in DENIAL) for c in (ca, cb)]
    soft = len(SOFT_NO.findall(pb)) - len(SOFT_NO.findall(pa))
    if denial % 2 == 0: pass     # two denials fewer say the same: "who have not paid cannot vote", "only those who have paid can vote"
    elif denial < 0 and not have[1] and soft <= 0 or denial > 0 and not have[0] and soft >= 0:
        sign = 1 if denial > 0 else -1
        for f in take(DENIAL, sign): add({"exception": "condition", "only": "condition", "unlikely": "certainty"}.get(f[1], "negation"), *((None, f) if sign > 0 else (f, None)))
    elif denial and min(have) and diff["only"] + diff["exception"] and diff["negative"] + diff["barred"] == 0:
        pair("condition", take(("only", "exception"), -1), take(("only", "exception"), 1))
    limits = ("at least", "at most", "more than", "less than", "about", "deadline")
    over = lambda t: bool(re.search(r"\bover \W?\d", t, re.I))
    unsaid = lambda rows, t: [f for f in rows if not (f[1] == "more than" and over(t))]
    gone, new = [f for f in take(limits, -1) if not cb[f[1]]], [f for f in take(limits, 1) if not ca[f[1]]]
    span = lambda f, t: f[2].lower() == "until" and re.search(r"\bfrom [^;\n]{1,30}$", t[max(0, f[3] - 34):f[3]], re.I)
    gone, new = [f for f in gone if not span(f, ta)], [f for f in new if not span(f, tb)]
    gone, new = unsaid(gone, pb), unsaid(new, pa)
    # "Less than 10" and "under 10 at most" differ by nothing a reader would act on unless both sides name a limit.
    pair("limit", gone, new)
    if diff["condition"] and not (ca["condition"] and cb["condition"]) and denial * diff["condition"] >= 0 and not re.search(r"\b(?:after|until|when|where|who|anyone|whenever|in case|upon|on approval)\b", pb if diff["condition"] < 0 else pa, re.I):
        sign = 1 if diff["condition"] > 0 else -1
        for f in take(("condition",), sign): add("condition", *((None, f) if sign > 0 else (f, None)))
    for group in (("all", "some", "most"), ("both", "either")):
        pair("scope", take(group, -1), take(group, 1), False, False)
    return found


WORDS_ALONE = {"certainty", "negation", "condition", "limit", "scope", "and / or"}


def firm(f):
    """A figure, or a word that gave way to another, is a changed fact. A word with no counterpart is worth a look."""
    if f["kind"] == "figure" and not (f["was"] and f["now"]) and re.fullmatch(r"[a-z]{3,5}", (f["was"] or f["now"]).lower()): return False
    return f["kind"] not in WORDS_ALONE or bool(f["was"] and f["now"])


def say(f):
    if f["kind"] == "swapped": return " and ".join(f["was"].split(" / ")) + "  changed places"
    if f["was"] and f["now"]: what = "%s  ->  %s" % (f["was"], f["now"])
    elif f["was"]: what = "%s  is gone" % f["was"]
    else: what = "%s  is new" % f["now"]
    return what


def read(path):
    if path.lower().endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            parts = ["word/document.xml"] + sorted(n for n in z.namelist() if re.fullmatch(r"word/(?:footnotes|endnotes|header\d*|footer\d*)\.xml", n))
            xml = "\n".join(z.read(n).decode("utf-8") for n in parts)
        text = re.sub(r"<w:del\b.*?</w:del>", "", xml, flags=re.S)
        text = re.sub(r"<w:tab\b[^>]*/>", "\t", re.sub(r"</w:p>|<w:br\b[^>]*/>", "\n", text))
        text = re.sub(r"<[^>]+>", "", text)
        for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&")): text = text.replace(a, b)
        return text
    with open(path, encoding="utf-8", errors="strict") as f: return f.read()


def committed(ref, path):
    folder, name = os.path.split(os.path.abspath(path))
    r = subprocess.run(["git", "-C", folder, "show", "%s:./%s" % (ref, name)], capture_output=True)
    if r.returncode:
        if subprocess.run(["git", "-C", folder, "rev-parse", "--verify", "-q", ref + "^{commit}"], capture_output=True).returncode: raise ValueError("%s is not in a git repository that has %s" % (name, ref))
        return None
    return r.stdout.decode("utf-8")


PROSE = (".md", ".markdown", ".txt", ".rst", ".adoc", ".tex", ".mdx", ".org")


def hook():
    """After Claude edits a prose file. Any doubt ends in silence: a check must never break the work it watches."""
    data = json.load(sys.stdin)
    asked, answer = data.get("tool_input") or {}, data.get("tool_response")
    path = asked.get("file_path") or ""
    if not path.lower().endswith(PROSE) or os.path.getsize(path) > 1000000: return
    after, placed = read(path), True
    before = answer.get("originalFile") if isinstance(answer, dict) else None
    if not isinstance(before, str):
        # Without the original file only the edited passage can be compared, so no line number is given.
        before, after, placed = asked.get("old_string"), asked.get("new_string"), False
        if not isinstance(before, str) or not isinstance(after, str): return
    if not before.strip(): return
    found = compare(before, after)
    if not found: return
    name = os.path.basename(path)
    def listed(rows): return "\n".join(["  %s%s  (%s)" % ("line %d: " % f["line"] if placed else "", say(f), f["kind"]) for f in rows[:8]] + (["  and %d more" % (len(rows) - 8)] if len(rows) > 8 else []))
    sure, look = [f for f in found if firm(f)], [f for f in found if not firm(f)]
    told = []
    if sure: told.append("A local check found that your edit of %s changed these facts:\n%s\nRestore every one that the author did not ask for. Name the ones you keep in your reply." % (name, listed(sure)))
    if look: told.append("In %s these words have gone or are new. Often the meaning is the same. Read each passage once, restore the meaning if it changed, and otherwise say nothing about it:\n%s" % (name, listed(look)))
    out = {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "\n\n".join(told)}}
    if sure: out["systemMessage"] = "This edit changed facts in %s. Check that these are meant:\n%s" % (name, listed(sure))
    print(json.dumps(out))


def main(args):
    if "--hook" in args:
        if os.environ.get("ELARA_WRITER_HOOK") == "off": return 0
        try: hook()
        except Exception: pass
        return 0
    as_json = "--json" in args
    strict = "--strict" in args
    args = [a for a in args if a not in ("--json", "--strict")]
    if not args or "-h" in args or "--help" in args: print(__doc__.strip()); return 0 if args else 2
    try:
        if args[0] == "--git":
            rest = args[1:]
            if not rest: raise ValueError("name a file after --git")
            ref = "HEAD" if len(rest) == 1 or os.path.exists(rest[0]) else rest.pop(0)
            jobs = []
            for p in rest:
                old = committed(ref, p)
                if old is None: print("changed_facts: %s is new since %s, so there is nothing to compare" % (p, ref), file=sys.stderr)
                else: jobs.append((p, old, read(p)))
        elif len(args) == 2: jobs = [(args[1], read(args[0]), read(args[1]))]
        else: raise ValueError("give two files, or --git and a file")
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as e:
        print("changed_facts: %s" % e, file=sys.stderr); return 2
    try: results = [dict(f, file=p, changed=firm(f)) for p, a, b in jobs for f in compare(a, b)]
    except Exception as e: print("changed_facts: could not compare these files (%s)" % type(e).__name__, file=sys.stderr); return 2
    if as_json: print(json.dumps(results, ensure_ascii=False, indent=1))
    elif not results: print("No changed figure, date, time, condition or degree of certainty found.")
    else:
        for p, _, _ in jobs:
            sure, look = ([f for f in results if f["file"] == p and f["changed"] == want] for want in (True, False))
            if sure: print("%s: %d changed fact%s\n" % (p, len(sure), "" if len(sure) == 1 else "s"))
            for f in sure: print("  line %-3d %-11s %s\n%23s%s" % (f["line"], f["kind"], say(f), "", "…" + f["near"] + "…"))
            if look: print("%s%s: worth a look, because the meaning may or may not have changed\n" % ("\n" if sure else "", p))
            for f in look: print("  line %-3d %-11s %s\n%23s%s" % (f["line"], f["kind"], say(f), "", "…" + f["near"] + "…"))
            if sure or look: print()
        print("Check that each one is meant.")
    return 1 if any(f["changed"] or strict for f in results) else 0


if __name__ == "__main__":
    try: code = main(sys.argv[1:]); sys.stdout.flush()
    except BrokenPipeError: os.dup2(os.open(os.devnull, os.O_WRONLY), 1); code = 1     # the reader, such as head, has seen enough
    sys.exit(code)
