/* ILCE-7C FW 2.00 playback view IDs and library-relative offsets.
 * Subset of the Gallery Touch definitions (sony-a7c-open-plugin PR #20).
 * Thumb function pointers include bit 0. */
#ifndef PLAYBACK_AF_FIRMWARE_H
#define PLAYBACK_AF_FIRMWARE_H
#define PA_PHOTO_ID            0xb8
#define PA_BASE_FIRST_ID       0x9b
#define PA_BASE_LAST_ID        0x9f
#define PA_BASE_EXTRA_ID       0xbe

/* libObj.so */
#define PA_VIEW_MANAGER        0x1488fdc

/* viewUnified2.so */
#define PA_PB_FLAGS            0x0d2ea28
#define PA_MOVIE_FLAG          0x0d2e9d0
#define PA_SPECIAL_FLAG        0x0d2e9e8
#define PA_PHOTO_VT            0x0b14698
#define PA_PHOTO_ACTIVE        0x0300809
#define PA_PHOTO_POSTER        0x03000f1

#endif
