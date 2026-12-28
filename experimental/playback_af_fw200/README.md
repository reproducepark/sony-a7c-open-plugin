# Playback AF for the original α7C

[`PlaybackAF.mod`](PlaybackAF.mod) draws four corners around the focus position
recorded in an original JPG or ARW. It runs on the built-in LCD during
single-photo playback on **ILCE-7C firmware 2.00** (`39119_05.2021111501`)
with the [v1.1.0 SD loader](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v1.1.0/README_EN.md).
It starts **OFF**. The camera buttons are sufficient. Gallery Touch is optional.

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
安全弹出后插卡、装回电池并开机。插件默认关闭，无需安装 Gallery Touch。

进入 **Mods → Playback AF → Mod Status → ON**，用 **Frame color** 选择绿色或黄色。
竖拍照片若横向显示，选 **Rotation → Unrotated**。用中键选 **`< Back`** 返回
Mods 再按 MENU 退出。模拟器中直接按 MENU 退出后切到 S 档，首次选择 RAW 有时
仍显示 JPEG，请在拍摄前核对。此现象尚未在真机上确认。

单张回放原机 JPG 或 ARW 时，四角标记显示相机记录的对焦位置。相机有时会记录
画面中心作为替代值，因此不能仅凭标记判断是否合焦。缺少有效坐标、放大、
索引或直方图界面时不显示。卸载前设为 **OFF**，按上述关机步骤仅移除该文件。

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
recreates the tested ZIP under `build/staged/` with one entry,
`mods/PlaybackAF.mod`. It leaves the project's release bundles unchanged.

## Credits

Community contribution by `@reproducepark` to
[sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin).
The playback view constants come from [Gallery Touch](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/20).
The geometry, file helpers and test fixtures are adapted from the contributor's
Shooting Tools prototype. This directory contains all the parts used here.

Thanks to [ZVE10-Plugin](https://github.com/nolan2628/ZVE10-Plugin/tree/7214ac9c56267d2d6a95f0b501ff3da73f89c5e0)
for the playback feature reference and [ExifTool](https://github.com/exiftool/exiftool/blob/master/lib/Image/ExifTool/Sony.pm)
for the Sony tag definitions. See the project's [LICENSE](../../LICENSE)
and [NOTICE](../../NOTICE).
