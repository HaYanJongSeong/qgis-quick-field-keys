"""Verify a QGIS release zip against its recorded manifest.

    python -B tools/verify_release.py release/2.0.0.json path/to/quick_field_keys_2.0.0.zip
    python -B tools/verify_release.py release/2.0.0.json --build   # build then check

The record holds the published archive's SHA-256 and, for every entry, its exact SHA-256 and
its LF-normalized SHA-256. Line endings inside a published zip are fixed and may differ from a
checkout, so `--build` compares normalized content and reports entry-level line-ending
differences as notes rather than failures.

Exit status is 0 only when the archive matches the record.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalized(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def compare(record: dict, archive: Path, strict_asset: bool) -> list[str]:
    problems: list[str] = []
    data = archive.read_bytes()
    expected = record["asset"]
    print(f"asset bytes    {len(data)} (record {expected['bytes']})")
    print(f"asset sha256   {sha256(data)}")
    if len(data) != expected["bytes"]:
        message = f"archive is {len(data)} bytes, record says {expected['bytes']}"
        if strict_asset:
            problems.append(message)
        else:
            print(f"note: {message} (expected for a rebuild)")
    if sha256(data) != expected["sha256"]:
        message = "archive SHA-256 differs from the record"
        if strict_asset:
            problems.append(message)
        else:
            print(f"note: {message} (expected for a rebuild)")
    try:
        with zipfile.ZipFile(archive) as zipped:
            if zipped.testzip() is not None:
                problems.append("archive failed its CRC check")
            names = zipped.namelist()
            entries = {name: zipped.read(name) for name in names}
    except zipfile.BadZipFile as error:
        return [f"cannot read the archive: {error}"]
    recorded = record["entries"]
    if names != [entry["name"] for entry in recorded]:
        problems.append("entry list differs from the record")
    for entry in recorded:
        name = entry["name"]
        if name not in entries:
            problems.append(f"entry missing: {name}")
            continue
        body = entries[name]
        if entry["line_endings"] == "binary":
            if sha256(body) != entry["sha256"]:
                problems.append(f"entry bytes differ: {name}")
            continue
        if sha256(body) == entry["sha256"]:
            continue
        if sha256(normalized(body)) == entry["sha256_lf"]:
            print(f"note: {name} differs only in line endings")
            continue
        problems.append(f"entry content differs: {name}")
    print(f"entries checked {len(recorded)}")
    return problems


def main(argv: list[str]) -> int:
    args = argv[1:]
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    record_path = Path(args.pop(0))
    build = "--build" in args
    if build:
        args.remove("--build")
    if not record_path.is_file():
        print(f"record not found: {record_path}", file=sys.stderr)
        return 2
    record = json.loads(record_path.read_text(encoding="utf-8"))
    print(f"version        {record['version']}")
    print(f"release        {record['release']}")
    print(f"commit         {record['commit']}")
    if build:
        if args:
            print("--build takes no archive path", file=sys.stderr)
            return 2
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix="qfk-build-") as temporary:
            out = Path(temporary)
            result = subprocess.run(
                [sys.executable, "-B", str(root / "build_release.py"), str(out)],
                cwd=root, capture_output=True, text=True, encoding="utf-8", check=False,
            )
            if result.returncode != 0:
                print(result.stdout, result.stderr, file=sys.stderr)
                return 1
            archive = next(iter(sorted(out.glob("*.zip"))), None)
            if archive is None:
                print("build produced no release archive", file=sys.stderr)
                return 1
            print(f"built          {archive.name}")
            problems = compare(record, archive, strict_asset=False)
    else:
        if not args:
            print("give the archive to verify, or --build", file=sys.stderr)
            return 2
        problems = compare(record, Path(args.pop(0)), strict_asset=True)
    for problem in problems:
        print(f"PROBLEM: {problem}")
    print("RESULT", "FAIL" if problems else "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
