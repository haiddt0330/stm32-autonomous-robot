#!/usr/bin/env python3
"""Create a source-only ZIP for GitHub, without Git history, device logs or caches."""

import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "stm32-autonomous-robot"
DIRECTORIES = {"src", "include", "test", "tools", "docs", ".github"}
ROOT_FILES = {
    "README.md", "THIRD_PARTY_NOTICES.md", "platformio.ini", ".gitignore", ".editorconfig",
    "requirements-build.txt", "requirements-analysis.txt", "v5_five_pairs.svg",
    "1_NAP_CODE_XE.bat", "2_MO_WEB_DIEU_KHIEN.bat", "MO_WEB_MAC.command",
    "HUONG_DAN_NHANH.txt", "LICH_SU_CHAY.md", "TODO.md", "VERIFICATION.md",
    "AGENTS.md", "CLAUDE.md",
}
EDITOR_FILES = {"tasks.json", "extensions.json", "settings.json"}
SOURCE_EXTENSIONS = {".h", ".cpp", ".py", ".js", ".html", ".css", ".md", ".txt", ".ini", ".json", ".yml", ".yaml", ".svg"}


def source_files():
    candidates = [ROOT / name for name in ROOT_FILES]
    candidates += [ROOT / ".vscode" / name for name in EDITOR_FILES]
    for directory in sorted(DIRECTORIES):
        candidates.extend((ROOT / directory).rglob("*"))
    for path in sorted(candidates):
        relative = path.relative_to(ROOT)
        if not path.is_file() or path.is_symlink() or "__pycache__" in relative.parts:
            continue
        if len(relative.parts) == 1 and path.name in ROOT_FILES:
            yield path, relative
        elif relative.parts[0] in DIRECTORIES and path.suffix in SOURCE_EXTENSIONS:
            yield path, relative
        elif relative.parts[0] == ".vscode" and path.name in EDITOR_FILES:
            yield path, relative


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / f"{NAME}.zip")
    args = parser.parse_args()
    files = list(source_files())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, relative in files:
            archive.write(path, f"{NAME}/{relative.as_posix()}")
    print(f"{args.output}: {len(files)} source files, {args.output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
