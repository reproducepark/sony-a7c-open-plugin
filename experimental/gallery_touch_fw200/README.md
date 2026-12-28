# Gallery Touch for α7C FW 2.00

> **v1.2.0 Status**: Promoted to a **default pre-installed core plugin** in `sd-boot` / `all-mods` / `update-only` (contributed by `@reproducepark`, PR #20). It still starts **OFF** by default — enable it under `MENU → Mods → Gallery Touch → Mod Status → ON` when needed.  
> **v1.2.0 说明**：已自 `v1.2.0` 起纳入默认核心插件（随 `sd-boot` / `all-mods` / `update-only` 自动预装，致谢 `@reproducepark` PR #20），默认仍为 **关闭（OFF）**，按需在 `Mods` 页开启即可。

[GalleryTouch.mod](GalleryTouch.mod) lets you browse photos, select thumbnails
and zoom by touch on the **original Sony α7C (ILCE-7C) running firmware 2.00**.
It uses Sony's playback screens and zoom levels. It starts **OFF** and can
run alongside Menu Touch Full.

Use this mod only on the original α7C with firmware 2.00. Other firmware
versions, the α7C II and the α7CR are unsupported.

## Installation and removal

1. Check the firmware version under **MENU → Setup → Version**. Make sure
   [SD boot](../../README_EN.md) is already installed. Back up the card.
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
   wheel and its center button.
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
| Single photo | Double-tap or spread two fingers | Zoom in where you tapped or near the midpoint between your fingers |
| Single photo | Drag horizontally just above the bottom controls | Browse several photos without lifting your finger |
| Image index | Tap a thumbnail | Select it, or open it if already selected |
| Image index | Press and hold a thumbnail for 0.65–1.2 seconds, then release | Open the photo directly |
| Image index | Swipe vertically | Scroll through rows |
| Image index | Swipe horizontally | Change pages |
| Image index | Spread two fingers around a thumbnail, then lift both | Open the photo at the initial midpoint between your fingers |
| Enlarged photo | Spread two fingers to zoom in or pinch to zoom out | Adjust the zoom level, even with one finger held still |
| Enlarged photo | Drag one finger across the center | Pan around the photo |
| Enlarged photo | Drag one finger just inside the right edge | Drag up to zoom in or down to zoom out |
| Enlarged photo | Start with your fingers far apart and bring them almost together | Exit zoom |
| Movie | Tap Play or use the on-screen controls | Play, pause, seek or adjust the volume |

Choose **MENU → Playback → Image Index** to switch between **9 Images**
and **25 Images**.

If you use ScreenCal over a playback photo, a drag on a calibration slider
may also move the photo. Close the overlay before using playback gestures.

### Initial zoom

Spreading two fingers on a single photo starts at the same magnification
as Sony's double-tap zoom. The default can make the first jump feel large.

For a smaller first step, choose **MENU → Playback → [Enlarge Initial Mag.](https://helpguide.sony.net/ilc/2020/v1/en/contents/TP1000147682.html) → Previous Mag.**
Zoom out to the level you prefer before leaving the enlarged view. The
camera remembers the last level for both gestures. If you exit at high
magnification, the next zoom will also start high.

### Pinch speed

Select **Gallery Touch → Pinch speed** and press the center of the control
wheel to cycle through the settings. Pinch speed controls how quickly you
move through zoom levels once the photo is enlarged.

Start with **Smooth**. For the same finger movement, **Fine** moves through
fewer zoom levels and **Classic** moves through the fewest. Choose **Fast**
to cover more zoom levels with a shorter movement.

| Setting | Change in finger separation per step | Minimum time between steps |
| --- | ---: | ---: |
| Classic | 55 px | 90 ms |
| Fine | 32 px | 55 ms |
| Smooth (default) | 20 px | 30 ms |
| Fast | 14 px | 22 ms |

Distances refer to the change in the gap between your fingers on the
640 × 480 touch grid. The camera determines the available zoom levels
and how quickly the screen updates. Lifting either finger cancels any
remaining steps.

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

**On the camera.** An earlier build sometimes stopped responding after a
restart even though Mod Status showed ON. The 200H diagnostic build was
retested on an original ILCE-7C with firmware 2.00 and the English v1.0
SD loader. Photo navigation, DISP, touch selection in the 9- and 25-image
indexes and two-finger zoom worked. The tester also reported success
after using Fn, interrupting a gesture with MENU and switching Menu Touch
Full off and back on.

**Distributed build.** The supplied `GalleryTouch.mod` uses the same gesture
code with the diagnostic menu title disabled. Rebuilding the 200H source
with diagnostics off reproduced this file byte for byte. This exact
14,196-byte file passed 123 offline tests with the FW 2.00 library and
another run of the same 123 tests without it. Its SHA-256 before use is
`98a194f06906a2c8a590f45a227f3f584ce97dba7f54983e4b3975bd55be8649`.

**Firmware 2.00 emulator.** Tests used simulated touches and synthetic
photos. They identified two ways an earlier build could miss a swipe.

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
Exact zoom step counts and Rating, Rotate and Protect have only been
tested offline.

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
separate build. By default, the packer reads three instruction patterns
from the supplied mod and checks each against its expected SHA-256 digest.

To build without the supplied mod, set `ALPHAPRISM_MOD_LIBS` to a local
directory containing the original FW 2.00 `libObj.so` and specify an output
path, for example `bash build.sh /tmp/GalleryTouch.mod`. With this variable
set, the packer also verifies the entire library. When you run the tests
with the library available, they execute the original dispatcher tail.

Community contribution by `@reproducepark` to
[sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin).
See the project's [LICENSE](../../LICENSE) and [NOTICE](../../NOTICE).
