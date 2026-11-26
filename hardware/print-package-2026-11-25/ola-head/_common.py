"""Pinned model inputs without loading either geometry engine."""
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir

HERE=Path(__file__).resolve().parent
W=Path(gettempdir())/"robot-cat-ola-head"
F=HERE.parent/"s0-keyless/mounted/whole-cat25-s0-mounted.FCStd"
PIN="4d6055c15a85bcb78fdad51276cf4aec04fba1c269b3a499b05f2e881ae0794e"

def filesystem_sha(path):
    return sha256(path.read_bytes()).hexdigest()
