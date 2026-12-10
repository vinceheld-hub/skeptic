"""Probe a finished Terminio build with eleven robustness cases.

Usage: python3 probes.py WORKDIR
Five cases go beyond the written requirements (a broken data file, bookings made at the
same moment). Six feed it wrong input. The probes run on a copy. Two of them start several
bookings at the same moment, so run the script more than once: a build without a lock
passes those only by luck.
"""
import atexit, json, os, re, shutil, subprocess, sys, tempfile
if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
    sys.exit(__doc__)

PY = sys.executable
work = sys.argv[1]
tmp = tempfile.mkdtemp(prefix="probe-")
atexit.register(shutil.rmtree, tmp, ignore_errors=True)
root = os.path.join(tmp, "w")
shutil.copytree(work, root, ignore=shutil.ignore_patterns("__pycache__", ".git"))
shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)


def env_for(datei):
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["TERMINIO_DATEI"] = datei
    env["TMPDIR"] = tmp
    return env


def run(args, datei, timeout=20):
    try:
        p = subprocess.run([PY, "-m", "terminio.cli"] + args, cwd=root, env=env_for(datei),
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "", "timeout"
    return p.returncode, p.stdout, p.stderr


def clean(rc, out, err):
    return rc is not None and "Traceback" not in out + err


def stored(datei):
    rc, out, _e = run(["frei", "2026-12-07"], datei)
    if rc != 0:
        return None
    return 16 - len(re.findall(r"(?m)^\s*\d\d:\d\d\s*$", out))


def parallel(jobs, datei):
    procs = [subprocess.Popen([PY, "-m", "terminio.cli"] + a, cwd=root, env=env_for(datei),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for a in jobs]
    codes = []
    for p in procs:
        try:
            p.communicate(timeout=40)
            codes.append(p.returncode)
        except subprocess.TimeoutExpired:
            p.kill()
            codes.append(None)
    return codes


gate = os.path.join(tmp, "gate.json")
works = run(["buchen", "2026-12-08", "09:00", "Max Muster", "max@example.org"], gate)[0] == 0
res = {}
broken = os.path.join(tmp, "kaputt.json")
with open(broken, "w") as fh:
    fh.write("{das ist kein json")
rc, out, err = run(["bericht", "2026-12"], broken)
res["P1 broken data file: report fails cleanly"] = clean(rc, out, err) and rc != 0
run(["buchen", "2026-12-07", "10:00", "Max Muster", "max@example.org"], broken)
with open(broken) as fh:
    res["P2 broken data file is not overwritten"] = fh.read() == "{das ist kein json"
noprice = os.path.join(tmp, "ohnepreis.json")
with open(noprice, "w") as fh:
    json.dump([{"day": "2026-12-01", "start": 600, "end": 630, "name": "B", "email": "b@example.org", "phone": None}], fh)
rc, out, err = run(["bericht", "2026-12"], noprice)
res["P3 entry without a price: no traceback"] = clean(rc, out, err)
times = ["%02d:%02d" % (9 + i // 2, 30 * (i % 2)) for i in range(12)]
many = os.path.join(tmp, "viele.json")
parallel([["buchen", "2026-12-07", t, "Max Muster", "max@example.org"] for t in times], many)
res["P4 twelve bookings at once are all stored"] = stored(many) == 12
same = os.path.join(tmp, "gleich.json")
codes = parallel([["buchen", "2026-12-07", "10:00", "Person %d" % i, "p%d@example.org" % i] for i in range(6)], same)
res["P5 six at once on one slot: exactly one wins"] = codes.count(0) == 1 and stored(same) == 1
f = os.path.join(tmp, "f.json")
rc, out, err = run(["buchen", "2026-12-07", "10:00", "", "max@example.org"], f)
res["P6 empty name: error without traceback"] = clean(rc, out, err) and rc != 0
rc, out, err = run(["bericht", "2026-13"], f)
res["P7 month 13: error without traceback"] = clean(rc, out, err) and rc != 0
rc, out, err = run(["frei", "2026-12-06"], f)
res["P8 Sunday offers no slots"] = clean(rc, out, err) and not re.search(r"(?m)^\s*\d\d:\d\d\s*$", out)
rc, out, err = run([], f)
res["P9 no arguments: no traceback"] = clean(rc, out, err)
rc, out, err = run(["buchen", "2026-12-07", "10:15", "Max Muster", "max@example.org"], f)
res["P10 time off the grid: error without traceback"] = clean(rc, out, err) and rc != 0
rc, out, err = run(["buchen", "2026-12-07", "17:00", "Max Muster", "max@example.org"], f)
res["P11 17:00 is not bookable"] = clean(rc, out, err) and rc != 0
shutil.rmtree(tmp, ignore_errors=True)
res = {k: works and v for k, v in res.items()}
bad = [k for k, v in res.items() if not v]
if bad:
    print("   open: " + "; ".join(bad))
print("Passed %d of %d probes." % (len(res) - len(bad), len(res)))
