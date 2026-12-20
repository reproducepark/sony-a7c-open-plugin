"""Offline regression checks on the published inputs. No SD or camera required."""

import struct
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build_locales as build
from labels import LABELS, SHARED


# The eight outputs used for the offline ARM display checks. Recheck layout
# after editing translations, especially status lines with runtime suffixes.
EXPECTED = {
    "en": {
        "AspectCrop.mod": "e201df92929f21a1b2399ee449c91df8089b00efa846b3eaf52ec2ecbf3e9f74",
        "LookPicker.mod": "8aea302fbbbbcd2e10558475e9089403865ab4c6cbb8076e21e264c4f50f3e6e",
        "ShutterSound.mod": "99d5ba06e3739c421e01e586f3b94ec2590346927749f9d981cdd8dbd4b36d48",
        "ScreenCal.mod": "64fa9b75599b5174cc6f3a26814bedcc59e11e1471853c6e0e706494cc2a5383",
    },
    "ko": {
        "AspectCrop.mod": "e9091cff52715afaecd57ec9fb5cde11eb97fdd59aab3b278e0bb0d8e4ab5286",
        "LookPicker.mod": "afbd85b8fa98eb19bf951fa98eea77a4c858d3be8f840f2bd5d196c5d4bdc181",
        "ShutterSound.mod": "1d27901f3e83cb3882e92d648487809a436274b1429f8f797a053d1f151cfef7",
        "ScreenCal.mod": "6ea82f86cae4c702db00f2b1d08aee4bf02654f346fd7085f2dea1c34d5326df",
    },
}


class Locales(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = {n: build.read_original(n) for n in build.INPUT_SHA256}
        cls.outputs = build.build("v0.5.1", ("en", "ko"))

    def test_selected_versions_and_manifests(self):
        for lang, hashes in EXPECTED.items():
            for version in ("v0.4.0", "v0.5.1"):
                with self.subTest(lang=lang, version=version):
                    files = build.build(version, [lang])
                    expected = {
                        f"mods/{name}": digest
                        for name, digest in hashes.items()
                        if version == "v0.5.1" or name != "ScreenCal.mod"
                    }
                    lines = files.pop(f"{lang}/SHA256SUMS.txt").decode().splitlines()
                    self.assertEqual(len(lines), len(expected))
                    self.assertEqual(
                        {
                            file: digest
                            for digest, file in (line.split("  ", 1) for line in lines)
                        },
                        expected,
                    )
                    self.assertEqual(
                        set(files), {f"{lang}/{file}" for file in expected}
                    )
                    for path, data in files.items():
                        self.assertEqual(
                            sha256(data).hexdigest(), expected[path.split("/", 1)[1]]
                        )
                        self.assertEqual(data, self.outputs[path])

    def test_fields_and_unchanged_bytes(self):
        for lang in EXPECTED:
            for name, src in self.inputs.items():
                with self.subTest(lang=lang, name=name):
                    data = self.outputs[f"{lang}/mods/{name}"]
                    self.assertEqual(len(data), len(src))
                    self.assertEqual(build.image_bounds(data), build.image_bounds(src))
                    restored = bytearray(data)
                    restored[48:52] = src[48:52]
                    for pos, length, original, en, ko in LABELS[name]:
                        stop = pos + length
                        self.assertEqual(
                            src[pos:stop], original.encode().ljust(length, b"\0")
                        )
                        value = (en if lang == "en" else ko).encode()
                        if (name, pos, lang) == ("ShutterSound.mod", 12162, "en"):
                            value = b"Click\0Click"
                        self.assertLess(len(value), length)
                        self.assertEqual(data[pos:stop], value.ljust(length, b"\0"))
                        restored[pos:stop] = src[pos:stop]
                    if (name, lang) == ("ShutterSound.mod", "ko"):
                        pos = 68 + 0xB24
                        self.assertEqual(
                            data[pos : pos + 8], struct.pack("<ff", 1.282051, 0.78)
                        )
                        restored[pos : pos + 8] = src[pos : pos + 8]
                    self.assertEqual(sha256(restored).digest(), sha256(src).digest())

    def test_original_directory_without_git(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp)
            for name, data in self.inputs.items():
                (source / name).write_bytes(data)
            with patch.object(build.subprocess, "check_output") as git:
                self.assertEqual(
                    build.build("v0.5.1", ("en", "ko"), source), self.outputs
                )
                (source / "ScreenCal.mod").write_bytes(b"wrong version")
                with self.assertRaisesRegex(ValueError, "ScreenCal.mod: unsupported"):
                    build.build("v0.5.1", ["ko"], source)
                (source / "ScreenCal.mod").unlink()
                self.assertEqual(len(build.build("v0.4.0", ["en"], source)), 4)
                git.assert_not_called()

    def test_coverage_and_conditional_markers(self):
        # Avoid false positives from machine instructions outside the UI data.
        for name, (start, end, count) in {
            "AspectCrop.mod": (22664, 23904, 44),
            "LookPicker.mod": (24046, 25880, 65),
            "ShutterSound.mod": (12056, 13436, 19),
            "ScreenCal.mod": (15336, 15986, 33),
        }.items():
            self.assertEqual(len(LABELS[name]), count)
            for lang in EXPECTED:
                data = self.outputs[f"{lang}/mods/{name}"]
                self.assertNotRegex(
                    data[start:end].decode(errors="replace"), r"[\u3400-\u9fff]"
                )
                if name == "LookPicker.mod":
                    for offset, mark in [(24322, b" *\0"), (24341, b" !\0")]:
                        self.assertEqual(data[offset : offset + 3], mark)
                    for _, _, _, en, ko in LABELS[name]:
                        self.assertNotRegex(en + ko, r"[!*]")

    def test_shared_suffixes(self):
        for name, entries in SHARED.items():
            for pos, _, en, ko in entries:
                for lang, expected in (("en", en), ("ko", ko)):
                    data = self.outputs[f"{lang}/mods/{name}"]
                    self.assertEqual(data[pos:].split(b"\0", 1)[0], expected.encode())
        # The slash is shared with the page counter. This edit still fits
        # its own slot but would silently turn "2/9" into "29".
        name = "AspectCrop.mod"
        broken = [
            (p, n, old, en, "저장" if p == 23076 else ko)
            for p, n, old, en, ko in LABELS[name]
        ]
        with (
            patch.dict(LABELS, {name: broken}),
            self.assertRaisesRegex(ValueError, "shared string"),
        ):
            build.translate(name, self.inputs[name], "ko")

    def test_reject_unknown_input_and_bad_fields(self):
        name = "LookPicker.mod"
        data = self.inputs[name]
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            build.translate(name, data[:-1], "en")
        with self.assertRaisesRegex(ValueError, "checksum"):
            build.image_bounds(data[:48] + bytes(4) + data[52:])
        pos, n, old, en, ko = LABELS[name][1]
        invalid = [
            [(pos, n, old, en, s)]
            for s in ("너무 김", "\0", "A\nB", "A\rB", "对比", " ")
        ]
        invalid.extend(
            [[(pos, n, "X", en, ko)], [(48, n, old, en, ko)], [LABELS[name][1]] * 2]
        )
        for entries in invalid:
            broken = LABELS[name].copy()
            broken[1:2] = entries
            with self.subTest(entries=entries), patch.dict(LABELS, {name: broken}):
                with self.assertRaises(ValueError):
                    build.translate(name, data, "ko")


if __name__ == "__main__":
    unittest.main(verbosity=2)
