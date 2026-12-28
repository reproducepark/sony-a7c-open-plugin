#include "platform.h"

/* The playback parent remains allocated under dialogs, zoom, and the
 * index. Check the entire view stack before accepting a single photo. */
static int normal_flags(void) {
    return (WORD(pa_view + PA_PB_FLAGS) & ~(0x20000u | 0x400u)) == 0x10010u &&
           !BYTE(pa_view + PA_MOVIE_FLAG) && !BYTE(pa_view + PA_SPECIAL_FLAG);
}

int pa_photo(PaBus *bus) {
    if (!normal_flags())
        return 0;
    uint32_t manager = WORD(pa_obj + PA_VIEW_MANAGER);
    uint32_t header[9], rows[128][4], obj[10];
    if ((manager & 3) || !pa_copy(bus, header, manager, sizeof(header)))
        return 0;
    unsigned count = header[0], table = header[8], photo = 0;
    if (!count || count > 128 || (table & 3) ||
        !pa_copy(bus, rows, table, count * sizeof(rows[0])))
        return 0;
    for (unsigned i = 0; i < count; ++i) {
        unsigned ptr = rows[i][1], id = rows[i][2];
        if (!ptr || id == 0x33 || id == PA_BASE_EXTRA_ID ||
            (id >= PA_BASE_FIRST_ID && id <= PA_BASE_LAST_ID))
            continue;
        if (id != PA_PHOTO_ID || photo || (ptr & 3))
            return 0;
        photo = ptr;
    }
    if (!photo || !pa_copy(bus, obj, photo, sizeof(obj)) ||
        obj[0] != pa_view + PA_PHOTO_VT || obj[6] != PA_PHOTO_ID ||
        obj[9] != manager || manager != WORD(pa_obj + PA_VIEW_MANAGER) || !normal_flags())
        return 0;
    return (obj[1] == 5 && obj[8] == pa_view + PA_PHOTO_ACTIVE) ||
           (obj[1] == 3 && obj[8] == pa_view + PA_PHOTO_POSTER);
}

/* ACT_FolderView supplies the DCF folder and filename. The visible
 * playback position and the last file prefetched are not file IDs. */
static unsigned field(unsigned request, unsigned key, char *out, unsigned cap) {
    uint32_t list[5];
    unsigned n = 0;
    SONY(pa_view, 0x1869c4, void, void *, unsigned)(list, 0);
    if (SONY(pa_view, 0x185984, int, unsigned, unsigned, void *, void *)(
            233, request, list, NULL)) {
        void *value = SONY(pa_view, 0x230f75, void *, void *, unsigned)(list, key);
        if (value) {
            const char *str = SONY(pa_view, 0x230f6d, const char *, void *)(value);
            if (str) {
                unsigned len = st_len(str, cap);
                if (len && len < cap) {
                    st_copy(out, str, len + 1);
                    n = len;
                }
            }
        }
    }
    SONY(pa_view, 0x186224, void, void *)(list);
    return n;
}

static unsigned drive(void) {
    return SONY(pa_fs, 0x18d51, unsigned, const char *)("/dev/mmca");
}

int pa_selected(PaBus *bus, char *path) {
    if (!pa_photo(bus))
        return 0;
    unsigned letter = drive();
    if (letter < 'A' || letter > 'Z')
        return 0;
    st_copy(path, "A:\\DCIM\\", 9);
    path[0] = (char)letter;
    if (field(0xd03, 0x11fffe27, path + 8, 9) != 8 ||
        field(0xd02, 0x11fffe26, path + 17, PA_PATH - 17) < 5)
        return 0;
    path[16] = '\\';
    return st_photo_path(path);
}

/* The only Sony file calls are get-drive, open with mode 1 (read),
 * read at most 128 KiB from the beginning and close, even on short I/O. */
int pa_read(Playback *s, const char *path, StPhoto *meta) {
    uint32_t handle = 0;
    unsigned type = st_photo_path(path);
    if (!type || (unsigned char)*path != drive() ||
        SONY(pa_fs, 0x1e411, int, const char *, uint32_t *, int)(path, &handle, 1))
        return 0;
    uint8_t *head = (uint8_t *)(((uintptr_t)s->head + 63u) & ~63u);
    int n = SONY(pa_fs, 0x18f1d, int, unsigned, void *, int)(handle, head, ST_HEAD);
    int rc = SONY(pa_fs, 0x18e55, int, unsigned)(handle);
    if (rc || n <= 0 || n > ST_HEAD)
        return 0;
    return pa_focus(head, n, type, meta) ? 1 : -1;
}
