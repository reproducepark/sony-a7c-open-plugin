/* Optional outer strip for the ordinary still-image index.
 *
 * At the rim the FW 2.00 guest supplied LCD positions but marked even
 * the first point as released. These points must never feed the normal
 * mouse or contact paths. In Wide mode accept only a short stationary
 * sequence, or a sustained vertical movement, on the left sidebar.
 * No individual release is actionable. */
enum { EDGE_QUIET = 100, EDGE_GUARD = 210, EDGE_SLOP = 9 };

void gt_panel_sample(uint32_t source, const uint32_t *point) {
    volatile struct gesture *g = &__smod_bss;
    if (!__atomic_load_n(&g->enabled, __ATOMIC_ACQUIRE) || g->wide_edge != 1 ||
        foreground_flags(word(gt_view + GT_PB_FLAGS)) != 0x10030u)
        return;
    volatile struct edge_track *e = &g->edge;
    uint32_t xy = point[1], x = xy >> 16, y = xy & 65535;
    uint32_t n = __atomic_load_n(&e->produced, __ATOMIC_RELAXED);
    uint32_t pending = n - __atomic_load_n(&e->consumed, __ATOMIC_ACQUIRE);
    if (point[0] != 0x06000001 || point[2] || (point[3] & 65535) ||
        byte(source + 0x20) || byte(source + 0x32) != 1 ||
        x >= 39 || !page_strip(x, y) || pending >= EDGE_SAMPLES) {
        __atomic_store_n(&e->cancelled, 1, __ATOMIC_RELEASE);
        return;
    }
    volatile struct sample *s = &e->samples[n % EDGE_SAMPLES];
    s->xy = xy;
    s->kind = point[3] >> 16;
    s->ms = milliseconds();
    __atomic_store_n(&e->produced, n + 1, __ATOMIC_RELEASE);
    if (!pending)
        wake_ui();
}

static void clear_edge(void) {
    volatile struct edge_track *e = &__smod_bss.edge;
    e->view = e->blocked = 0;
    uint32_t end = __atomic_load_n(&e->produced, __ATOMIC_ACQUIRE);
    __atomic_store_n(&e->consumed, end, __ATOMIC_RELEASE);
    __atomic_store_n(&e->cancelled, 0, __ATOMIC_RELEASE);
}

static void stop_edge(volatile struct edge_track *e, uint32_t now) {
    e->view = 0;
    e->blocked = 1;
    e->quiet_since = now;
}

static void edge_position(volatile struct edge_track *e, struct sample s, uint32_t now) {
    volatile struct gesture *g = &__smod_bss;
    uint32_t x = s.xy >> 16, y = s.xy & 65535;
    /* A stopped batch may contain reports older than quiet_since. */
    if (e->blocked && (now - e->quiet_since < EDGE_GUARD ||
                       s.ms - e->quiet_since < EDGE_GUARD)) {
        e->quiet_since = now;
        return;
    }
    e->blocked = 0;
    if (now - s.ms > MAX_AGE || !touch_enabled()) {
        stop_edge(e, now);
        return;
    }
    /* A quiet UI loop may not have delivered an idle tick to expire
     * the preceding sequence. Never pair a new point with that one. */
    if (e->view && s.ms - e->last > TAP_MS)
        e->view = 0;
    if (!e->view) {
        struct grid grid;
        begin_status();
        uint32_t v = playback();
        if (!v || context(v) != INDEX || !read_grid(v, &grid))
            return;
        g->drag.coast_view = g->drag.retry = 0;
        e->view = v;
        e->grid = grid;
        e->start = e->last = s.ms;
        e->origin = e->previous = s.xy;
        e->stamp = s.kind;
        e->key = e->steps = 0;
        e->points = 1;
        e->mark = y;
        e->tap = sidebar_key(x, y);
        return;
    }
    if (s.ms - e->start > DRAG_MS ||
        magnitude((int)y - (int)(e->previous & 65535)) > MAX_STEP ||
        magnitude((int)x - (int)(e->origin >> 16)) >= TRACK_DRIFT ||
        playback() != e->view || context(e->view) != INDEX) {
        stop_edge(e, now);
        return;
    }
    if (s.kind == e->stamp)
        return;
    e->last = s.ms;
    e->stamp = s.kind;
    e->previous = s.xy;
    ++e->points;
    if (magnitude((int)x - (int)(e->origin >> 16)) > EDGE_SLOP ||
        magnitude((int)y - (int)(e->origin & 65535)) > EDGE_SLOP || e->tap != sidebar_key(x, y))
        e->tap = 0;

    int delta = (int)y - (int)e->mark;
    if (e->points < 3 || magnitude(delta) < PAGE_STEP || e->steps >= PAGE_LIMIT ||
        (e->steps && s.ms - e->stepped < PAGE_MS))
        return;
    uint32_t key = delta < 0 ? KEY_UP : KEY_DOWN;
    int result = step_page(e->view, &e->grid, e->key, key);
    if (result < 0)
        stop_edge(e, now);
    else if (result > 0) {
        e->mark = y;
        e->stepped = s.ms;
        e->key = key;
        ++e->steps;
    }
}

static void drain_edge(int normal_input) {
    volatile struct gesture *g = &__smod_bss;
    volatile struct edge_track *e = &g->edge;
    uint32_t n = __atomic_load_n(&e->consumed, __ATOMIC_RELAXED);
    uint32_t end = __atomic_load_n(&e->produced, __ATOMIC_ACQUIRE);
    int cancel = __atomic_exchange_n(&e->cancelled, 0, __ATOMIC_ACQ_REL);
    if (!cancel && n == end && !e->view)
        return;
    uint32_t now = milliseconds();
    if (cancel || normal_input || g->view || g->pair.slots || end - n > EDGE_SAMPLES) {
        stop_edge(e, now);
        n = end;
    }
    for (; n != end; ++n)
        edge_position(e, e->samples[n % EDGE_SAMPLES], now);
    __atomic_store_n(&e->consumed, n, __ATOMIC_RELEASE);
    if (!e->view)
        return;
    /* A stationary tap can produce exactly two identical positions.
     * Process that pair on arrival. The next idle tick may be hundreds
     * of milliseconds later. Allow slight jitter only after a quiet gap. */
    int repeated = e->points == 2 && e->previous == e->origin;
    if (!repeated && now - e->last < EDGE_QUIET)
        return;
    uint32_t elapsed = e->last - e->start;
    if (e->tap && e->points >= 2 && elapsed >= 25 && elapsed <= TAP_MS &&
        now - e->last <= MAX_AGE && touch_enabled() &&
        !__atomic_load_n(&e->cancelled, __ATOMIC_ACQUIRE) &&
        __atomic_load_n(&e->produced, __ATOMIC_ACQUIRE) == end) {
        struct grid grid = e->grid;
        if (confirmed(e->view, &grid, grid.selected) && context(e->view) == INDEX)
            sidebar(e->view, &grid, e->tap);
        stop_edge(e, e->last);
    } else if (now - e->last > (e->tap ? TAP_MS : MAX_AGE)) {
        stop_edge(e, e->last);
    }
}
