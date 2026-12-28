# Playback AF for the original α7C

[`PlaybackAF.mod`](PlaybackAF.mod) draws four corners around the focus position
recorded in an original JPG or ARW. It runs on the built-in LCD during
single-photo playback on **ILCE-7C firmware 2.00** (`39119_05.2021111501`)
with the [v1.1.0 SD loader](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v1.1.0/README_EN.md).
It starts **OFF**. The camera buttons are sufficient. You can build and use
Playback AF without [Gallery Touch (PR #20)](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/20).
See [credits and redistribution](#credits-and-redistribution) before sharing the file.

| Green, upper left | Yellow, lower right |
| --- | --- |
| ![Green corners at the upper left of a test chart](green.png) | ![Yellow corners near the lower right of a test chart](yellow.png) |

Both examples are from the FW 2.00 emulator using synthetic photos. The
lower-right marker leaves space for Sony's on-screen text.

## Setup and removal

1. Check the model, firmware and existing **Mods** tab. Back up the card.
   Disconnect USB, turn the camera off, wait for the access lamp to go out
   and remove the battery for at least 30 seconds.
2. Use a card reader to add only [`PlaybackAF.mod`](PlaybackAF.mod) at
   `SD:/mods/PlaybackAF.mod`. Keep the existing loader and other files.
   Eject the card safely, insert it, reinstall the battery and power on.
3. Open **Mods → Playback AF → Mod Status → ON**. Choose **Frame color**
   (Green or Yellow). Leave **Rotation** at **Use EXIF** unless the camera
   displays portrait shots sideways, in which case choose **Unrotated**.
   Select **`< Back`** with the center button, then press MENU from Mods.
4. Press playback and use DISP to show a single full-size photo. Try two
   landscape shots taken with a small focus spot in different places.
   The marker should move between shots and disappear in zoom, the index,
   histogram view, menus and shooting mode.
5. To stop, set **Mod Status → OFF**. To remove it, repeat the shutdown
   procedure and take only `PlaybackAF.mod` off the card. An empty file
   named `A7C_OFF` at the card root temporarily disables all mods.

**File Format in the emulator.** After closing the submenu directly with
MENU and switching to S mode, selecting RAW sometimes left JPEG selected.
This also occurred with Gallery Touch alone. Returning via **`< Back`**
first worked in the emulator. Check the displayed format before shooting
and reopen the menu if necessary. This behavior is unconfirmed on hardware.

## 中文速查

仅限初代 α7C（ILCE-7C）固件 **2.00**，需已安装 v1.1.0 SD 加载器。
备份卡内文件，断开 USB，关机并等读写灯熄灭，取下电池至少 30 秒。
用读卡器将 [`PlaybackAF.mod`](PlaybackAF.mod) 放入 `SD:/mods/`，保留原有文件。
安全弹出后插卡、装回电池并开机。插件默认关闭，编译和使用均不依赖
[Gallery Touch（PR #20）](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/20)。

进入 **Mods → Playback AF → Mod Status → ON**，用 **Frame color** 选择绿色或黄色。
竖拍照片若横向显示，选 **Rotation → Unrotated**。用中键选 **`< Back`** 返回
Mods 再按 MENU 退出。模拟器中直接按 MENU 退出后切到 S 档，首次选择 RAW 有时
仍显示 JPEG，请在拍摄前核对。此现象尚未在真机上确认。

单张回放原机 JPG 或 ARW 时，四角标记显示相机记录的对焦位置。相机有时会记录
画面中心作为替代值，因此不能仅凭标记判断是否合焦。缺少有效坐标、放大、
索引或直方图界面时不显示。卸载前设为 **OFF**，按上述关机步骤仅移除该文件。

回放对焦框的功能和默认尺寸参考了 [nolan2628/ZVE10-Plugin](https://github.com/nolan2628/ZVE10-Plugin/tree/7214ac9c56267d2d6a95f0b501ff3da73f89c5e0)（GPLv3）。
非商业分享时请使用下方带有 `--with-notices` 的打包命令，保留署名、许可和校验文件。
相机只需 `mods/PlaybackAF.mod`。

## What the marker means

- [The decoder](focus.c) reads the Sony MakerNote **FocusLocation** field
  (`0x2027`). The camera may record the center as a fallback. The marker
  cannot confirm sharpness or eye tracking. A usable **FocusFrameSize**
  (`0x2037`) sets the dimensions, otherwise the corners use a fixed size.
  A missing, zero or out-of-range location produces no marker.
- [The worker](track.c) waits for a stable selection, opens the selected
  DCF file read-only, reads at most 128 KiB and rechecks the selection.
  It retries a failed read at most twice. It makes no changes to photos
  or shooting settings.
- [The renderer](overlay.c) uses two existing 640 × 480 LCD surfaces.
  It skips opaque pixels and restores only unchanged marks that it drew.
  The display can change between checks. EVF, HDMI, edited images, other
  firmware versions and other camera models are unverified.
- The SMOD v2 module registers no loader hooks. [Activation](runtime.c)
  checks three library headers and twelve API fingerprints. A mismatch
  leaves the worker inactive even if the menu shows ON.

## Verification

The contributor confirmed that this **6,612-byte module** worked on a physical
ILCE-7C with FW 2.00. The detailed scenarios below were checked offline.

- In the emulator, four enable, rapid navigation and disable cycles restored
  the original screen each time. Separate runs covered all seven English
  v1.1.0 modules present with only Playback AF active, and Playback AF active
  alongside Gallery Touch and Menu Touch Full. All 32 original photos
  retained their names, sizes and contents in each run.
- A repeat emulator run used [Gallery Touch at 6f60f95](https://github.com/reproducepark/sony-a7c-open-plugin/tree/6f60f95a5f401e36ae440f19e2344114bbf13bb3/experimental/gallery_touch_fw200)
  from PR #20 with Menu Touch Full. The marker followed swipes, disappeared
  on a photo without coordinates, in the index, in zoom and in live view,
  and returned in single-photo playback. All 32 photos were unchanged.
- The packaged ARM decoder was checked against the
  [ExifTool sample JPEG](https://exiftool.org/sample_images.html) and
  [raw.pixls.us](https://raw.pixls.us/) ARW samples 4144 and 4145.
  The included tests generate synthetic metadata locally.

| File | SHA-256 before use |
| --- | --- |
| `PlaybackAF.mod` | `3066b9f9799053aaf6179d2aa82a2648363c1580acf23dc76cc6618cae3e39a2` |
| `PlaybackAF-ILCE7C-FW200.zip` | `04953a364ce6f16af5e463d4080df0baf4899d1727fa87436dc0727c1eb1b1d1` |

## Test and rebuild

From this directory, use Python 3.12 with Unicorn 2.1.4 for the packaged
ARM tests. With no firmware files, 20 tests run and the library fingerprint
test is skipped. The second command uses Clang with ASan and UBSan to
check 32,320 combinations of image size, orientation, location and zone.

```sh
python3 -m unittest discover -s tests -v
bash tests/check_bounds.sh
```

For a byte-identical rebuild on Linux, use `arm-linux-gnueabi-gcc` 13.3.0,
binutils 2.42 and the linker script and SMOD v2 packer from the
[Prism loader SDK](https://github.com/AlphaPrism-dev/prism-loader/tree/9db8837e238831e6dcabfca34293832d643fb744).
Point `ALPHAPRISM_MOD_LIBS` at a private directory containing the original
FW 2.00 `libObj.so`, `viewUnified2.so` and `libInfraFsys.so`. The packer
checks their SHA-256 digests. No Sony libraries are distributed here.

```sh
export PRISM_ROOT=/path/to/prism-loader
export ALPHAPRISM_MOD_LIBS=/path/to/ilce-7c-2.00/lib
bash build.sh --test
python3 release.py build/staged
```

The build compares the module and [test manifest](tests/manifest.json)
with the checked-in copies before running all 21 tests. The last command
recreates the single-entry trial ZIP for local comparison with the hashes above.

## Credits and redistribution

Playback AF is a contribution by `@reproducepark` to
[sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin).

- **Playback behavior.** Thanks to `@nolan2628` and the contributors to
  [ZVE10-Plugin](https://github.com/nolan2628/ZVE10-Plugin/tree/7214ac9c56267d2d6a95f0b501ff3da73f89c5e0)
  ([GPLv3](https://github.com/nolan2628/ZVE10-Plugin/blob/7214ac9c56267d2d6a95f0b501ff3da73f89c5e0/LICENSE)).
  Playback AF follows their [single-photo focus frame](https://github.com/nolan2628/ZVE10-Plugin/blob/7214ac9c56267d2d6a95f0b501ff3da73f89c5e0/src/zvp_pb_focus.c)
  and [44 × 32 fallback with swapped dimensions for portrait display](https://github.com/nolan2628/ZVE10-Plugin/blob/7214ac9c56267d2d6a95f0b501ff3da73f89c5e0/include/zvp_pb_focus.h#L26-L29).
  The α7C module polls the playback model, reads JPG and ARW headers and
  draws four corners on the existing LCD surfaces.
- **Sony metadata.** Phil Harvey's ExifTool documents
  [FocusLocation](https://github.com/exiftool/exiftool/blob/1d9781837a899e285f3ee4a44929e0bfda5d1abf/lib/Image/ExifTool/Sony.pm#L1555-L1564)
  and [FocusFrameSize](https://github.com/exiftool/exiftool/blob/1d9781837a899e285f3ee4a44929e0bfda5d1abf/lib/Image/ExifTool/Sony.pm#L1738-L1748).
  [Sony.pm](https://github.com/exiftool/exiftool/blob/1d9781837a899e285f3ee4a44929e0bfda5d1abf/lib/Image/ExifTool/Sony.pm#L11972-L11977)
  uses the same terms as Perl. The module contains its own C decoder.
- **Reused α7C code.** [firmware.h](firmware.h) takes eleven constants from
  [Gallery Touch at 5115568](https://github.com/reproducepark/sony-a7c-open-plugin/blob/5115568fe3ace89cada9232e6ad4cecb2388dcce/experimental/gallery_touch_fw200/firmware.h)
  and renames the prefix. The photo layout, geometry, file helpers and
  synthetic Exif generator come from the contributor's Shooting Tools prototype.
- **Build tools.** The external Prism loader SDK provides the linker script
  and SMOD v2 packer under the [MIT License](https://github.com/AlphaPrism-dev/prism-loader/blob/9db8837e238831e6dcabfca34293832d643fb744/LICENSE)
  (copyright 2026 ivica00). The SDK, ExifTool and sample files stay outside the archive.

For noncommercial redistribution, use the following command after the build.

```sh
python3 release.py build/staged --with-notices
```

Share `PlaybackAF-ILCE7C-FW200-with-notices.zip` intact. It includes the
same module, the project's [PolyForm Noncommercial 1.0.0 license](../../LICENSE),
[NOTICE](../../NOTICE), [third-party credits](../../THIRD_PARTY_NOTICES.md)
and a package-specific `MANIFEST.sha256`. Only the module goes on the SD card.

```text
Required Notice: Copyright (c) 2026 Sony a7C (ILCE-7C) Open Plugin Project Contributors (https://github.com/waisiwei17/sony-a7c-open-plugin).
Required Notice: Source repository https://github.com/waisiwei17/sony-a7c-open-plugin MUST be explicitly credited whenever any part of this project (scripts, tools, UI designs, documentation, reverse-engineering findings, or precompiled binaries) is referenced, adapted, or redistributed.
```
