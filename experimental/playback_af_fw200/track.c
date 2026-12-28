#include "platform.h"

static int same(const char *a, const char *b) {
    while (*a && *a == *b) {
        ++a;
        ++b;
    }
    return *a == *b;
}

static unsigned settings(Playback *s) {
    return GET(&s->color) | ((unsigned)GET(&s->orientation) << 8);
}

/* A failed restore must not free the old coordinates for a new photo. */
static int hide(Playback *s) {
    if (!s->shown)
        return 1;
    PaPair pair;
    if (!pa_discover(&s->bus, &pair))
        return 0;
    unsigned ok = 1;
    for (unsigned i = 0; i < PA_N; ++i)
        ok &= pa_draw(&s->bus, &s->shape, &s->layers[i], pair.base[i], 0);
    if (ok) {
        st_zero(s->layers, sizeof(s->layers));
        s->shown = 0;
    }
    return ok;
}

void pa_clear(Playback *s) {
    if (hide(s))
        s->shape.count = 0;
    s->pending = 0;
    s->current[0] = 0;
}

void pa_tick(Playback *s) {
    char path[PA_PATH];
    unsigned choice = settings(s);
    if ((choice & ~0x101u) || !pa_selected(&s->bus, path)) {
        pa_clear(s);
        return;
    }
    if (choice != s->choice || !same(path, s->current)) {
        pa_clear(s);
        if (s->shown)
            return;
        st_copy(s->current, path, st_len(path, PA_PATH - 1) + 1);
        s->choice = choice;
        s->pending = 3;
        return; /* require the same selection on consecutive polls */
    }
    if (s->pending) {
        StPhoto photo;
        StRect rect;
        int result = pa_read(s, path, &photo);
        if (!result && --s->pending)
            return;
        s->pending = 0;
        if (result != 1 || !st_frame(&photo, ST_PHOTO, choice & 256 ? 1 : 0, 0, 1, &rect) ||
            !pa_shape(&s->shape, &rect, choice & 1 ? PA_YELLOW : PA_GREEN))
            return;
    }
    if (!s->shape.count)
        return;
    PaPair pair;
    if (!pa_discover(&s->bus, &pair))
        return;
    /* File I/O and map enumeration may have outlived the original photo. */
    if (!GET(&s->running) || settings(s) != choice || !pa_selected(&s->bus, path) ||
        !same(path, s->current) || !pa_photo(&s->bus)) {
        pa_clear(s);
        return;
    }
    s->shown = 1;
    for (unsigned i = 0; i < PA_N; ++i)
        if (!pa_draw(&s->bus, &s->shape, &s->layers[i], pair.base[i], 1)) {
            pa_clear(s);
            return;
        }
}
