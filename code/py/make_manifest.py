"""Write data/MANIFEST.md: environment, build flags, source hashes and a SHA-256 for every result file.

usage: python make_manifest.py
Re-run after any new result is produced. The manifest is regenerated from scratch each time.
"""
import datetime
import hashlib
import pathlib
import platform
import subprocess

root = pathlib.Path(__file__).resolve().parent.parent.parent
code = root / "code"
data = root / "data"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def first_line(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return (r.stdout or r.stderr).splitlines()[0]
    except Exception as e:  # noqa: BLE001
        return f"unavailable ({e})"


L = ["# Manifest", "", f"Generated {datetime.datetime.now():%Y-%m-%d %H:%M} by `code/py/make_manifest.py`.", ""]
L += ["## Environment", "",
      f"- OS: {platform.platform()}",
      f"- CPU cores: {__import__('os').cpu_count()}",
      f"- Python: {platform.python_version()}",
      f"- C/C++ compiler: {first_line(['g++', '--version'])}",
      "- C++ flags: `-O2 -std=c++17 -Wall -Wextra` (see `code/build.ps1`)",
      "- Arithmetic: unsigned 128-bit integers, exact; guarded to n <= 34 (34! < 2^128)", ""]
L += ["## Third-party code", "",
      "- nauty 2.9.3 (Apache-2.0, McKay and Piperno; `genposetg.c` by Brinkmann), used only to generate posets",
      f"- archive SHA-256: `{sha(code / 'third_party' / 'nauty2_9_3.tar.gz') if (code / 'third_party' / 'nauty2_9_3.tar.gz').exists() else 'missing'}`",
      "- Built with MinGW gcc by `code/build_genposetg.ps1`. nauty's shipped headers carry Linux feature switches;",
      "  the script copies the source and switches off the POSIX-only ones (file locking, pipes, fork, signals) in",
      "  the copy. The downloaded original is untouched. Verified: counts of posets for n = 1..11 equal OEIS A000112.", ""]
L += ["## Source files", "", "| file | SHA-256 |", "|---|---|"]
for p in sorted((code / "cpp").glob("*")) + sorted((code / "tests").glob("*.py")) + sorted((code / "py").glob("*.py")):
    L.append(f"| `{p.relative_to(root)}` | `{sha(p)}` |")
L += ["", "## Result files", "", "| file | bytes | SHA-256 |", "|---|---|---|"]
files = [p for p in sorted(data.rglob("*")) if p.is_file() and p.name != "MANIFEST.md" and not p.name.endswith((".log", ".err"))]
files += [p for p in sorted((root / "raw").glob("*output*.txt"))]
for p in files:
    L.append(f"| `{p.relative_to(root)}` | {p.stat().st_size} | `{sha(p)}` |")
(data / "MANIFEST.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"wrote {data / 'MANIFEST.md'} ({len(files)} result files)")
