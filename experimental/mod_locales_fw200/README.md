# α7C v0.4.0 / v0.5.1 插件菜单翻译 · English · 한국어

[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) · [LICENSE](../../LICENSE) · [NOTICE](../../NOTICE) · [Third-party notices](../../THIRD_PARTY_NOTICES.md)

仅供仍在使用 **v0.4.0 或 v0.5.1** 的 α7C 一代（ILCE-7C，固件 2.00）用户在本地生成英文或韩文插件。请勿与 v1.0 混用。v1.0 已提供[官方英文版](../../README_EN.md)。韩文版需要先将机身菜单语言设为 **한국어**。

| 模块 / Module | English | 한국어 | v0.4.0 | v0.5.1 |
| --- | --- | --- | :---: | :---: |
| `AspectCrop.mod` | Aspect Crop | 화면비와 자르기 | ✓ | ✓ |
| `LookPicker.mod` | Look Picker | 필터 선택 | ✓ | ✓ |
| `ShutterSound.mod` | Shutter Sound | 셔터음 | ✓ | ✓ |
| `ScreenCal.mod` | Screen Cal | 화면 색상 보정 | — | ✓ |

## Build locally

**Choose the version already installed on your card.** Keep these files off v1.0 cards. For v1.0, use the project's [official English edition](../../README_EN.md).

Run these commands from the repository root with Python 3.10+. The builder reads [the v0.5.1 originals](https://github.com/waisiwei17/sony-a7c-open-plugin/tree/v0.5.1/release/v0.3-sd-boot/sd_card_files/mods) from local Git history and verifies their SHA-256 hashes. The three shared inputs are identical in v0.4.0 and v0.5.1.

```sh
# English, four modules
python3 experimental/mod_locales_fw200/build_locales.py --version v0.5.1 --language en

# 한국어, 네 가지 모듈
python3 experimental/mod_locales_fw200/build_locales.py --version v0.5.1 --language ko

# v0.4.0, three modules per language
python3 experimental/mod_locales_fw200/build_locales.py --version v0.4.0
```

On Windows, use `py -3` or `python` in place of `python3`. Omitting `--language` builds both languages. Each output folder has its own `SHA256SUMS.txt`. Keep generated modules local and follow the project's [NOTICE](../../NOTICE).

For a shallow clone, fetch the original tag with `git fetch origin tag v0.5.1` if needed. For a source ZIP or an offline copy without Git, append `--source /path/to/original/mods` to the build command. Point it at the unchanged `mods/` folder from the matching [v0.4.0](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.4.0) or [v0.5.1](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.1) release.

## English setup

For a first-generation **ILCE-7C on FW 2.00** with SD-Boot already installed.

1. Wait for the camera to finish saving, then turn it off. Use a card reader to back up the entire `mods/` folder to a computer.
2. Copy the files from `dist/mod-locales/<version>/en/mods/` to the existing `SD:/mods/` folder. Replace only matching files. Keep `MenuTouchFull.mod` and other mods. Both languages use the same filenames, so choose one set.
3. Eject the card safely. Insert it with power off, remove the battery for at least 30 seconds, reinsert it, and power on. After 10–20 seconds open **MENU → Mods**.
4. To undo, restore the matching files from your backup and repeat the cold start.

## 한국어 적용 방법

SD 부팅 설정을 마친 **1세대 α7C(ILCE-7C), 펌웨어 2.00**에서 사용하세요. **v1.0에는 이 파일을 설치하지 마세요.** 먼저 카메라의 메뉴 언어를 **한국어**로 설정하세요. 한국어를 선택할 수 없으면 한글이 제대로 표시되지 않을 수 있습니다.

저장소를 ZIP으로 받았다면 위 명령 뒤에 `--source "원본 mods 폴더 경로"`를 붙이세요. 카드에 설치한 버전과 같은 버전의 원본 파일이 필요합니다.

1. 사진 저장이 끝나면 카메라 전원을 끄고 카드를 꺼냅니다. 카드의 `mods/` 폴더 전체를 컴퓨터에 백업합니다.
2. 위 명령에서 현재 버전을 선택합니다. 예를 들어 v0.4.0을 사용하면 `dist/mod-locales/v0.4.0/ko/mods/`의 파일 3개만 카드의 기존 `mods/` 폴더에 덮어씁니다. v0.5.1은 `dist/mod-locales/v0.5.1/ko/mods/`의 파일 4개를 사용합니다. `MenuTouchFull.mod`와 다른 플러그인은 그대로 둡니다.
3. 안전하게 꺼낸 카드를 전원이 꺼진 카메라에 넣습니다. 배터리를 빼고 30초 이상 기다렸다가 다시 끼운 뒤 전원을 켭니다. 10~20초 후 **MENU → Mods**에서 확인합니다.
4. 원래대로 돌아가려면 백업한 파일을 복원한 뒤 3단계를 반복합니다.

필터를 조정하면 이름 옆에 `*`가 붙습니다. `!`는 필터를 적용하지 못했을 때 표시됩니다. 사용자 지정 효과음은 화면에 순번까지 표시되므로 `01_fx.bin`처럼 확장자를 포함해 영문과 숫자 기준 9자 이내를 권장합니다.

## Verification and limits

Run the tests in a clone containing the v0.5.1 commit.

```sh
python3 experimental/mod_locales_fw200/test_locales.py
```

- [The catalog](labels.py) lists UTF-8 field sizes, original strings and both translations side by side. Seven offsets also serve as standalone labels inside longer strings. The builder checks these before updating the SMOD checksum.
- The Korean shutter title uses the adjacent status text's 78% scale in place of 90% to prevent clipped Hangul. Its 110 × 24 box stays in place. All other layout data is unchanged. Look Picker retains its conditional `*` (edited) and `!` (apply error) indicators.
- The tests rebuild all eight outputs in memory and compare their hashes with the builds checked in offline ARM simulation. They also check field boundaries, unmodified bytes, checksums, and the module set for each version.
- Separate ARM tests used simulated input and services with the FW 2.00 label renderer. All 426 English and 452 Korean layout cases fit on one line. The counts include sample messages and title boxes. The emulator and camera firmware are outside this contribution.
- These builds still need physical camera testing for display and touch, photos, filter processing and sound. Other language settings and long custom filenames or look names may render differently.
