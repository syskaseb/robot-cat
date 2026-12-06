"""Verify the current fitting kit from local Git objects, without a CAD checkout."""
import csv
import hashlib
import io
import posixpath
import re
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX = "hardware/glowa-od-nowa/DRUK-PRZYMIARKA.csv"


def git(*args):
    return subprocess.check_output(["git", "--no-lazy-fetch", *args], cwd=ROOT)


def material(commit, path, expected):
    data = git("cat-file", "blob", f"{commit}:{path}")
    if not data.startswith(b"version https://git-lfs.github.com/spec/"):
        return data, "Git"

    oid = re.search(rb"^oid sha256:([0-9a-f]{64})$", data, re.MULTILINE)
    size = re.search(rb"^size (\d+)$", data, re.MULTILINE)
    if not oid or not size or oid[1].decode() != expected:
        raise ValueError(f"{path}: błędny wskaźnik LFS lub inny SHA w CSV")
    lines = git("lfs", "env").decode().splitlines()
    media = Path(next(line.removeprefix("LocalMediaDir=") for line in lines
                      if line.startswith("LocalMediaDir=")))
    cache = media / expected[:2] / expected[2:4] / expected
    for candidate in (cache, ROOT / path):
        if candidate.is_file() and candidate.stat().st_size == int(size[1]):
            actual = candidate.read_bytes()
            if hashlib.sha256(actual).hexdigest() == expected:
                return actual, "LFS"
    raise ValueError(f"{path}: brak lokalnej treści zgodnej ze wskaźnikiem LFS")


def verify():
    commit = git("rev-parse", "HEAD").decode().strip()
    manifest = git("cat-file", "blob", f"{commit}:{INDEX}").decode("utf-8-sig")
    rows = csv.DictReader(io.StringIO(manifest), delimiter=";")
    paths = set()
    parts = lfs = 0
    for row in rows:
        name = row["STL (względem katalogu glowa-od-nowa)"]
        path = posixpath.normpath(posixpath.join(posixpath.dirname(INDEX), name))
        qty = int(row["szt."])
        if not path.startswith("hardware/") or not path.endswith(".stl") or path in paths or qty < 1:
            raise ValueError(f"Błędna ścieżka, powtórzenie lub ilość: {name}")
        expected = row["SHA-256"]
        data, source = material(commit, path, expected)
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"{path}: SHA-256 różny od CSV")
        count = struct.unpack_from("<I", data, 80)[0] if len(data) >= 84 else 0
        if not count or len(data) != 84 + 50 * count:
            raise ValueError(f"{path}: niepełny binarny STL")
        paths.add(path)
        parts += qty
        lfs += source == "LFS"
    if (len(paths), parts) != (61, 81):
        raise ValueError(f"Spis obejmuje {len(paths)} STL i {parts} szt., oczekiwano 61 i 81")
    print(f"{commit[:12]}: {len(paths)} STL / {parts} szt.; SHA-256 OK; Git {len(paths)-lfs}, LFS {lfs}")


if __name__ == "__main__":
    try:
        verify()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
