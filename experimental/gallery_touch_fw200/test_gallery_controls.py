"""Run the new FW 2.00 hook ABIs and gestures against the shipped Thumb code."""

import struct
import unittest

from unicorn import arm_const as arm

import test_gestures as gestures
from test_gallery_touch import (
    DOWN, ENTER, FOLDER_LIST, INDEX, MANAGER, MOD, PHOTO, R, SIDEBAR, STACK, STOP,
    SYSTEM, TABLE, UP, WIDGET, ZOOM_IN, Payload, stock_tail,
)

MODE, RATE, LIST, POINT, SOURCE = range(0x41D000, 0x41D500, 0x100)


class ControlPayload(Payload):
    def __init__(self, case):
        super().__init__(case)
        self.position_widget()
        self.methods([(R.ADD_PARAM_ARM, "param_add")])
        self.activated, self.params = [], []
        self.put(PHOTO + 0x198, 28, 32)
        self.put(SOURCE + 0x30, 0x10000)
        self.call(self.on, 1)

    def preferences(self, *, speed=2, double_off=0, native=0, wide=0):
        self.uc.mem_write(self.bss + 12, bytes((speed, double_off, native, wide)))

    def native_call(self, operation, a, b, c):
        if operation == "position":
            self.case.assertEqual(self.uc.reg_read(arm.UC_ARM_REG_R3), 1)
            self.activated.append((a, b, struct.unpack("<ff", self.uc.mem_read(c, 8))))
            return 0x12345678
        if operation == "param_add":
            self.case.assertEqual(a, LIST)
            self.params.append((b, c, self.get(c + 16)))
            return 1
        return super().native_call(operation, a, b, c)

    def enter(self, entry, stop, regs, unwind=False):
        u = self.uc
        saved = {reg: 0xA1000000 + reg for reg in range(arm.UC_ARM_REG_R4, arm.UC_ARM_REG_R11 + 1)}
        if not unwind:
            saved.update(regs)
        for reg, value in {**saved, **regs}.items():
            u.reg_write(reg, value)
        sp = STACK - 160
        if unwind:
            self.put(sp - 24, *list(saved.values())[:5], STOP | 1)
        u.reg_write(arm.UC_ARM_REG_SP, sp - (24 if unwind else 0))
        u.reg_write(arm.UC_ARM_REG_LR, STOP | 1)
        u.emu_start(entry | 1, stop, count=20000)
        self.case.assertEqual(u.reg_read(arm.UC_ARM_REG_PC), stop)
        self.case.assertEqual(u.reg_read(arm.UC_ARM_REG_SP), sp)
        for reg, value in saved.items():
            self.case.assertEqual(u.reg_read(reg), value)
        return u.reg_read(arm.UC_ARM_REG_R0)

    def double(self, action):
        self.put(WIDGET + 0x5C0, action)
        self.uc.mem_write(POINT, struct.pack("<ff", 297, 234))
        return self.enter(self.view + R.DOUBLE_CASE, STOP,
                          {arm.UC_ARM_REG_R4: WIDGET, arm.UC_ARM_REG_R5: POINT}, unwind=True)

    def zoom_request(self, *, original=1, source=0x68, explicit=0, vt=None):
        self.put(MODE, self.view + R.INT_VT if vt is None else vt, 0, 0, 0, original)
        self.put(INDEX + 0x15C, source)
        entry = self.view + R.ZOOM_INIT
        self.enter(entry, entry + 12, {arm.UC_ARM_REG_R4: INDEX, arm.UC_ARM_REG_R5: MODE,
                                      arm.UC_ARM_REG_R6: explicit, arm.UC_ARM_REG_R8: LIST})

    def scale(self, move=1, shift=2, **fields):
        # Native stack immediately after zoom calculation on a synthetic still.
        values = dict(mode=1, reserved=0, initial=937, reference=937, maximum=1874,
                      minimum=100, current=937, steps=31, index=24, saved=0, pad=0, first=937)
        self.case.assertFalse(fields.keys() - values.keys())
        values.update(fields)
        fmt = struct.Struct("<BB5H4BH")
        u = self.uc
        sp = STACK - 512
        frame = sp + 64
        u.mem_write(sp, b"\xA5" * 384)
        u.mem_write(frame + 0x84, fmt.pack(*values.values()))
        u.mem_write(frame + 0xAA, bytes([shift, move]))
        u.mem_write(frame + 28, bytes(range(32)))
        before = bytes(u.mem_read(sp, 384))
        saved = {arm.UC_ARM_REG_R4: 0x104000, arm.UC_ARM_REG_R5: frame + 28,
                 arm.UC_ARM_REG_R6: sp, arm.UC_ARM_REG_R7: frame, arm.UC_ARM_REG_R8: frame + 0x84,
                 arm.UC_ARM_REG_R9: 0xABCD, arm.UC_ARM_REG_R10: 0xFFFF, arm.UC_ARM_REG_R11: 133,
                 arm.UC_ARM_REG_LR: STOP | 1, arm.UC_ARM_REG_SP: sp}
        for reg, value in saved.items():
            u.reg_write(reg, value)
        entry = self.obj + R.ZOOM_SCALE
        u.emu_start(entry | 1, entry + 14, count=20000)
        self.case.assertEqual(u.reg_read(arm.UC_ARM_REG_PC), entry + 14)
        for reg, value in saved.items():
            update = 32 if reg in (arm.UC_ARM_REG_R5, arm.UC_ARM_REG_R6) else 0
            self.case.assertEqual(u.reg_read(reg), value + update)
        after = bytes(u.mem_read(sp, 384))
        output = dict(zip(values, fmt.unpack_from(after, 64 + 0x84)))
        # Only the native argument copies and three scale fields may change.
        expected = bytearray(before)
        expected[:32] = bytes(range(32))
        struct.pack_into("<I", expected, 64 + 24, output["current"])
        for name in ("current", "index", "first"):
            values[name] = output[name]
        fmt.pack_into(expected, 64 + 0x84, *values.values())
        self.case.assertEqual(after, expected)
        return output

    def panel(self, x=28, y=78, *, ms=50, stamp=None, phase=0, lane=0, code=0x6000001, drain=True):
        self.clock = (self.clock + ms) & 0xFFFFFFFF
        stamp = (self.clock & 65535) if stamp is None else stamp
        frame = STACK - 144
        self.put(frame + 64, code, x << 16 | y, phase, stamp << 16 | lane)
        before = bytes(self.uc.mem_read(frame + 64, 16))
        entry = self.obj + R.PANEL_SAMPLE
        self.enter(entry, entry + 14, {arm.UC_ARM_REG_R4: SOURCE, arm.UC_ARM_REG_R7: frame})
        self.case.assertEqual(bytes(self.uc.mem_read(frame + 64, 16)), before)
        self.case.assertEqual(self.get(frame + 100), lane & 15)
        self.case.assertEqual(self.uc.reg_read(arm.UC_ARM_REG_R0), 0x7B80CF)
        self.case.assertEqual(self.uc.reg_read(arm.UC_ARM_REG_R1), 0xFFFFFFFF)
        self.case.assertEqual(self.uc.reg_read(arm.UC_ARM_REG_R3), lane & 15)
        if drain:
            self.drain()

    def wait(self, ms):
        self.clock = (self.clock + ms) & 0xFFFFFFFF
        self.drain()


class Controls(unittest.TestCase):
    start = gestures.Gestures.start
    pair = gestures.Gestures.pair
    emit = gestures.Gestures.emit
    lift = gestures.Gestures.lift

    @classmethod
    def setUpClass(cls):
        cls.payload, cls.tail = MOD.read_bytes(), stock_tail()

    def test_original_double_tap_and_return_stack(self):
        for action in (0x38, 0x33, 0x11012004):
            m = ControlPayload(self)
            if action == 0x33:
                m.zoom()
            self.assertEqual(m.double(action), 0x12345678)
            self.assertEqual(m.activated, [(WIDGET, action, (297.0, 234.0))])

    def test_disable_photo_and_zoom_actions_only(self):
        for action in (0x38, 0x33):
            m = ControlPayload(self)
            if action == 0x33:
                m.zoom()
            m.preferences(double_off=1)
            m.double(action)
            self.assertFalse(m.activated)
            m.double(0x38 if action == 0x33 else 0x33)
            m.double(0x37)
            m.put(TABLE + 8, 0x28)
            m.double(action)
            m.put(TABLE + 8, R.BASE_FIRST_ID)
            m.call(m.off, 0)
            m.double(action)
            self.assertEqual(len(m.activated), 4)

    def test_double_not_filtered_for_inactive_widget_or_invalid_option(self):
        for reason in ("touch", "widget", "invalid", "overlay", "movie"):
            m = ControlPayload(self)
            m.preferences(double_off=1)
            if reason == "touch":
                m.touch = 0
            elif reason == "widget":
                m.put(WIDGET, 0)
            elif reason == "invalid":
                m.preferences(double_off=3)
            elif reason == "overlay":
                m.put(m.status, 0x30012)
            else:
                m.put(m.view + R.MOVIE_FLAG, 1)
            self.assertEqual(m.double(0x38), 0x12345678)

    def opening(self, **settings):
        m = ControlPayload(self)
        m.preferences(**settings)
        m.put(SYSTEM + 0x4B0, 1)
        self.start(m, 240, 400)
        self.pair(m, 204, 436)
        self.assertEqual(m.activated, [(WIDGET, 0x38, (320, 235))])
        self.assertFalse(m.keys)
        return m

    def test_low_start_independent_of_double_and_preference(self):
        for disabled in (0, 1):
            for original in (0, 1, 2):
                m = self.opening(double_off=disabled)
                m.zoom()
                m.zoom_request(original=original)
                self.assertEqual(m.params, [(0x102, MODE, original)])
                entry = m.scale()
                self.assertEqual(entry["current"], 100 if original else 937)
                self.assertEqual(entry["reference"], 937)
                self.assertEqual(m.scale()["current"], 937)
                m.zoom_request(original=original)
                self.assertEqual(m.params[1:], [(0x102, MODE, original)])
                self.assertEqual(m.scale()["current"], 937)
                self.assertFalse(m.keys)

    def test_safe_native_passthrough(self):
        for reason in ("native", "invalid", "normal", "wrong_source", "existing", "bad_mode", "vtable",
                       "overlay", "old", "new_finger", "touch", "off", "reopen", "double",
                       "different_parent", "layout", "unavailable", "movie_flag", "menu", "non_native"):
            with self.subTest(reason=reason):
                m = ControlPayload(self) if reason == "normal" else self.opening(
                    native={"native": 1, "invalid": 255}.get(reason, 0))
                opts = {}
                if reason == "new_finger":
                    self.lift(m, 204, 436)
                    self.emit(m, 0, 1, 244)
                if reason == "double":
                    m.double(0x38)
                m.zoom()
                if reason == "wrong_source":
                    opts["source"] = 0x69
                elif reason == "existing":
                    opts["explicit"] = RATE
                elif reason == "bad_mode":
                    opts["original"] = 9
                elif reason == "vtable":
                    opts["vt"] = 0
                elif reason == "overlay":
                    m.put(TABLE + 8, 0x28)
                elif reason == "old":
                    m.clock += 1000
                elif reason == "touch":
                    m.touch = 0
                elif reason in ("off", "reopen"):
                    m.call(m.off, 0)
                    if reason == "reopen":
                        m.call(m.on, 1)
                elif reason == "different_parent":
                    m.put(TABLE + 20, PHOTO + 0x800)
                elif reason == "layout":
                    m.put(INDEX + 0x28, 0)
                elif reason == "unavailable":
                    m.put(MANAGER, 129)
                elif reason == "movie_flag":
                    m.put(m.status, 0x30810)
                elif reason == "menu":
                    m.put(m.status, 0x30012)
                elif reason == "non_native":
                    opts["original"] = 0
                m.zoom_request(**opts)
                self.assertEqual(m.params, [(0x102, MODE, opts.get("original", 1))])
                self.assertEqual(m.scale()["current"], 937)

    def test_no_queued_zoom_out_keys_on_fast_lift(self):
        m = self.opening()
        self.lift(m, 204, 436)
        m.zoom()
        m.zoom_request()
        self.assertEqual(m.params, [(0x102, MODE, 1)])
        self.assertEqual(m.scale()["current"], 100)
        m.wait(150)
        self.assertEqual(m.keys, [])

    def test_first_live_motion_is_retained_only_for_low(self):
        for native in (0, 1):
            m = self.opening(native=native)
            m.zoom()
            m.zoom_request()
            self.assertEqual(m.scale()["current"], 937 if native else 100)
            self.pair(m, 176, 464)
            m.wait(31)
            m.wait(31)
            self.assertEqual(m.keys, [] if native else [ZOOM_IN, ZOOM_IN])
            self.lift(m, 176, 464)
            m.wait(140)
            self.assertLessEqual(len(m.keys), 2)

    def board(self, side=3, *, wide=0):
        m = ControlPayload(self)
        m.index(side)
        m.put(WIDGET + 0x850, 64)
        m.preferences(wide=wide)
        return m

    def test_arrow_gap_drag_tracks_only_confirmed_pages(self):
        for side in (3, 5):
            for y0, sign, key in [(125, 1, DOWN), (340, -1, UP)]:
                m = self.board(side)
                m.raw(1, 48, y0)
                m.clock += 160
                m.raw(gestures.SLIDE, 47, y0 + sign * 76)
                self.assertEqual((m.keys, m.focus_id), ([key], SIDEBAR))
                m.clock += 155
                m.raw(gestures.SLIDE, 47, y0 + sign * 151)
                self.assertEqual(m.keys, [key])
                m.put(WIDGET + 0x4AC, 23 + sign * side)
                m.clock += 50
                m.raw(gestures.SLIDE, 47, y0 + sign * 165)
                self.assertEqual(m.keys, [key, key])
                m.raw(0, 45, y0 + sign * 165)
                m.wait(200)
                self.assertEqual(m.keys, [key, key])

    def test_drag_stops_at_each_end_even_on_short_last_page(self):
        for side, total in ((3, 12), (5, 8)):
            for wide in (0, 1):
                for direction in (-1, 1):
                    with self.subTest(side=side, wide=wide, direction=direction):
                        m = self.board(side, wide=wide)
                        m.put(WIDGET + 0x850, total)
                        last = total - side
                        start = 3 if direction < 0 else last - 3
                        m.put(WIDGET + 0x4AC, start)
                        action = UP if direction < 0 else DOWN
                        y = 345 if direction < 0 else 120
                        for i in range(7):
                            if i == 3:
                                self.assertEqual(m.keys, [action])
                                m.put(WIDGET + 0x4AC, 0 if direction < 0 else last)
                            pos = y + i * 38 * direction
                            if wide:
                                m.panel(y=pos, ms=93)
                            else:
                                m.clock += 93
                                m.raw(gestures.SLIDE if i else 1, 46, pos)
                        if not wide:
                            m.raw(0, 46, pos)
                        m.wait(310)
                        self.assertEqual(m.keys, [action])

    def test_no_scroll_past_boundary_or_with_unknown_line_count(self):
        for first, total, dy in ((0, 8, -1), (3, 8, 1), (0, 5, 1), (0, 3, 1),
                                 (23, 0, 1), (23, 0xFFFFFFFF, 1), (9, 8, -1)):
            with self.subTest(first=first, total=total, dy=dy):
                m = self.board(5)
                m.put(WIDGET + 0x4AC, first)
                m.put(WIDGET + 0x850, total)
                m.raw(1, 46, 230)
                m.raw(gestures.SLIDE, 46, 230 + 104 * dy)
                m.raw(0, 46, 230 + 104 * dy)
                self.assertFalse(m.keys or m.selections)

    def test_arrow_taps_keep_native_wrap_behavior(self):
        for first, y, key in ((0, 77, UP), (3, 381, DOWN)):
            m = self.board(5)
            m.put(WIDGET + 0x4AC, first)
            m.put(WIDGET + 0x850, 8)
            m.tap(46, y)
            self.assertEqual(m.keys, [key])

    def test_sidebar_no_swipe_to_open_and_no_coasting(self):
        for side in (3, 5):
            m = self.board(side)
            m.raw(1, 51, 236)
            for i in range(1, 7):
                m.clock += 39
                m.raw(gestures.SLIDE, 48, 236 - i * 28)
            m.raw(0, 48, 68)
            m.put(WIDGET + 0x4AC, 23 - side)
            m.wait(140)
            m.wait(180)
            self.assertEqual(m.keys, [UP])
            m.tap(49, 217)
            self.assertEqual(m.keys, [UP, ENTER])

    def test_sidebar_aborts_on_changed_focus_grid_or_input(self):
        for reason in ("dialog", "change", "missing", "jump", "disabled", "tile", "second", "protect"):
            with self.subTest(reason=reason):
                m = ControlPayload(self)
                if reason == "protect":
                    m.editor("protect_grid")
                else:
                    m.index()
                m.raw(1, 49, 80)
                if reason == "dialog":
                    m.put(TABLE + 8, 0x28)
                elif reason == "change":
                    m.selected = 4
                elif reason == "missing":
                    m.accept_selection = False
                elif reason == "jump":
                    m.put(WIDGET + 0x4AC, 99)
                elif reason == "disabled":
                    m.touch = 0
                elif reason == "second":
                    self.emit(m, 1, 1, 424, 84, mask=2)
                m.raw(gestures.SLIDE, 66 if reason == "tile" else 48, 179)
                m.raw(0, 48, 179)
                self.assertEqual(m.keys, [])

    def test_panel_frame_and_tap_quiet_period(self):
        for side in (3, 5):
            for y, action in ((76, UP), (220, ENTER), (388, DOWN)):
                m = self.board(side, wide=1)
                m.panel(y=y)
                m.panel(y=y + 1, ms=48)
                m.wait(95)
                self.assertFalse(m.keys)
                m.wait(6)
                self.assertEqual((m.keys, m.focus_id), ([action], SIDEBAR))
                m.wait(230)
                self.assertEqual(m.keys, [action])

    def test_exact_pair_does_not_wait_for_a_late_idle_tick(self):
        for side in (3, 5):
            for drain in (True, False):
                m = self.board(side, wide=1)
                m.panel(drain=drain)
                self.assertFalse(m.keys)
                m.panel(ms=65)
                self.assertEqual((m.keys, m.focus_id), ([UP], SIDEBAR))
                m.panel(ms=14)
                m.wait(660)
                self.assertEqual(m.keys, [UP])
                m.panel(y=380)
                m.panel(y=380)
                self.assertEqual(m.keys, [UP, DOWN])

    def test_queued_pair_revalidates_before_dispatch(self):
        for reason in ("menu", "jump", "ordinary", "late", "release", "touch_off"):
            with self.subTest(reason=reason):
                m = self.board(wide=1)
                m.panel()
                m.panel(drain=False)
                if reason == "menu":
                    m.put(m.status, 0x30032)
                elif reason == "jump":
                    m.put(WIDGET + 0x4AC, 25)
                elif reason == "ordinary":
                    m.panel(x=51, phase=1, drain=False)
                elif reason == "release":
                    m.panel(x=460, drain=False)
                elif reason == "touch_off":
                    m.touch = 0
                m.wait(270 if reason == "late" else 1)
                self.assertFalse(m.keys or m.selections)

    def test_wide_is_opt_in_and_never_synthesizes_contacts(self):
        for wide in (0, 1, 2):
            m = self.board(wide=wide)
            m.panel()
            m.wait(120)
            self.assertEqual((m.keys, m.records, m.forwarded), ([], [], []))
            m.panel()
            m.wait(120)
            self.assertEqual(m.keys, [UP] if wide == 1 else [])
            self.assertFalse(m.records or m.forwarded)

    def test_edge_rejects_uncertain_signals(self):
        for reason in ("one", "repeat", "bounce", "hold", "lag", "motion", "button", "outside",
                       "ordinary", "second", "other_code", "overflow", "changed", "selection",
                       "dialog", "disabled", "suspended", "off", "menu", "touch_off"):
            with self.subTest(reason=reason):
                m = self.board(wide=1)
                m.panel(stamp=12)
                if reason == "suspended":
                    m.put(SOURCE + 0x20, 1)
                if reason == "disabled":
                    m.put(SOURCE + 0x30, 0)
                args = {"repeat": {"stamp": 12}, "bounce": {"ms": 5}, "hold": {"ms": 660},
                        "motion": {"y": 91}, "button": {"y": 213}, "outside": {"x": 49},
                        "ordinary": {"phase": 1}, "second": {"lane": 1}, "other_code": {"code": 0x6000002}}
                if reason == "overflow":
                    for i in range(10):
                        m.panel(ms=6, stamp=i+13, drain=False)
                elif reason != "one":
                    # Slight jitter needs a quiet interval. Interrupt it
                    # before the delayed action is eligible for dispatch.
                    m.panel(**args.get(reason, {"y": 79}))
                if reason == "changed":
                    m.put(WIDGET + 0x4AC, 24)
                elif reason == "selection":
                    m.accept_selection = False
                elif reason == "dialog":
                    m.put(TABLE + 8, 0x28)
                elif reason == "off":
                    m.call(m.off, 0)
                    m.call(m.on, 1)
                elif reason == "menu":
                    m.put(m.status, 0x30032)
                    m.wait(20)
                    m.put(m.status, 0x30030)
                elif reason == "touch_off":
                    m.touch = 0
                m.wait(300 if reason == "lag" else 110)
                self.assertFalse(m.keys)

    def test_wide_drag_reverses_only_after_confirmed_successor(self):
        for side in (3, 5):
            m = self.board(side, wide=1)
            for y in (75, 115, 155):
                m.panel(28, y, ms=40)
            self.assertEqual(m.keys, [DOWN])
            m.put(WIDGET + 0x4AC, 23 + side)
            for y in (133, 105, 82, 68):
                m.panel(28, y, ms=40)
            self.assertEqual(m.keys, [DOWN, UP])
            m.wait(120)
            self.assertEqual(m.keys, [DOWN, UP])

    def test_wide_never_handles_photo_zoom_or_protect_index(self):
        for which in ("photo", "zoom", "protect_grid", "folder"):
            m = ControlPayload(self)
            m.preferences(wide=1)
            if which == "zoom":
                m.zoom()
            elif which == "protect_grid":
                m.editor(which)
            elif which == "folder":
                m.folder(FOLDER_LIST)
            m.panel()
            m.panel()
            m.wait(150)
            self.assertFalse(m.keys or m.selections)

    def test_first_tap_after_silent_interval_and_incomplete_contact(self):
        m = self.board(wide=1)
        m.panel(y=216)
        m.panel(ms=770)
        self.assertFalse(m.keys)
        m.panel(ms=77)
        self.assertEqual(m.keys, [UP])

    def test_cancelled_batch_does_not_restart_from_older_points(self):
        m = self.board(wide=1)
        for y in (78, 364, 386, 386):
            m.panel(y=y, ms=38, drain=False)
        m.wait(55)
        self.assertFalse(m.keys or m.selections)

    def test_wide_cancelled_by_native_input_and_timer_wrap(self):
        m = self.board(wide=1)
        m.clock = 0xFFFFFFC0
        m.panel(ms=0, stamp=65534)
        m.panel(ms=75, stamp=1)
        m.wait(120)
        self.assertEqual(m.keys, [UP])
        m.wait(350)
        m.panel()
        m.panel(y=79)
        m.raw(1, 304, 204)
        m.raw(0, 304, 204)
        m.wait(120)
        self.assertEqual(m.keys, [UP])


if __name__ == "__main__":
    unittest.main()
