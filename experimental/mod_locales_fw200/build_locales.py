"""Build optional English and Korean menus for α7C v0.4.0 and v0.5.1.

Source: https://github.com/waisiwei17/sony-a7c-open-plugin
See ../../LICENSE and ../../NOTICE. No camera or network access is needed.
"""

import argparse
import os
import re
import struct
import subprocess
from hashlib import sha256
from pathlib import Path

from labels import LABELS, SHARED

ROOT = Path(__file__).resolve().parents[2]
MOD_DIR = "release/v0.3-sd-boot/sd_card_files/mods"
# The three common v0.4.0 inputs are identical in v0.5.1. Never use the
# current release as a fallback, as v1.0 changed all four modules.
REVISION = "50ff2c55d1434d930183dfeb51e62aff8689a70b"
OUTPUT = ROOT / "dist/mod-locales"
INPUT_SHA256 = {
    "AspectCrop.mod": "a03b643dd2c9d3bfaf3ad611d2a969665fa7523f4fe9a0d15aa6097b9cb1c8e7",
    "LookPicker.mod": "632d42c519ba745e2730820804dafed18484539eed554f9cce405d410b3256ff",
    "ShutterSound.mod": "80c356b1768e7ac004567eda609c6c894ac6f89983bdcedfd7159101bd02be6d",
    "ScreenCal.mod": "f31f2f1008ec1aad995863f9a439f06c7c9e02ce40b12233a93fd3de9e64129f",
}
COMMON = ("AspectCrop.mod", "LookPicker.mod", "ShutterSound.mod")
VERSIONS = {"v0.4.0": COMMON, "v0.5.1": COMMON + ("ScreenCal.mod",)}
GLYPHS = {"en": r"[ -~▲▼◀▶]+", "ko": r"[ -~가-힣▲▼◀▶]+"}
HEADER = struct.Struct("<4sII32s6I")


def read_original(name, source=None):
    if source is not None:
        return (source / name).read_bytes()
    try:
        return subprocess.check_output(
            [
                "git",
                "-C",
                str(ROOT),
                "cat-file",
                "blob",
                f"{REVISION}:{MOD_DIR}/{name}",
            ],
            stderr=subprocess.PIPE,
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise ValueError(
            "Missing v0.5.1 Git history. Fetch the v0.5.1 tag or pass "
            "--source with the matching original mods directory."
        ) from exc


def fnv1a(data):
    value = 2166136261
    for byte in data:
        value = (value ^ byte) * 16777619 & 0xFFFFFFFF
    return value


def image_bounds(data):
    magic, version, _, _, size, checksum, _, _, _, hooks = HEADER.unpack_from(data)
    start = HEADER.size + 40 * hooks
    end = start + size
    if (
        magic != b"SMOD"
        or version != 2
        or hooks > 8
        or not size
        or size % 4
        or end > len(data)
    ):
        raise ValueError("Unexpected SMOD v2 layout")
    if fnv1a(data[start:end]) != checksum:
        raise ValueError("SMOD checksum mismatch")
    return start, end


def translate(name, original, language):
    if language not in GLYPHS:
        raise ValueError(f"Unknown language: {language}")
    if sha256(original).hexdigest() != INPUT_SHA256.get(name):
        raise ValueError(f"{name}: unsupported input SHA-256")
    start, end = image_bounds(original)
    result = bytearray(original)
    previous_end = 0
    for offset, length, source, en, ko in LABELS[name]:
        stop = offset + length
        is_title = offset == 12 and length == 32
        if offset < previous_end or not (is_title or start <= offset < stop <= end):
            raise ValueError(f"{name}: invalid or overlapping field at {offset}")
        if original[offset:stop] != (source.encode() + b"\0").ljust(length, b"\0"):
            raise ValueError(f"{name}: unexpected source at {offset}")
        text = en if language == "en" else ko
        if not text.strip() or not re.fullmatch(GLYPHS[language], text):
            raise ValueError(f"{name}: invalid {language} text at {offset}")
        data = text.encode()
        if (name, offset, language) == ("ShutterSound.mod", 12162, "en"):
            # The short sound name starts six bytes into the full name.
            # Keep both independently readable as "Click".
            if len(data) >= 6:
                raise ValueError("English click label exceeds its first field")
            data = data.ljust(6, b"\0") + data
        if len(data) >= length:
            raise ValueError(f"{name}: {language} text too long at {offset}")
        result[offset:stop] = data.ljust(length, b"\0")
        previous_end = stop

    for offset, source, en, ko in SHARED[name]:
        text = en if language == "en" else ko
        before = source.encode() + b"\0"
        after = text.encode() + b"\0"
        if not original.startswith(before, offset) or not result.startswith(
            after, offset
        ):
            raise ValueError(f"{name}: broken shared string at {offset}")

    if (name, language) == ("ShutterSound.mod", "ko"):
        # The original title cuts off Hangul at the top. Reuse the adjacent
        # status text's inverse scale and scale in the same 110 x 24 box.
        title = start + 0xB24
        status = start + 0xB30
        old_scale = struct.pack("<ff", 1.111111, 0.90)
        new_scale = struct.pack("<ff", 1.282051, 0.78)
        if not original.startswith(old_scale, title) or not original.startswith(
            new_scale, status
        ):
            raise ValueError("Unexpected Shutter Sound title metrics")
        result[title : title + 8] = new_scale

    struct.pack_into("<I", result, 48, fnv1a(result[start:end]))
    if len(result) != len(original) or image_bounds(result) != (start, end):
        raise ValueError(f"{name}: inconsistent output")
    return bytes(result)


def build(version, languages, source=None):
    # Validate the entire selection before writing any output.
    originals = {name: read_original(name, source) for name in VERSIONS[version]}
    files = {}
    for lang in languages:
        checks = []
        for name, original in originals.items():
            mod = translate(name, original, lang)
            files[f"{lang}/mods/{name}"] = mod
            checks.append(f"{sha256(mod).hexdigest()}  mods/{name}\n")
        files[f"{lang}/SHA256SUMS.txt"] = "".join(checks).encode()
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--version",
        choices=VERSIONS,
        required=True,
        help="Plugin set already installed on the card",
    )
    parser.add_argument(
        "--language", choices=GLYPHS, help="Build only this language (default: both)"
    )
    parser.add_argument(
        "--source",
        type=Path,
        help="Original mods folder (default: read v0.5.1 from local Git history)",
    )
    args = parser.parse_args()
    languages = [args.language] if args.language else GLYPHS
    try:
        files = build(args.version, languages, args.source)
        for relative, content in files.items():
            path = OUTPUT / args.version / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            if path.read_bytes() != content:
                raise OSError(f"Could not verify {path}")
            print(path.relative_to(ROOT))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
