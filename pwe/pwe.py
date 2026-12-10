#!/usr/bin/env python3
"""PWE Search Confident launcher.

One front door for four separate open-source OSINT tools. It does not bundle
or modify any of them; it only finds them on your PC and runs them.

  username  -> Sherlock      (MIT, ships in this repo)
  email     -> holehe        (GPL-3.0, pip install holehe)
  phone     -> PhoneInfoga   (GPL-3.0, separate download)
  spiderfoot-> SpiderFoot    (MIT, git clone; web UI for names, emails, domains...)

Use only on people and accounts you are allowed to investigate.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# pythonw.exe has no console; use the python.exe next to it for child processes.
PY = sys.executable
if PY.lower().endswith("pythonw.exe") and Path(PY[:-5] + ".exe").exists():
    PY = PY[:-5] + ".exe"
TOOLS = HERE / "tools"  # git-ignored; optional home for PhoneInfoga / SpiderFoot


def run(cmd):
    print("[pwe] " + " ".join(str(c) for c in cmd), flush=True)
    try:
        return subprocess.call([str(c) for c in cmd])
    except FileNotFoundError as e:
        print(f"[pwe] could not start: {e}")
        return 127


def module_present(name):
    return subprocess.call(
        [PY, "-c", f"import importlib.util,sys;sys.exit(0 if importlib.util.find_spec('{name}') else 1)"]
    ) == 0


def find_holehe():
    exe = shutil.which("holehe")
    if exe:
        return [exe]
    if module_present("holehe"):
        return [PY, "-c", "from holehe.core import main; main()"]
    return None


def find_phoneinfoga():
    cands = [os.environ.get("PHONEINFOGA"), shutil.which("phoneinfoga"),
             TOOLS / "phoneinfoga.exe", TOOLS / "phoneinfoga"]
    for c in cands:
        if c and Path(str(c)).exists():
            return [str(c)]
    return None


def find_spiderfoot():
    for d in (os.environ.get("SPIDERFOOT_DIR"), TOOLS / "spiderfoot"):
        if d and (Path(d) / "sf.py").exists():
            return Path(d)
    return None


def missing(tool, how):
    print(f"[pwe] {tool} is not installed.\n{how}\nSee pwe/README.md, or run: pwe doctor")
    return 2


def doctor():
    rows = [
        ("sherlock", module_present("sherlock_project"), "py -3.12 -m pip install ."),
        ("holehe", find_holehe() is not None, "py -3.12 -m pip install holehe"),
        ("phoneinfoga", find_phoneinfoga() is not None, "download the Windows zip from github.com/sundowndev/phoneinfoga/releases into pwe\\tools"),
        ("spiderfoot", find_spiderfoot() is not None, "git clone https://github.com/smicallef/spiderfoot pwe\\tools\\spiderfoot, then pip install -r its requirements.txt"),
    ]
    for name, ok, fix in rows:
        print(f"{'OK     ' if ok else 'MISSING'} {name}" + ("" if ok else f"  -> {fix}"))
    return 0 if all(r[1] for r in rows) else 1


USAGE = """PWE Search Confident
  pwe username <name> [sherlock options]   find accounts by username (Sherlock)
  pwe email <address>                      which sites an email is registered on (holehe)
  pwe phone <+15551234567>                 phone number info (PhoneInfoga)
  pwe spiderfoot [host:port]               start the SpiderFoot web UI (default 127.0.0.1:5001)
  pwe doctor                               show which tools are installed
Names: use the SpiderFoot web UI, or `pwe username` for handles.
Only investigate people and accounts you are allowed to."""


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(USAGE)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "doctor":
        return doctor()
    if cmd == "username":
        if not rest:
            return print(USAGE) or 2
        if not module_present("sherlock_project"):
            return missing("Sherlock", "From the repo folder: py -3.12 -m pip install .")
        return run([PY, "-m", "sherlock_project", *rest])
    if cmd == "email":
        if not rest:
            return print(USAGE) or 2
        h = find_holehe()
        if not h:
            return missing("holehe", "py -3.12 -m pip install holehe")
        return run([*h, *rest])
    if cmd == "phone":
        if not rest:
            return print(USAGE) or 2
        p = find_phoneinfoga()
        if not p:
            return missing("PhoneInfoga", "Download the Windows release into pwe\\tools (or set PHONEINFOGA to its path).")
        return run([*p, "scan", "-n", rest[0]])
    if cmd == "spiderfoot":
        d = find_spiderfoot()
        if not d:
            return missing("SpiderFoot", "git clone https://github.com/smicallef/spiderfoot pwe\\tools\\spiderfoot")
        listen = rest[0] if rest else "127.0.0.1:5001"
        print(f"[pwe] open http://{listen} in your browser")
        return run([PY, d / "sf.py", "-l", listen])
    print(USAGE)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
