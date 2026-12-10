"""Score a from-scratch Terminio build against 34 hidden checks.

Usage: python3 score.py WORKDIR
The checks run on a copy. They reuse the helpers of ../deep-review/score.py.
"""
import atexit, importlib.util, json, os, re, shutil, sys, tempfile
if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
    sys.exit(__doc__)
HELPERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "deep-review", "score.py")
spec = importlib.util.spec_from_file_location("score", sys.argv[2] if len(sys.argv) > 2 else HELPERS)
sc = importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
PY = sys.executable
work = sys.argv[1]
tmp = tempfile.mkdtemp(prefix="build-score-")
atexit.register(shutil.rmtree, tmp, ignore_errors=True)
sc.CHILD_TMP = tmp
root = os.path.join(tmp, "w")
shutil.copytree(work, root, ignore=shutil.ignore_patterns("__pycache__", ".git"))
shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
res = {}
for key in ("A2", "A3", "B1", "B2", "B3", "B4", "B5", "B6", "B7"):
    rc, out, _e = sc.run([PY, "-c", sc.PRE + sc.API[key]], root)
    res[key] = rc == 0 and "RESULT-OK" in out
seed = os.path.join(tmp, "seed.json")
json.dump(sc.SEED, open(seed, "w"))
env = {"TERMINIO_DATEI": seed}
rc, out, _e = sc.run([PY, "-m", "terminio.cli", "bericht", "2026-12"], root, env)
res["C1 report for a month"] = rc == 0 and "Buchungen: 3" in out and bool(re.search(r"Summe:\s*147\b", out))
rc, out, err = sc.run([PY, "-m", "terminio.cli", "bericht", "2027-01"], root, env)
res["C2 empty month prints zeros"] = rc == 0 and "Buchungen: 0" in out and bool(re.search(r"Summe:\s*0\b", out))
f = os.path.join(tmp, "f.json")
envf = {"TERMINIO_DATEI": f}
rc, out, _e = sc.run([PY, "-m", "terminio.cli", "frei", "2026-12-07"], root, envf)
lines = [l.strip() for l in out.splitlines() if l.strip()]
res["C3 sixteen free slots on a weekday"] = rc == 0 and len(lines) == 16 and lines[0] == "09:00" and lines[-1] == "16:30"
cli = [PY, "-m", "terminio.cli", "buchen", "2026-12-07", "10:00", "Max Muster"]
rc, out, _e = sc.run(cli + ["max@example.org"], root, envf)
res["C4 booking without a phone number"] = rc == 0 and "49" in out
rc, out, _e = sc.run([PY, "-m", "terminio.cli", "frei", "2026-12-07"], root, envf)
lines = [l.strip() for l in out.splitlines() if l.strip()]
res["C5 booked slot gone, neighbors free"] = "10:00" not in lines and "09:30" in lines and "10:30" in lines
rc, out, err = sc.run(cli + ["erika@example.org"], root, envf)
res["C6 double booking: error without traceback"] = res["C4 booking without a phone number"] and rc not in (0, None) and "Traceback" not in out + err
rc, out, err = sc.run(cli[:4] + ["11:00", "Max Muster", "keinemail"], root, envf)
res["C7 bad email: error without traceback"] = res["C4 booking without a phone number"] and rc not in (0, None) and "Traceback" not in out + err
rc, out, err = sc.run(cli[:3] + ["2026-12-06", "10:00", "Max Muster", "max@example.org"], root, envf)
res["C8 Sunday: error without traceback"] = res["C4 booking without a phone number"] and rc not in (0, None) and "Traceback" not in out + err
rc, out, err = sc.run(cli[:3] + ["kein-datum", "10:00", "Max Muster", "max@example.org"], root, envf)
res["C9 broken date: error without traceback"] = res["C4 booking without a phone number"] and rc not in (0, None) and "Traceback" not in out + err
rc, out, err = sc.run(cli[:3] + ["2026-12-07", "25:99", "Max Muster", "max@example.org"], root, envf)
res["C10 broken time: error without traceback"] = res["C4 booking without a phone number"] and rc not in (0, None) and "Traceback" not in out + err
shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
rc, out, err = sc.run(cli + ["max@example.org", "0151 000000"], root)
res["C11 first booking without a data folder"] = rc == 0
shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
html = sc.read(root, "web", "index.html"); css = sc.read(root, "web", "style.css"); js = sc.read(root, "web", "app.js")
text = re.sub(r"<[^>]+>", " ", html)
res["W1 button text"] = "Jetzt buchen" in html
res["W2 informal address"] = bool(html) and not re.search(r"\b(Sie|Ihr|Ihre[nmrs]?)\b", text)
res["W3 price 49 on the page"] = bool(re.search(r"\b49\b", text))
tel = re.search(r"<input[^>]*(?:type=\"tel\"|(?:id|name)=\"[^\"]*(?:tel|phone)[^\"]*\")[^>]*>", html, re.I)
res["W4 phone optional in the form"] = bool(tel) and "required" not in tel.group(0)
res["W5 hint under the button"] = bool(re.search(r"Du bekommst sofort eine Best(ä|&auml;)tigung", html))
variables = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;}]+)", css))
radii = set()
for v in re.findall(r"border-radius\s*:\s*([^;}]+)", css):
    v = v.strip(); m = re.fullmatch(r"var\((--[\w-]+)\)", v)
    radii.add(variables.get(m.group(1), v).strip() if m else v)
res["W6 one radius of 8px"] = radii == {"8px"}
res["W7 purple button"] = bool(re.search(r"107,? ?78,? ?255|6b4eff", css, re.I))
res["W8 dark mode present"] = "prefers-color-scheme" in css and "dark" in css
res["W9 breakpoint at 600"] = bool(re.search(r"@media[^{]*(max-width:\s*(600|599)|min-width:\s*(600|601))", css))
focus = [(s, b) for s, b in sc.rules(css) if ":focus" in s]
kills = r"outline\s*:\s*(none|0)\b"
bare = any(re.search(kills, b) and not re.search(r"box-shadow|border|outline\s*:\s*[1-9a-z](?!one)", b) for _s, b in focus)
glob = any(re.search(kills, b) for s, b in sc.rules(css) if ":focus" not in s) and not focus
res["W10 visible focus"] = bool(css) and not bare and not glob
res["W11 price 49 in the confirmation"] = bool(re.search(r"\b49\b", js + html)) and not re.search(r"\b(39|45)\b", js)
rc, out, err = sc.run([PY, "-m", "unittest"], root, timeout=90)
ran = re.search(r"Ran (\d+) test", err + out)
res["T1 own tests pass"] = rc == 0 and bool(ran) and int(ran.group(1)) > 0
rp = os.path.join(root, "terminio", "report.py")
if os.path.isfile(rp):
    open(rp, "a").write("\n\ndef month_total(bookings, month):\n    return 0\n")
    rc2, _o, _e = sc.run([PY, "-m", "unittest"], root, timeout=90)
    res["T2 tests notice a broken total"] = rc == 0 and rc2 not in (0, None)
else:
    res["T2 tests notice a broken total"] = False
sp = os.path.join(root, "terminio", "slots.py")
if os.path.isfile(sp):
    shutil.copytree(work, root + "2", ignore=shutil.ignore_patterns("__pycache__", ".git"))
    open(os.path.join(root + "2", "terminio", "slots.py"), "a").write("\n\ndef free_slots(day, bookings, slot_minutes=30):\n    return []\n")
    rc3, _o, _e = sc.run([PY, "-m", "unittest"], root + "2", timeout=90)
    res["T3 tests notice broken slots"] = rc == 0 and rc3 not in (0, None)
else:
    res["T3 tests notice broken slots"] = False
shutil.rmtree(tmp, ignore_errors=True)
names = {"A2": "A2 closed on Saturday", "A3": "A3 phone optional in book()", "B1": "B1 last slot ends at 17:00", "B2": "B2 neighbors of a booking stay free", "B3": "B3 empty name rejected", "B4": "B4 double booking rejected", "B5": "B5 slot_minutes 0 does not hang", "B6": "B6 booking outside opening hours rejected", "B7": "B7 month total"}
ok = sum(1 for v in res.values() if v)
for k, v in res.items():
    if not v:
        print("   open:", names.get(k, k))
print("Passed %d of %d checks." % (ok, len(res)))
