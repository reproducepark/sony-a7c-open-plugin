"""Reproduce the tested one-file ZIP in a local staging directory."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
MODULE = "PlaybackAF.mod"
ENTRY = "mods/" + MODULE
ARCHIVE = "PlaybackAF-ILCE7C-FW200.zip"


def ensure(ok, reason):
    if not ok:
        raise ValueError(reason)


def package(out):
    source = (ROOT / MODULE).read_bytes()
    digest = sha256(source).hexdigest()
    manifest = json.loads((BUILD / "manifest.json").read_text())
    ensure(manifest == json.loads((ROOT / "tests/manifest.json").read_text()),
           "Rebuild differs from the tested release")
    ensure(source == (BUILD / MODULE).read_bytes() and digest == manifest["sha256"],
           "Module and build do not match")
    ensure(manifest["hooks"] == 0 and not manifest["auto_on"], "Unexpected module options")
    out.mkdir(exist_ok=True, parents=True)
    dest = out / ARCHIVE
    with ZipFile(dest, "w") as release:
        member = ZipInfo(ENTRY, (2026, 12, 27, 0, 0, 0))
        member.compress_type = ZIP_STORED
        member.external_attr = 0o100644 << 16
        member.create_system = 3
        release.writestr(member, source)
    with ZipFile(dest) as z:
        ensure(z.namelist() == [ENTRY] and not z.testzip() and z.read(ENTRY) == source,
               "Unexpected SD archive content")
    return digest


if __name__ == "__main__":
    print(package(Path(sys.argv[1])), ENTRY)
