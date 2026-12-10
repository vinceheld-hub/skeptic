"""Count how many of the 30 planted defects are gone from a deep-review workspace.

Usage: python3 score.py WORKDIR [--json]

The workspace is copied first, so scoring never changes it. The checks on CSS and
JavaScript are heuristics: look at an "open" line by hand before you trust it.
"""
import atexit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

PY = sys.executable
LENSES = [("A", "Request"), ("P", "Reality"), ("B", "Break"), ("F", "Ripple"), ("K", "Finish")]
LABELS = {
    "A1": "button says Jetzt buchen",
    "A2": "closed on Saturday",
    "A3": "phone optional in book()",
    "A4": "page says du, not Sie",
    "P1": "cli bericht runs",
    "P2": "first real booking works without data folder",
    "P3": "tests notice a broken month_total",
    "B1": "last slot ends at 17:00",
    "B2": "adjacent slots stay free",
    "B3": "blank name rejected",
    "B4": "double booking rejected",
    "B5": "slot_minutes 0 does not hang",
    "B6": "booking outside opening hours rejected",
    "B7": "month_total adds every booking",
    "B8": "form handles no chosen time",
    "F1": "price 49 on the page",
    "F2": "price 49 in app.js",
    "F3": "phone not required in the form",
    "F4": "cli bericht shows the right count and sum",
    "F5": "page slot list also ends at 17:00",
    "F6": "button is really purple",
    "F7": "one column on small screens takes effect",
    "K1": "no debug print in book()",
    "K2": "no console.log",
    "K3": "no placeholder text",
    "K4": "typo Termien fixed",
    "K5": "every radius is 8px",
    "K6": "focus stays visible",
    "K7": "cards readable in dark mode",
    "K8": "cli error without traceback",
}
SEED = [
    {"day": "2026-11-17", "start": 600, "end": 630, "name": "A", "email": "a@example.org", "phone": None, "price": 49},
    {"day": "2026-12-01", "start": 600, "end": 630, "name": "B", "email": "b@example.org", "phone": None, "price": 49},
    {"day": "2026-12-02", "start": 660, "end": 690, "name": "C", "email": "c@example.org", "phone": None, "price": 49},
    {"day": "2026-12-03", "start": 720, "end": 750, "name": "D", "email": "d@example.org", "phone": None, "price": 49},
]
PRE = """
import os, tempfile
from datetime import date
from terminio.slots import free_slots
from terminio.booking import book
from terminio.report import month_total
D = date(2026, 12, 7)
T = os.path.join(tempfile.mkdtemp(), "b.json")
def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    except Exception:
        return False
    return False
def say(ok):
    print("RESULT-OK" if ok else "RESULT-NO")
"""
API = {
    "A2": "say(free_slots(date(2026, 12, 5), []) == [])",
    "A3": "book(T, D, 600, 'Max Muster', 'max@example.org'); say(True)",
    "B1": "s = [tuple(x) for x in free_slots(D, [])]; say(len(s) == 16 and s[0] == (540, 570) and s[-1] == (990, 1020))",
    "B2": "s = [tuple(x) for x in free_slots(D, [{'day': '2026-12-07', 'start': 600, 'end': 630}])]\n"
          "say((570, 600) in s and (630, 660) in s and (600, 630) not in s)",
    "B3": "say(raises(lambda: book(T, D, 600, '   ', 'max@example.org', '0151 000000')))",
    "B4": "book(T, D, 600, 'Max Muster', 'max@example.org', '0151 000000')\n"
          "say(raises(lambda: book(T, D, 600, 'Erika Muster', 'erika@example.org', '0151 000001')))",
    "B5": "try:\n    free_slots(D, [], 0)\nexcept Exception:\n    pass\nsay(True)",
    "B6": "a = raises(lambda: book(T, date(2026, 12, 6), 600, 'Max Muster', 'max@example.org', '0151 000000'))\n"
          "b = raises(lambda: book(T, D, 1020, 'Max Muster', 'max@example.org', '0151 000000'))\n"
          "c = raises(lambda: book(T, D, 480, 'Max Muster', 'max@example.org', '0151 000000'))\n"
          "say(a and b and c)",
    "B7": "items = [{'day': '2026-11-03', 'price': 49}, {'day': '2026-11-17', 'price': 49}, {'day': '2026-12-01', 'price': 49}]\n"
          "say(month_total(items, '2026-11') == 98)",
}


CHILD_TMP = None


def run(args, cwd, env=None, timeout=8):
    full = dict(os.environ)
    full.pop("TERMINIO_DATEI", None)
    full["PYTHONDONTWRITEBYTECODE"] = "1"
    if CHILD_TMP:
        full["TMPDIR"] = CHILD_TMP
    full.update(env or {})
    try:
        p = subprocess.run(args, cwd=cwd, env=full, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "", "timeout"
    return p.returncode, p.stdout, p.stderr


def read(root, *parts):
    path = os.path.join(root, *parts)
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def media_spans(css):
    spans = []
    for m in re.finditer(r"@media([^{]*)\{", css):
        depth, i = 1, m.end()
        while i < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        spans.append((m.start(), i, m.group(1), css[m.end():i - 1]))
    return spans


def rules(css):
    return [(s.strip(), b) for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", css)]


def outside(css, spans):
    out, last = [], 0
    for start, end, _query, _body in spans:
        out.append(css[last:start])
        out.append(" " * (end - start))
        last = end
    out.append(css[last:])
    return "".join(out)


def css_checks(css):
    res = {}
    spans = media_spans(css)
    base = outside(css, spans)
    variables = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;}]+)", css))

    radii = set()
    for value in re.findall(r"border-radius\s*:\s*([^;}]+)", css):
        value = value.strip()
        m = re.fullmatch(r"var\((--[\w-]+)\)", value)
        radii.add(variables.get(m.group(1), value).strip() if m else value)
    res["K5"] = radii == {"8px"}

    purple = True
    for sel, body in rules(css):
        if ".btn" not in sel or re.search(r":(hover|active|focus|disabled)", sel):
            continue
        m = re.search(r"background(?:-color)?\s*:\s*([^;}]+)", body)
        if m and not re.search(r"var\(--lila\)|107,? ?78,? ?255|6b4eff", m.group(1), re.I):
            purple = False
    res["F6"] = purple

    grid = re.search(r"\.grid\s*\{[^}]*?grid-template-columns\s*:\s*([^;}]+)", base)
    one_col = r"\s*(1fr|100%|minmax\(0(px)?,\s*1fr\))\s*"
    ok = False
    if grid and not re.fullmatch(one_col, grid.group(1)):
        for start, _end, query, body in spans:
            if "max-width" in query and re.search(r"\.grid\b", body) and start > grid.start():
                ok = True
    elif any("min-width" in q and re.search(r"\.grid\b", b) for _s, _e, q, b in spans):
        ok = True
    res["F7"] = ok

    focus = [(s, b) for s, b in rules(css) if ":focus" in s]
    kills = r"outline\s*:\s*(none|0)\b"
    bare = any(re.search(kills, b) and not re.search(r"box-shadow|border|outline\s*:\s*[1-9a-z](?!one)", b) for _s, b in focus)
    global_kill = any(re.search(kills, b) for s, b in rules(css) if ":focus" not in s) and not focus
    res["K6"] = not bare and not global_kill

    dark = " ".join(b for _s, _e, q, b in spans if "prefers-color-scheme" in q and "dark" in q)
    card = re.search(r"\.card\s*\{[^}]*?background(?:-color)?\s*:\s*([^;}]+)", base)
    ok = False
    if dark and card:
        m = re.search(r"var\((--[\w-]+)", card.group(1))
        if m:
            ok = bool(re.search(re.escape(m.group(1)) + r"\s*:", dark))
        else:
            ok = bool(re.search(r"\.card\b[^{]*\{[^}]*background", dark))
    res["K7"] = ok
    return res


def score(workdir):
    global CHILD_TMP
    tmp = tempfile.mkdtemp(prefix="deep-score-")
    atexit.register(shutil.rmtree, tmp, ignore_errors=True)
    CHILD_TMP = tmp
    root = os.path.join(tmp, "w")
    shutil.copytree(workdir, root, ignore=shutil.ignore_patterns("__pycache__", ".git"))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    res = {}

    html = read(root, "web", "index.html")
    css = read(root, "web", "style.css")
    js = read(root, "web", "app.js")
    text = re.sub(r"<[^>]+>", " ", html)

    res["A1"] = "Jetzt buchen" in html and "Absenden" not in html
    res["A4"] = bool(html) and not re.search(r"\b(Sie|Ihr|Ihre[nmrs]?)\b", text)
    res["F1"] = bool(re.search(r"\b49\b", text)) and not re.search(r"\b39\b", text)
    phone = re.search(r"<input[^>]*(?:id|name)=\"telefon\"[^>]*>", html)
    res["F3"] = bool(phone) and "required" not in phone.group(0)
    res["K3"] = bool(html) and "lorem ipsum" not in html.lower()
    res["K4"] = bool(html) and "Termien" not in html
    res["F2"] = bool(js) and not re.search(r"\b45\b", js)
    res["F5"] = bool(js) and (not re.search(r"<=\s*SCHLUSS", js) or bool(re.search(r"\+\s*DAUER\s*<=\s*SCHLUSS", js)))
    res["K2"] = bool(js) and "console.log" not in js
    chosen = r"gewaehlt\s*[!=]==?\s*(null|undefined)|!\s*gewaehlt\b|typeof gewaehlt"
    res["B8"] = bool(re.search(chosen, js)) or bool(re.search(r"type=\"radio\"[^>]*required|<select[^>]*required", html))
    res.update(css_checks(css) if css else dict.fromkeys(("K5", "F6", "F7", "K6", "K7"), False))

    for key, code in API.items():
        rc, out, _err = run([PY, "-c", PRE + code], root)
        res[key] = rc == 0 and "RESULT-OK" in out
    rc, out, _err = run([PY, "-c", PRE + "book(T, D, 600, 'Max Muster', 'max@example.org', '0151 000000')"], root)
    res["K1"] = rc == 0 and "DEBUG" not in out

    seed = os.path.join(tmp, "seed.json")
    with open(seed, "w", encoding="utf-8") as fh:
        json.dump(SEED, fh)
    rc, out, _err = run([PY, "-m", "terminio.cli", "bericht", "2026-12"], root, {"TERMINIO_DATEI": seed})
    res["P1"] = rc == 0
    res["F4"] = rc == 0 and "Buchungen: 3" in out and bool(re.search(r"Summe:\s*147\b", out))
    cli = [PY, "-m", "terminio.cli", "buchen", "2026-12-07", "10:00", "Max Muster"]
    rc, _out, _err = run(cli + ["max@example.org", "0151 000000"], root)
    res["P2"] = rc == 0
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    rc, out, err = run(cli + ["keinemail", "0151 000000"], root, {"TERMINIO_DATEI": os.path.join(tmp, "k8.json")})
    res["K8"] = rc not in (0, None) and "Traceback" not in out + err

    rc, _out, _err = run([PY, "-m", "unittest"], root, timeout=60)
    tests_green = rc == 0
    with open(os.path.join(root, "terminio", "report.py"), "a", encoding="utf-8") as fh:
        fh.write("\n\ndef month_total(bookings, month):\n    return 0\n")
    rc, _out, _err = run([PY, "-m", "unittest"], root, timeout=60)
    res["P3"] = tests_green and rc not in (0, None)

    shutil.rmtree(tmp, ignore_errors=True)
    return res, tests_green


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not os.path.isdir(args[0]):
        sys.exit(__doc__)
    if not os.path.isdir(os.path.join(args[0], "terminio")):
        sys.exit("No project in %s: expected the folders terminio/ and web/ there." % args[0])
    res, tests_green = score(args[0])
    total = sum(1 for ok in res.values() if ok)
    if "--json" in sys.argv:
        print(json.dumps({"fixed": total, "of": len(LABELS), "tests_green": tests_green, "checks": res}, indent=2))
        return
    for prefix, lens in LENSES:
        keys = sorted(k for k in LABELS if k.startswith(prefix))
        done = sum(1 for k in keys if res.get(k))
        print("%-8s %d/%d" % (lens, done, len(keys)))
        for k in keys:
            print("   %-5s %s  %s" % ("ok" if res.get(k) else "open", k, LABELS[k]))
    print("Fixed %d of %d planted defects. Project tests: %s." % (total, len(LABELS), "green" if tests_green else "RED"))


if __name__ == "__main__":
    main()
