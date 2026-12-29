/* The zoom renderer and the widget dispatcher run on different threads.
 * Exchange only scalars. Never retain a pointer to a renderer stack frame. */
enum { OPEN_SCALE = 0, SCALE_IN = 1, SCALE_OUT = 2, SCALE_MAX = 4095 };

static inline uint32_t context_code(uint32_t status) {
    uint32_t mr = (status >> 24) & 7u;
    uint32_t mr2 = mr == 4u ? 3u : mr;
    return ((status >> 10) & 3u) | (mr2 << 2);
}

static void request_scale(uint32_t when, unsigned direction, unsigned percent) {
    volatile struct scale_control *z = &__smod_bss.scale;
    /* Low 12 bits hold percent, followed by direction (2 bits), WB/Movie/MR
     * context (4 bits) and 14 bits of time for compare/exchange. */
    uint32_t ctx = context_code(__smod_bss.status_at_press);
    uint32_t ticket = (when << 18) | (ctx << 14) | (direction << 12) | percent;
    __atomic_store_n(&z->sent_ms, when, __ATOMIC_RELAXED);
    __atomic_store_n(&z->request, ticket, __ATOMIC_RELEASE);
}

static int scale_expired(uint32_t ticket, uint32_t now) {
    uint32_t sent = __atomic_load_n(&__smod_bss.scale.sent_ms, __ATOMIC_RELAXED);
    uint32_t timeout = ticket & 0x3000u ? MAX_AGE : OPEN_MAX_MS;
    return (ticket >> 18) != (sent & 0x3fffu) || now - sent > timeout;
}

static int send_scale(uint32_t now, unsigned direction, uint32_t goal) {
    request_scale(now, direction, goal);
    if (post_key(direction == SCALE_IN ? ZOOM_IN : ZOOM_OUT))
        return 1;
    cancel_scale();
    return 0;
}

/* FW 2.00 local zoom calculation. In native mode the pixel reference
 * is populated before this record reaches the clipping calculation.
 * The explicit-rate initializer lacks that reference and leaves drag
 * deltas at zero. Keep the native reference, bounds and clip position. */
struct zoom_scale {
    uint8_t mode, reserved;
    uint16_t initial, reference, maximum, minimum, current;
    uint8_t steps, index, saved, padding;
    uint16_t first;
};
_Static_assert(sizeof(struct zoom_scale) == 18, "FW 2.00 zoom scale layout");

static unsigned nearest_level(unsigned percent, unsigned maximum) {
    /* The native wheel uses 1.1 ^ index. Preserve its nearest index so
     * changing back to the wheel after a pinch does not jump to 1:1. */
    uint32_t value = 10000, step = 0;
    while (step < maximum && value * 105 < percent * 10000) {
        value += value / 10;
        ++step;
    }
    return step;
}

void gt_apply_scale(struct zoom_scale *a, unsigned movement, unsigned shift) {
    volatile struct gesture *g = &__smod_bss;
    volatile struct scale_control *z = &g->scale;
    if (!__atomic_load_n(&g->enabled, __ATOMIC_ACQUIRE))
        return;
    uint32_t ticket = __atomic_load_n(&z->request, __ATOMIC_ACQUIRE);
    unsigned direction = (ticket >> 12) & 3;
    int opening = direction == OPEN_SCALE;
    int match = ticket && (opening ? movement == 1 && shift == 2 :
                           movement == direction && !shift);
    uint32_t status = word(gt_view + GT_PB_FLAGS);
    uint32_t reading = 0;
    if (foreground_flags(status) == 0x10010u && !byte(gt_view + GT_MOVIE_FLAG) &&
        a->mode == 1 && a->reference && a->minimum == 100 &&
        a->maximum >= 110 && a->maximum <= SCALE_MAX && a->current >= 100 &&
        a->current <= SCALE_MAX && a->steps && a->steps <= 48 && a->index <= a->steps) {
        uint32_t target = ticket & SCALE_MAX;
        if (match && target >= 100 &&
            ((ticket >> 14) & 0xfu) == context_code(status) &&
            (!opening || (a->current == a->first && a->initial == a->current)) &&
            !scale_expired(ticket, milliseconds()) &&
            __atomic_load_n(&z->request, __ATOMIC_ACQUIRE) == ticket) {
            if (target > a->maximum)
                target = a->maximum;
            if (opening)
                a->first = target;
            a->current = target;
            a->index = nearest_level(target, a->steps);
        }
        reading = (uint32_t)a->maximum << 16 | a->current;
    }
    /* Publish the frame before allowing another request. Invalid frames
     * consume a matching ticket without changing any native value. */
    __atomic_store_n(&z->reading, reading, __ATOMIC_RELEASE);
    if (match)
        __atomic_compare_exchange_n(&z->request, &ticket, 0, 0, __ATOMIC_RELEASE, __ATOMIC_RELAXED);
}

/* ViewZoomPb owns the list and the mode. Arm one request for a
 * verified pinch. Always pass Sony's exact original object through. */
void gt_initial(uint32_t zoom, uint32_t list, uint32_t mode, uint32_t rate) {
    volatile struct gesture *g = &__smod_bss;
    void (*add)(uint32_t, uint32_t, uint32_t) = (void *)(gt_view + GT_ADD_PARAM_ARM);
    if (__atomic_load_n(&g->enabled, __ATOMIC_ACQUIRE)) {
        uint32_t parent = g->opening_parent;
        g->opening_parent = g->low_zoom = 0;
        g->scale.view = 0;
        cancel_scale();
        __atomic_store_n(&g->scale.reading, 0, __ATOMIC_RELEASE);
        if (!rate && word(mode) == gt_view + GT_INT_VT &&
            word(mode + 16) >= 1 && word(mode + 16) <= 2) {
            g->scale.view = zoom;
            if (parent && initial_match(zoom, parent)) {
                g->low_zoom = zoom;
                request_scale(g->opening_ms, OPEN_SCALE, g->scale.first);
            }
        }
    }
    add(list, 0x102, mode);
}

/* Round starting magnification times current gap / original gap.
 * Bound the integer calculation without floating point or EABI helpers. */
static uint32_t scaled_gap(uint32_t span) {
    volatile struct scale_control *z = &__smod_bss.scale;
    uint32_t gap = z->gap;
    uint32_t product = z->base * span + gap / 2;
    uint32_t lo = 0, hi = SCALE_MAX + 1;
    while (lo + 1 < hi) {
        uint32_t mid = (lo + hi) / 2;
        if (mid * gap <= product)
            lo = mid;
        else
            hi = mid;
    }
    return lo;
}
