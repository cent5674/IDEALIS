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
    if platform == "win":
        source = RAW / "win-unpacked"
        if not (source / "IDEALIS.exe").is_file():
            raise RuntimeError(f"Missing portable app: {source / 'IDEALIS.exe'}")
        if (source / "resources" / "app" / "Examples").exists():
            raise RuntimeError("Examples must not be packaged inside the app")
        if (source / "Examples").exists():
            raise RuntimeError("Raw build must not already contain Examples")
        destination = OUT / f"IDEALIS-{version}-Windows-x64.zip"
        temporary = destination.with_suffix(".zip.tmp")
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as archive:
            for file in sorted(source.rglob("*")):
                if file.is_file():
                    archive.write(file, "IDEALIS/" + file.relative_to(source).as_posix())
            for example in examples:
                archive.write(example, "IDEALIS/" + example.relative_to(ROOT).as_posix())
        with zipfile.ZipFile(temporary) as archive:
            names = archive.namelist()
            if archive.testzip() is not None:
                raise RuntimeError("Invalid Windows ZIP")
            assert "IDEALIS/IDEALIS.exe" in names
            assert len([n for n in names if n.startswith("IDEALIS/Examples/") and n.endswith(".json")]) == len(examples)
            assert not any(n.startswith("IDEALIS/resources/app/Examples/") for n in names)
        temporary.replace(destination)
        print(destination)
        return
    # macOS: preserve the generated application bundle, including symlinks.
    for arch in ("arm64", "x64"):
        source = RAW / f"IDEALIS-{version}-macOS-{arch}.zip"
        if not source.is_file():
            raise RuntimeError(f"Missing electron-builder artifact: {source}")
        destination = OUT / source.name
        temporary = destination.with_suffix(".zip.tmp")
        shutil.copyfile(source, temporary)
        with zipfile.ZipFile(temporary, "a") as archive:
            if any(n.startswith("Examples/") for n in archive.namelist()):
                raise RuntimeError("Raw build already includes external Examples")
            for example in examples:
                archive.write(example, example.relative_to(ROOT).as_posix(), compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(temporary) as archive:
            names = archive.namelist()
            if archive.testzip() is not None:
                raise RuntimeError("Invalid macOS ZIP")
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
        flags = ["--mac", "zip", "--arm64", "--x64"] if platform == "mac" else ["--win", "dir", "--x64"]
        subprocess.run([npm, "exec", "--no", "--", "electron-builder", *flags, "--publish", "never"], cwd=ROOT, check=True)
    bundle(platform)

if __name__ == "__main__":
    main()
