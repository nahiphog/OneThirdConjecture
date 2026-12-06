"""Check that monitor.py really detects changes: doctor the stored state so it looks older, run in dry-run mode,
and require the expected messages. The real state file is restored afterwards, whatever happens."""
import json
import pathlib
import shutil
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
state = root / "monitor_state.json"
backup = root / "monitor_state.json.bak"
shutil.copy(state, backup)
try:
    s = json.loads(state.read_text())
    s["watched"]["2609.30888"]["version"] = 1          # pretend we last saw v1: expect "new version v1 -> v2"
    s["watched"]["2410.12494"]["journal_ref"] = ""     # pretend no journal reference yet
    key = next(iter(s["citing"]["BFT1995"]))
    del s["citing"]["BFT1995"][key]                    # pretend one citing work is new
    first_q = next(iter(s["search_seen"]))
    s["search_seen"][first_q] = s["search_seen"][first_q][1:]  # pretend one arXiv hit is new
    state.write_text(json.dumps(s))
    out = subprocess.run([sys.executable, str(root / "tools" / "monitor.py"), "--dry-run"], capture_output=True,
                         text=True, encoding="utf-8").stdout
    print(out)
    expected = ["new version v1 -> v2: 2609.30888", "journal reference now given: 2410.12494", "new work citing BFT1995",
                "new arXiv paper"]
    missing = [e for e in expected if e not in out]
    print("MISSING:", missing if missing else "none")
    ok = not missing
finally:
    shutil.move(str(backup), str(state))
print("state restored; test", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
