# Gallery Touch for α7C FW 2.00

> **Core plugin since v1.2.0.** The [published v1.2.0 bundles](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.2.0)
> contain the original [#20](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/20) build.
> The [#25](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/25) update
> plus the ILCE-7C FW 2.00 **MR 1/2/3** mode-dial playback fix (19,932 bytes)
> ships in both language editions of `sd-boot`, `all-mods`
> and `update-only` built from this tree. Gallery Touch starts **OFF**.
>
> **自 v1.2.0 起预装的核心插件。** 已发布的 v1.2.0 压缩包包含 #20 初版。
> 从当前代码库构建的中英文完整包、全量插件包和增量包均包含 #25 更新版及 **MR 1/2/3** 档回放触控修复（19,932 字节）。
> 两版默认均为**关闭**，可在 `Mods → Gallery Touch → Mod Status` 中开启。

[GalleryTouch.mod](GalleryTouch.mod) adds touch controls for photo playback
on the **original Sony α7C (ILCE-7C) running firmware 2.00**. It works
with or without Menu Touch Full. Other firmware versions,
the α7C II and the α7CR are unsupported.

- **Zoom** — Spread two fingers around a detail to zoom in proportion to
  the distance between them. To start at the lowest magnification each
  time, choose [Pinch start → Low](#initial-zoom). Double-tap still uses
  Sony's initial magnification unless you turn it off.
- **Browse** — In the 9- or 25-image index, swipe up over the thumbnails
  for the next page or down for the previous page. Choose
  [Index swipe → Rows](#index-swipe) to move one row at a time.

## Installation and removal

1. Check the firmware version under **MENU → Setup → Version**. Make sure
   [SD boot](../../README_EN.md) is already installed. If Gallery Touch
   already offers **Index swipe**, skip to step 5. Otherwise, back up
   the card.
2. Turn off any previous build of Gallery Touch and disconnect USB. Switch
   off the camera and wait for the access lamp to go out. Remove the battery
   for at least 30 seconds.
3. Use a card reader to copy [`GalleryTouch.mod`](GalleryTouch.mod) to
   `SD:/mods/GalleryTouch.mod`. Keep only one copy on the card. Leave the
   other mods and boot files in place.
4. Safely eject the card from the computer, insert it into the camera,
   reinstall the battery and turn on the camera.
5. Set **MENU → Setup → Touch Operation → On**. On the rightmost star tab,
   select **Mods → Gallery Touch → Mod Status → ON** using the control
   wheel and its center button. Press the center button on a setting
   to cycle through its values. On the English v1.0 loader, highlight
   **Mod Status** and press the right side of the wheel to find
   **Index swipe** on page **2/2**. Select **`< Back`** to return to Mods.
6. Press the **Playback (▶)** button. Choose a folder with at least
   two photos. Open the first photo and swipe left across the middle of the
   screen to see the next one.

If a swipe has no effect just after startup, press the physical **MENU**
button to open and close the menu once. Try the same photo again. The
English v1.0 loader can start saved mods on that first menu visit. Leave
**Mod Status** on. Gallery Touch works with Menu Touch Full on or off.

To disable Gallery Touch, set **Mod Status** to **OFF**. To remove it,
repeat the shutdown procedure in step 2 and remove only `GalleryTouch.mod`
from the card. The [main guide](../../README_EN.md) explains how to use
`A7C_OFF` to temporarily bypass all mods.

## Playback controls

| View | Gesture | Result |
| --- | --- | --- |
| Single photo | Swipe left or tap halfway down the right edge | Next photo |
| Single photo | Swipe right or tap halfway down the left edge | Previous photo |
| Single photo | Swipe up | Change the information on screen, as with the DISP button |
| Single photo | Swipe down or pinch and lift both fingers | Open the image index |
| Single or enlarged photo | Double-tap with **Double tap** set to **On** | Use Sony's zoom or return action |
| Single photo | Spread two fingers | Zoom near the initial midpoint using the selected start mode |
| Single photo | Drag horizontally just above the bottom controls | Browse several photos without lifting your finger |
| Image index | Tap a thumbnail | Select it, or open it if already selected |
| Image index | Press and hold a thumbnail for 0.65–1.2 seconds, then release | Open the photo directly |
| Image index | Swipe up or down on a thumbnail | Next or previous page on release with **Index swipe → Page** (default) |
| Image index | Drag vertically on a thumbnail with **Index swipe → Rows** | Move the selection by rows |
| Image index | Swipe horizontally | Change pages |
| Image index | Drag up or down on the left sidebar | Go to previous or next pages |
| Image index | Tap the top arrow, bottom arrow or folder icon on the left | Go to the previous page, go to the next page or open the folder list |
| Image index | Spread two fingers around a thumbnail, then lift both | Open the photo at the initial midpoint between your fingers |
| Enlarged photo | Spread two fingers to zoom in or pinch to zoom out | Adjust the zoom level, even with one finger held still |
| Enlarged photo | Lift both fingers, then drag one across the center | Pan around the photo |
| Enlarged photo | Drag one finger just inside the right edge | Drag up to zoom in or down to zoom out |
| Enlarged photo | Start with your fingers far apart and bring them almost together | Exit zoom |
| Movie | Tap Play or use the on-screen controls | Play, pause, seek or adjust the volume |

Choose **MENU → Playback → Image Index** to switch between **9 Images**
and **25 Images**.

If you use ScreenCal over a playback photo, a drag on a calibration slider
may also move the photo. Close the overlay before using playback gestures.

### Initial zoom

**Pinch start** controls how a two-finger spread opens a photo. A small
spread in **Ratio** or **Low** lets you inspect a detail without jumping
straight to a high magnification. Choose **Native** to keep the behavior
from [PR #20](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/20).

| Pinch start | What to expect |
| --- | --- |
| **Ratio** (default) | Doubling the initial finger separation aims for twice the magnification. Start with a smaller gap for more zoom in the same travel. |
| **Low** | Open at the lowest level. Keep moving to step through levels with the existing pinch sensitivity. |
| **Native** | Start at Sony's selected magnification and continue with the same step controls as Low. |

In **Ratio**, place two fingers around the detail you want to inspect.
Spread them, then narrow the gap to reverse the zoom. A new pinch starts
at the current magnification. For example, at 2× a 50% increase in the gap
aims for 3×. Bringing the target just below 1× returns to the single photo.
Zoom centers on the initial midpoint between your fingers. To reframe,
pan with one finger. Maximum zoom, edge clamping and display refresh depend
on the camera and the photo.

**Double tap → On** (default) keeps Sony's enlarge and return gestures.
Choose **Off** to disable both on still photos. You can still pinch to
zoom, turn the wheel to adjust magnification and press **MENU** to exit.
To pan, lift both fingers and start a fresh one-finger drag away from the
edge controls. At minimum zoom, the whole image may already fit on the
screen. Enlarge it further to see the effect of dragging.

The magnify button, double-tap zoom and **Pinch start → Native** follow
**MENU → Playback → [Enlarge Initial Mag.](https://helpguide.sony.net/ilc/2020/v1/en/contents/TP1000147682.html)**.
With **Previous Mag.**, leaving zoom at high magnification can make the
next native zoom start high too. Gallery Touch leaves this setting
unchanged. If the mod cannot verify the two-finger opening or Sony's
scale data, it lets the camera choose the magnification.

### Index swipe

**Page** (default) works in both the 3 × 3 and 5 × 5 indexes. Start in a
thumbnail and swipe vertically by about one thumbnail height. On release,
an upward swipe presses the lower page arrow once. A downward swipe
presses the upper arrow once. Even a long flick requests just one page.
The camera handles short pages, date separators and wrapping at either end.
If everything fits on one screen, the swipe leaves the selection alone.

Tap a thumbnail to select it after paging. Tap it again to open it. To
try this in the 25-image index, choose a folder with at least 26 photos.
A tap, a change of direction or a second contact does not complete a page
swipe. A two-finger spread keeps its normal thumbnail action.

**Rows** restores the previous vertical drag and flick behavior. Press the
center button on **Index swipe** to switch between the two choices.
Horizontal swipes still change pages. The left sidebar works the same in
both modes. This option applies only to the regular playback index.

### Left sidebar

On a 9- or 25-image index, start on the **right half of the left control
strip**, between the bezel and the first column of pictures. Drag the
strip in the direction of the arrow you would press. A steady drag can
advance up to four pages while the same finger remains down. Reversing
direction is possible after the previous page change is confirmed.
The drag stops at the first or last page. Use the arrows to follow the
camera's regular page navigation. The strip cannot jump to an absolute
image number.

**Left edge → Normal** (default) uses ordinary touch reports. If taps
closer to the bezel are missed, try **Wide**. This experimental option
also checks positions near the rim, only in the regular image index. On
the simulated panel the outermost points sometimes had no press or lift
distinction. Wide requires repeated positions for a tap or several
points moving vertically for a drag. It ignores isolated releases.
If a tap is missed or a page changes unexpectedly, use **Normal** and
move slightly toward the thumbnails.

### Pinch speed

Start with **Smooth**. In **Ratio**, this setting controls how often a
changed target can be sent. **Fast** reacts to smaller changes more often.
**Fine** ignores more jitter and **Classic** uses the longest interval.
The target for a given change in finger separation stays proportional.

The distances below apply to **Low** and **Native** after zoom opens.
The timing limits also apply to **Ratio**. The first adjustment can
take longer while the camera finishes opening the zoom view.

| Setting | Change in finger separation per step | Minimum time between steps |
| --- | ---: | ---: |
| Classic | 55 px | 90 ms |
| Fine | 32 px | 55 ms |
| Smooth (default) | 20 px | 30 ms |
| Fast | 14 px | 22 ms |

Distances refer to the change in the gap between your fingers on the
640 × 480 touch grid. The camera controls the display refresh. Lifting
a finger stops continuous updates. A quick spread that finishes during
the first frame can complete once at its last confirmed separation.

### Rating, Rotate and Protect

> [!CAUTION]
> These tools can change files. Test them on copies. A rating change can
> take effect immediately, before you press Enter.

Open the tool from the camera's **Playback** menu. For a long press, hold
for 0.65–1.2 seconds, then lift your finger. The action runs once on release.

- **Rating** — In the rating editor, press and hold the left or right edge
  to change the rating by one step. To undo a change, restore the previous
  rating manually.
- **Rotate** — Press and hold the rotation icon to rotate the photo once.
- **Protect** — Tap **Mark** or the checkbox to select or deselect an image
  for protection. Use the physical buttons to respond to confirmation
  dialogs. Gallery Touch never confirms deletion or bulk operations.

## Verification

**Camera.** The camera owner confirmed that the supplied `GalleryTouch.mod`
worked on an original ILCE-7C running FW 2.00. The per-gesture comparisons
below used simulated input. Touch coverage at the bezel and the speed of
screen updates can vary on the camera.

**Reproducible build.** The 19,932-byte `GalleryTouch.mod` passed all
185 packed ARM tests both with and without the FW 2.00 libraries (including
the **MR 1/2/3** mode-dial playback fix for `GT_PB_FLAGS` bits 24–26, with
4-bit context encoding in `scale.h`). A clean build using those libraries
reproduced the file byte for byte. Its SHA-256 before installation is
`f6a0c6af5e1f438ebb35e99a677839e78e4e368eb3795f5a0c1caab59f59f6fd`.

**FW 2.00 playback in QEMU.** The emulator ran the original playback
software and English v1.0 SD loader with synthetic photos.

- **Zoom.** With **Double tap → Off**, a fresh one-finger drag after
  a pinch moved the enlarged photo and its locator while the zoom level
  stayed at 2.59×. Bringing the two fingers together returned to the
  single-photo view.
- **Index.** With 32 photos, eight swipes in the 9-image index and four
  in the 25-image index produced the same screens as the corresponding
  arrow taps. Tests included wraparound, a partial page, opening a
  thumbnail after paging and switching back to **Rows**.
- **Full pages.** With 96 photos, each of 16 page moves shifted the index
  by three rows or five rows, depending on the layout. After switching
  Menu Touch Full on, off and on again, swiping both ways in both indexes
  produced the same screens as with Menu Touch Full off.

**Implementation.** Seven guarded locations in `libObj.so` and
`viewUnified2.so` handle touch input, dispatch, double taps and zoom.
Passing an explicit zoom rate during initialization skipped the pixel
reference Sony uses for panning. Gallery Touch now keeps the original
initialization parameters. For a matching two-finger gesture, it adjusts
the magnification and wheel index in the temporary zoom calculation
before clipping. Sony's renderer keeps the pixel reference.

<details>
<summary>Earlier playback checks from PR #20</summary>

An earlier build sometimes stopped responding after a restart with
Mod Status still ON. The revised diagnostic build was retested on an
original ILCE-7C with firmware 2.00 and the English v1.0 SD loader.
Photo navigation, DISP, touch selection in both indexes and two-finger
zoom worked. The tester also reported success after using Fn,
interrupting a gesture with MENU and toggling Menu Touch Full.

**Earlier FW 2.00 emulator checks.** Simulated touches and synthetic
photos identified two ways an earlier build could miss a swipe.

- Opening Fn while shooting could leave a shutter customization value
  set during playback. The old build misread it as a reason to block
  gestures. The fix accepts normal playback while still checking the
  foreground views and Touch Operation. The same swipe moved from photo
  32 to 31 immediately after Fn and on later visits in P and A.
- Lifting both fingers in MENU could leave a contact active. Gallery
  Touch now clears unfinished gestures and pending actions when leaving
  playback. The first swipe after returning worked in the diagnostic run.

With the mode dial set to Movie, the emulator also showed a suspended
recording view behind a still. Gallery Touch accepts that specific state
and rejects an active recording view. In a separate auto-on test, the
v1.0 loader activated the mod on the first MENU visit. These observations
do not establish which condition caused the original camera failure.

</details>

Exact zoom step counts and the Rating, Rotate and Protect controls have
only been tested offline.

## Build and test offline

Run the following command from this directory with Python 3.12 and
Unicorn 2.1.4. The tests execute the ARM Thumb code in the packaged mod
with simulated touch input and firmware callbacks. They require no
camera, USB connection or SD card.

```sh
python3 -m unittest discover -q
```

For a reproducible build, use GNU `arm-linux-gnueabi-gcc` 13.3.0,
binutils 2.42 and the [Prism loader SDK](https://github.com/AlphaPrism-dev/prism-loader/tree/9db8837e238831e6dcabfca34293832d643fb744).
The script uses its SMOD v2 packer and linker script. Set `PRISM_ROOT`
to that checkout. `CROSS_COMPILE` and `PYTHON` override the tool prefix
and interpreter.

```sh
export PRISM_ROOT=/path/to/prism-loader
bash build.sh --test
```

With no arguments, the script compares the rebuilt file with the supplied mod.
`--test` also runs the tests. Pass a different output path to write a
separate build. By default, the packer reads seven instruction patterns
from the supplied mod and checks each against its expected SHA-256 digest.

To build without the supplied mod, set `ALPHAPRISM_MOD_LIBS` to a local
directory containing the original FW 2.00 `libObj.so` and `viewUnified2.so`
and specify an output path, for example `bash build.sh /tmp/GalleryTouch.mod`.
With this variable set, the packer verifies the SHA-256 of both complete
libraries. The tests can then execute the original dispatcher tail.

Community contribution by `@reproducepark` to
[sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin).
See the project's [LICENSE](../../LICENSE) and [NOTICE](../../NOTICE).
