#!/usr/bin/env python3
"""Safe ransomware *behaviour* simulator for detection testing.

Safety by design:
  * fixed sandbox folder (no path argument)
  * touches only dummy files it created itself (tracked in a manifest)
  * base64 encoding, not encryption; fully reversible with `restore`
  * no networking, persistence, privilege or process tampering
"""
import argparse, base64, json, os, sys, time
from pathlib import Path

SANDBOX = Path(r"C:\ransim_sandbox") if os.name == "nt" else Path.home() / "ransim_sandbox"
MARKER, MANIFEST = ".ransim_marker", ".manifest.json"
EXT = ".locked_sim"
NOTE = "README_RANSOM_SIMULATION.txt"
MAX_FILES = 500


def setup(box: Path, count: int = 100) -> int:
    if not 1 <= count <= MAX_FILES:
        raise SystemExit(f"--count must be 1..{MAX_FILES}")
    if box.is_symlink() or (box.exists() and any(box.iterdir()) and not (box / MARKER).is_file()):
        raise SystemExit(f"Refusing: {box} exists and is not a ransim sandbox")
    box.mkdir(parents=True, exist_ok=True)
    (box / MARKER).write_text("ransim sandbox\n")
    if (box / MANIFEST).exists():
        restore(box)
    names = [f"invoice_{i:03d}.txt" for i in range(1, count + 1)]
    for name in names:
        (box / name).write_text(f"DUMMY DATA - {name}\n" * 20)
    (box / MANIFEST).write_text(json.dumps(names))
    return count


def _names(box: Path) -> list:
    if box.is_symlink() or not (box / MARKER).is_file() or not (box / MANIFEST).is_file():
        raise SystemExit("No sandbox found. Run `setup` first.")
    names = json.loads((box / MANIFEST).read_text())
    if any(Path(n).name != n or not n.startswith("invoice_") for n in names):
        raise SystemExit("Refusing: manifest was modified")
    return names


def _swap(src: Path, dst: Path, transform) -> bool:
    if src.is_symlink() or not src.is_file() or dst.exists():
        return False
    # Write new + delete old (not os.rename) so Sysmon logs a FileCreate event.
    dst.write_bytes(transform(src.read_bytes()))
    src.unlink()
    return True


def attack(box: Path, delay: float = 0.1) -> int:
    changed = 0
    for name in _names(box):
        if _swap(box / name, box / (name + EXT), base64.b64encode):
            changed += 1
            time.sleep(delay)
    (box / NOTE).write_text("SIMULATION ONLY. Run `ransim.py restore` to undo.\n")
    return changed


def restore(box: Path) -> int:
    restored = sum(_swap(box / (n + EXT), box / n, base64.b64decode) for n in _names(box))
    (box / NOTE).unlink(missing_ok=True)
    return restored


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Safe ransomware behaviour simulator")
    p.add_argument("command", choices=["setup", "attack", "restore"])
    p.add_argument("--count", type=int, default=100)
    p.add_argument("--delay", type=float, default=0.1, help="seconds between files")
    a = p.parse_args(argv)
    if a.command == "setup":
        n = setup(SANDBOX, a.count)
    elif a.command == "attack":
        n = attack(SANDBOX, max(a.delay, 0))
    else:
        n = restore(SANDBOX)
    print(f"[{time.strftime('%H:%M:%S')}] {a.command}: {n} files in {SANDBOX}")


if __name__ == "__main__":
    sys.exit(main())
