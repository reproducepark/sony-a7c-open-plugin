"""Build the ILCE-7C 2.00 image with the Prism SMOD v2 packer."""

import hashlib
import os
from pathlib import Path
import struct
import sys

from tools.research.pack_mod_v2 import (
    FLAG_RELOC, FLAG_SUBMENU, extract_elf_text, pack_smod_v2, pack_submenu_table,
    read_layout, reloc_table, thumb_abs_template,
)

HERE = Path(__file__).resolve().parent
BSS_SIZE = 652
LIBOBJ_SHA256 = "ac07a5dfb140381bf95813a76794d83437726231a740928e590be8d4ea5dfdbd"
VIEW_SHA256 = "1e524d4e97e6f0a1fc45e45dbbabec2f5d1a84d59d27e2d22e76f5fad73e2abe"
SITES = (
    ("libObj.so", 0x61CDB4, 16, "gt_dispatch", "59af10a88c661ab82331d55625b7ad5f3e95005ac10c9c931820fc4f3a01a77e"),
    ("libObj.so", 0x61CB1C, 12, "gt_tick", "2c58d489b0e280160285c3fc1fae932980cbb9f380c1135a43f69b9ad0db39e1"),
    ("libObj.so", 0x8BB3B4, 16, "gt_input", "02497baaf489f3754476d26e6aa6939b5ae9acfb162fedc7aadf572494f83b8a"),
    ("viewUnified2.so", 0x805AA8, 12, "gt_double_case", "4d4a55fa14adae9b03f0606124d1fb6bf7bf70b52eeb0bbc8e4d1e21f3c3733c"),
    ("viewUnified2.so", 0x86943C, 12, "gt_zoom_init", "73e8a7ea573ae6ad525398d46398f4735c13e6ad9c721ca37b6abd5d79509e8c"),
    ("libObj.so", 0x8B12A2, 14, "gt_panel", "ec52ac02767cff0154b18dc62afc713410341720095e1e79564ebb7d5cd698bf"),
    ("libObj.so", 0x1589CA, 14, "gt_scale", "f1c3f0e164d6b4f6714f03bf2bc857806457a2a7755df2019cf1c8a2a4b906d4"),
)


def original_guards(layout):
    """Read only the pinned match patterns from the distribution or the original libraries."""
    inputs = os.environ.get("ALPHAPRISM_MOD_LIBS")
    if inputs:
        libraries = {}
        for lib, digest in (("libObj.so", LIBOBJ_SHA256), ("viewUnified2.so", VIEW_SHA256)):
            libraries[lib] = (Path(inputs) / lib).read_bytes()
            if hashlib.sha256(libraries[lib]).hexdigest() != digest:
                raise ValueError(f"expected the original ILCE-7C 2.00 {lib}")
    else:
        image = (HERE / "GalleryTouch.mod").read_bytes()
    for i, (lib, rva, size, name, digest) in enumerate(SITES):
        if inputs:
            # All hook RVAs are in the identity-mapped executable segment.
            guard = libraries[lib][rva:rva + size]
        else:
            address, length, data = struct.unpack_from("<IB3x16s", image, 68 + 40 * i)
            if (address, length) != (layout[lib][0] + rva, size):
                raise ValueError(f"wrong guarded site for {name}")
            guard = data[:size]
        if hashlib.sha256(guard).hexdigest() != digest:
            raise ValueError(f"wrong original bytes for {name}")
        yield layout[lib][0] + rva, name, guard


def build(elf):
    _, code, symbols = extract_elf_text(elf, expected_code_addr=0)
    layout = read_layout(HERE / "reference_layout_200.txt")

    def thumb(name):
        offset = symbols[name]
        if not (0 < offset < len(code) and offset & 1):
            raise ValueError(f"invalid Thumb entry for {name}")
        return offset

    if len(code) != symbols["__smod_bss"] or len(code) + BSS_SIZE > 5 * 4096:
        raise ValueError("invalid SMOD code or state size")
    hooks = []
    for address, name, guard in original_guards(layout):
        template, fixup = thumb_abs_template(address, thumb(name), len(guard))
        hooks.append((address, guard, template, fixup))
    table, relocations, _ = reloc_table(code, elf, layout, [h[0] for h in hooks])
    if len(relocations) != 8:
        raise ValueError("expected eight relocated words")
    settings = pack_submenu_table(
        [("Pinch speed", 2, ["Classic", "Fine", "Smooth", "Fast"]),
         ("Double tap", 0, ["On", "Off"]),
         ("Pinch start", 2, ["Low", "Native", "Ratio"]),
         ("Left edge", 0, ["Normal", "Wide"]),
         ("Index swipe", 0, ["Page", "Rows"])], 12, BSS_SIZE
    )
    life = thumb("gt_life")
    return pack_smod_v2("Gallery Touch", code, life, life, BSS_SIZE, hooks,
                        flags=FLAG_RELOC | FLAG_SUBMENU) + table + settings


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: pack_gallery.py input.elf output.mod")
    result = build(Path(sys.argv[1]).read_bytes())
    Path(sys.argv[2]).write_bytes(result)
