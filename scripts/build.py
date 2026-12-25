"""Build IDEALIS with electron-builder and place JSON examples beside the app."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dist" / "raw"
OUT = ROOT / "dist" / "release"
pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
version = pkg["version"]

def bundle(platform):
    examples = sorted((ROOT / "Examples").rglob("*.json"))
    if not examples:
        raise RuntimeError("Examples folder is empty or missing")
    OUT.mkdir(parents=True, exist_ok=True)
    targets = (
        [f"IDEALIS-{version}-macOS-{a}.zip" for a in ("arm64", "x64")]
        if platform == "mac" else [f"IDEALIS-{version}-Windows-x64.exe"]
    )
    for name in targets:
        source = RAW / name
        if not source.is_file():
            raise RuntimeError(f"Missing electron-builder artifact: {source}")
        destination = OUT / (source.stem + ".zip")
        temporary = destination.with_suffix(".zip.tmp")
        if platform == "mac":
            # Copy the original ZIP without re-encoding app files, symlinks or permissions.
            shutil.copyfile(source, temporary)
            mode = "a"
        else:
            mode = "w"
        with zipfile.ZipFile(temporary, mode) as archive:
            if any(n.startswith("Examples/") for n in archive.namelist()):
                raise RuntimeError("Raw build already includes external Examples")
            if platform == "win":
                archive.write(source, source.name, compress_type=zipfile.ZIP_STORED)
            for example in examples:
                name = example.relative_to(ROOT).as_posix()
                archive.write(example, name, compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(temporary) as archive:
            names = archive.namelist()
            if archive.testzip() is not None:
                raise RuntimeError("Invalid distribution ZIP")
            if any("/Resources/app/Examples/" in n for n in names):
                raise RuntimeError("Examples must not be packaged inside the app")
            assert len([n for n in names if n.startswith("Examples/") and n.endswith(".json")]) == len(examples)
        temporary.replace(destination)
        print(destination)

def main():
    if len(sys.argv) not in (2, 3) or sys.argv[1] not in ("mac", "win") or (len(sys.argv) == 3 and sys.argv[2] != "--bundle-only"):
        raise SystemExit("Usage: python3 scripts/build.py mac|win [--bundle-only]")
    platform = sys.argv[1]
    if len(sys.argv) == 2:
        if platform == "mac" and sys.platform != "darwin":
            raise SystemExit("Build the macOS app on a Mac.")
        npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
        if not npm or not (ROOT / "node_modules" / "electron-builder").is_dir():
            raise SystemExit("Install Node.js and run npm install first.")
        flags = ["--mac", "zip", "--arm64", "--x64"] if platform == "mac" else ["--win", "nsis", "--x64"]
        subprocess.run([npm, "exec", "--no", "--", "electron-builder", *flags, "--publish", "never"], cwd=ROOT, check=True)
    bundle(platform)

if __name__ == "__main__":
    main()
