/* Adjustable zoom after Sony has entered the enlarged playback view.
 * SMNU index zero selects the Classic stepping algorithm. */
enum {
    FINE = 1, SMOOTH = 2, FAST = 3, REVERSE_SLOP = 6,
    FOLLOW_MS = 160, CONTROL_LIMIT = 32
};

static void pinch_start(volatile struct contacts *p, uint32_t span) {
    p->extreme = span;
    p->direction = 0;
    p->follow = p->previous = 0;
}

static int motion_pending(volatile struct contacts *p) {
    return p->dirty || (p->follow && p->view && p->slots == BOTH &&
                         (p->type == ZOOM || p->type == PHOTO));
}

/* One native key per eligible tick. Retain the sub-step distance, but
 * abandon unsent steps on reversal or after a short gap in fresh input.
 * No timers, extra wakeups, or commands after a finger has lifted. */
static void pinch_move(volatile struct contacts *p, uint32_t span, uint32_t now) {
    uint32_t step = p->mode == FINE ? 32 : p->mode == SMOOTH ? 20 : 14;
    uint32_t interval = p->mode == FINE ? 55 : p->mode == SMOOTH ? 30 : 22;
    if (now - p->last_ms > FOLLOW_MS) {
        p->span = span;
        pinch_start(p, span);
        return;
    }
    int drift = (int)span - (int)p->extreme;
    int direction = p->direction;
    if ((direction > 0 && drift < -REVERSE_SLOP) ||
        (direction < 0 && drift > REVERSE_SLOP)) {
        p->span = p->extreme;
        p->direction = direction = -direction;
    }
    if (!direction && magnitude(drift) > REVERSE_SLOP)
        p->direction = direction = drift > 0 ? 1 : -1;
    if ((direction > 0 && drift > 0) || (direction < 0 && drift < 0))
        p->extreme = span;

    int change = (int)span - (int)p->span;
    uint32_t travel = magnitude(change);
    if (travel < step)
        return;
    if (now - p->stepped < interval) {
        p->follow = 1;
        return;
    }
    if (!post_key(change > 0 ? ZOOM_IN : ZOOM_OUT)) {
        p->view = 0;
        return;
    }
    p->span = change > 0 ? p->span + step : p->span - step;
    p->stepped = now;
    ++p->steps;
    p->follow = travel >= 2 * step && p->steps < CONTROL_LIMIT;
}

/* Ratio keeps the initial gap across reversals. Allow only one pending
 * zoom operation at a time and never replay a backlog of distance. */
static void ratio_move(volatile struct contacts *p, uint32_t span, uint32_t now) {
    volatile struct scale_control *z = &__smod_bss.scale;
    if (now - p->last_ms > FOLLOW_MS)
        return;
    uint32_t request = __atomic_load_n(&z->request, __ATOMIC_ACQUIRE);
    if (request) {
        if (!scale_expired(request, now)) {
            p->follow = 1;
            return;
        }
        cancel_scale();
        if (!(request & 0x3000u)) {
            p->view = 0;
            return;
        }
    }
    uint32_t reading = __atomic_load_n(&z->reading, __ATOMIC_ACQUIRE);
    uint32_t current = reading & 65535, cap = reading >> 16;
    int first = !p->steps && z->view == __smod_bss.low_zoom;
    if (!current || p->view != z->view ||
        (first && current != z->first && current != cap)) {
        p->view = 0;
        return;
    }
    uint32_t goal = scaled_gap(span);
    if (goal <= 95 && p->widest >= span + 18) {
        p->view = 0;
        post_key(KEY_ENTER);
        return;
    }
    if (goal < 100)
        goal = 100;
    if (goal > cap)
        goal = cap;

    uint32_t speed = p->mode;
    uint32_t interval = !speed ? PINCH_MS : speed == FINE ? 55 : speed == SMOOTH ? 30 : 22;
    uint32_t threshold = !speed ? 8 : speed == FINE ? 4 : speed == SMOOTH ? 3 : 2;
    uint32_t difference = magnitude((int)goal - (int)current);
    if (!difference || (goal != 100 && goal != cap &&
        (difference * 100 < threshold * current || magnitude((int)span - (int)p->span) < 3)))
        return;
    if (first && interval < FIRST_ADJUST_MS)
        interval = FIRST_ADJUST_MS;
    if (now - p->stepped < interval) {
        p->follow = 1;
        return;
    }

    if (!send_scale(now, goal > current ? SCALE_IN : SCALE_OUT, goal)) {
        p->view = 0;
        return;
    }
    p->span = span;
    p->stepped = now;
    ++p->steps;
}
