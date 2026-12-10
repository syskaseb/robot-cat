"""Build the current STL kit from one local commit. Does not invoke a slicer."""
import csv
import hashlib
import io
from pathlib import Path
import posixpath
import sys
import zipfile

from sprawdz_druk import INDEX, git, material


def write_archive(path):
    commit = git("rev-parse", "HEAD").decode().strip()

    def read(name):
        return git("cat-file", "blob", f"{commit}:{name}")

    rows = list(csv.reader(io.StringIO(read(INDEX).decode("utf-8-sig")), delimiter=";"))
    manifest = io.StringIO()
    writer = csv.writer(manifest, delimiter=";", lineterminator="\n")
    writer.writerow(["STL"] + rows[0][1:])
    hashes = {}
    total = 0
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as archive:
        for row in rows[1:]:
            name = posixpath.normpath(posixpath.join(posixpath.dirname(INDEX), row[0]))
            dest = "STL/" + posixpath.basename(name)
            if dest in hashes or not dest.endswith(".stl") or not name.startswith("hardware/"):
                raise ValueError(name)
            data, _ = material(commit, name, row[-1])
            if hashlib.sha256(data).hexdigest() != row[-1]:
                raise ValueError(name)
            hashes[dest] = row[-1]
            total += int(row[1])
            archive.writestr(dest, data)
            writer.writerow([dest] + row[1:])
        if (len(hashes), total) != (61, 81):
            raise ValueError("Check print manifest quantities")
        archive.writestr("DRUK-PRZYMIARKA.csv", manifest.getvalue().encode("utf-8-sig"))
        for name in ("INWENTARYZACJA.csv", "MONTAZ-POLACZENIA.csv"):
            archive.writestr(name, read("hardware/" + name))
        archive.writestr("START.txt", (
            f"Mruczek {commit}\n"
            f"{len(hashes)} STL, {total} sztuk. PETG, pole 256 × 256 × 256 mm.\n"
            "Zacznij od przymiarki bez zasilania. Przeczytaj warunki w DRUK-PRZYMIARKA.csv.\n"
            "Sprawdź rzeczywiste wtyki, pakiet, cztery oprawy MTA, S0 i ruch głowy.\n"
            "Przed drukiem sprawdź orientację, podpory i brim w swoim slicerze.\n"
            "Instrukcja montażu i pomiarów dla tej samej wersji w repozytorium\n"
            f"https://github.com/syskaseb/robot-cat/blob/{commit}/hardware/README.md\n"
        ).encode("utf-8-sig"))
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(hashes) + 4:
            raise ValueError("ZIP verification failed")
        for name, digest in hashes.items():
            if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError(name)
    print(f"{commit[:12]}: {len(hashes)} STL / {total} pcs, CRC + SHA-256 OK")


def build(path):
    # A missing local Git/LFS blob must not leave a partial kit at the target.
    from tempfile import TemporaryDirectory
    import os

    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / "kit.zip"
        write_archive(staged)
        if os.name == "nt":
            staged.rename(path)
        else:
            os.link(staged, path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python pakuj_druk.py NEW_FILE.zip")
    build(Path(sys.argv[1]))
