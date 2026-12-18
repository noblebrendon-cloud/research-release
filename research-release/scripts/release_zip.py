#!/usr/bin/env python3
"""Review a file inventory, freeze an approved small ZIP, or compare existing files.

Python 3.10+. No network, credential access, extraction, program execution or publishing.
Pack only from a private, static staging tree. Peak pack memory includes the largest file.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import unicodedata
import zipfile


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def path_key(name):
    # Refuse ambiguous names across common archive viewers and Windows extraction.
    blocked = {".git", ".hg", ".svn", ".env", ".ssh", "__pycache__", ".venv",
               ".aws", ".gnupg", ".npmrc", ".pypirc", ".netrc", "id_rsa", "id_ed25519"}
    key = []
    for part in name.split("/"):
        folded = unicodedata.normalize("NFC", part).casefold()
        if (not part or part.endswith((".", " ")) or folded in blocked
                or folded.startswith(".env.") or folded.endswith((".key", ".p12", ".pfx", ".pem"))
                or re.search(r'[\x00-\x1f\x7f<>:"\\|?*]', part)
                or re.fullmatch(r"(con|aux|prn|nul|com[1-9]|lpt[1-9])", folded.split(".")[0])):
            raise ValueError("Review blocked or ambiguous path " + repr(name))
        key.append(folded)
    return tuple(key)


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Use a plain staging directory")
    rows, seen = [], set()
    def visit(directory):
        for p in sorted(directory.iterdir(), key=lambda child: child.name):
            rel = p.relative_to(root).as_posix()
            key = path_key(rel)
            if key in seen:
                raise ValueError("Colliding names at " + rel)
            seen.add(key)
            info = p.lstat()
            if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError("Reparse point " + rel)
            if stat.S_ISDIR(info.st_mode):
                visit(p)
            elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                rows.append({"path": rel, "bytes": info.st_size, "sha256": digest(p)})
            else:
                raise ValueError("Linked or special entry " + rel)
    visit(root)
    if not rows:
        raise ValueError("No regular files in staging")
    return {"format": "release-files-v1", "files": rows}


def pack(a):
    root, output = a.stage, a.output
    if output.suffix != ".zip" or output.resolve().is_relative_to(root.resolve()):
        raise ValueError("Choose an external output ending in .zip")
    path_key(output.name)
    path_key(output.stem)  # The stem itself becomes the ZIP's top-level directory.
    if output.exists() or output.is_symlink():
        raise FileExistsError("Refusing to replace an existing output")
    date = datetime.date.fromisoformat(a.date)
    if not 1980 <= date.year <= 2107:
        raise ValueError("Date outside ZIP range")
    items = inventory(root)
    if items != json.loads(a.inventory.read_text(encoding="utf-8-sig")):
        raise ValueError("Staging differs from reviewed inventory. Review the changes.")
    stamp = (date.year, date.month, date.day, 0, 0, 0)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        candidate = Path(tmp) / "candidate.zip"
        with zipfile.ZipFile(candidate, "x") as z:
            for row in items["files"]:
                p = root / row["path"]
                if p.is_symlink() or not p.is_file():
                    raise ValueError("Entry changed during packaging")
                data = p.read_bytes()
                if hashlib.sha256(data).hexdigest() != row["sha256"]:
                    raise ValueError("File changed during packaging")
                meta = zipfile.ZipInfo(output.stem + "/" + row["path"], stamp)
                meta.create_system = 3
                meta.external_attr = 0o100644 << 16
                z.writestr(meta, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        with zipfile.ZipFile(candidate) as z:
            if z.testzip() is not None:
                raise ValueError("Archive CRC failure")
        if inventory(root) != items:
            raise ValueError("Staging changed before completion")
        sha = digest(candidate)
        # Exclusive creation preserves an earlier release even on a concurrent run.
        with output.open("xb") as dest, candidate.open("rb") as src:
            shutil.copyfileobj(src, dest)
        if digest(output) != sha:
            raise ValueError("Output copy failed verification")
    return {"name": output.name, "bytes": output.stat().st_size,
            "sha256": sha, "files": len(items["files"])}


def compare(a):
    expected = a.sha256.lower()
    if not re.fullmatch("[0-9a-f]{64}", expected):
        raise ValueError("Supply an independent 64-character SHA-256 value")
    rows, paths = [], set()
    for p in a.files:
        if p.is_symlink() or not p.is_file():
            raise ValueError("Expected a regular file " + repr(p.name))
        info = p.stat()
        key = (info.st_dev, info.st_ino)
        if key in paths:
            raise ValueError("The same file was supplied twice")
        paths.add(key)
        sha = digest(p)
        rows.append({"name": p.name, "bytes": info.st_size, "sha256": sha,
                     "match": sha == expected})
    return {"expected_sha256": expected, "copies_in_argument_order": rows,
            "all_match": all(row["match"] for row in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("inventory").add_argument("stage", type=Path)
    cmd = commands.add_parser("pack")
    cmd.add_argument("stage", type=Path)
    cmd.add_argument("output", type=Path)
    cmd.add_argument("--inventory", type=Path, required=True)
    cmd.add_argument("--date", required=True, help="First release date in YYYY-MM-DD")
    cmd = commands.add_parser("compare")
    cmd.add_argument("sha256")
    cmd.add_argument("files", nargs="+", type=Path)
    a = parser.parse_args()
    try:
        if a.action == "inventory":
            result = inventory(a.stage)
        elif a.action == "pack":
            result = pack(a)
        else:
            result = compare(a)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result.get("all_match", True) else 1
    except (OSError, ValueError, zipfile.BadZipFile, zipfile.LargeZipFile, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
