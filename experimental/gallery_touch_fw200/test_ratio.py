"""Cross the widget and renderer boundaries using the packed Thumb payload."""
import unittest

import test_gestures as gestures
from test_gallery_controls import ControlPayload
from test_gallery_touch import ENTER, MOD, MOVE, PRESS, R, SYSTEM, UP, WIDGET, ZOOM_IN, ZOOM_OUT, stock_tail


class Ratio(unittest.TestCase):
    start = gestures.Gestures.start
    pair = gestures.Gestures.pair
    emit = gestures.Gestures.emit
    lift = gestures.Gestures.lift

    @classmethod
    def setUpClass(cls):
        cls.payload, cls.tail = MOD.read_bytes(), stock_tail()

    def begin(self, gap=160, **settings):
        m = ControlPayload(self)
        m.preferences(native=2, **settings)
        m.put(SYSTEM + 0x4B0, 1)
        self.start(m, 320 - gap // 2, 320 + gap // 2)
        return m

    def move(self, m, gap, **options):
        self.pair(m, 320 - gap // 2, 320 + gap // 2, **options)
        m.wait(0)

    def open_photo(self, start=160, end=192, **options):
        m = self.begin(start, **options)
        self.move(m, end)
        m.wait(36)
        self.assertEqual(m.activated, [(WIDGET, 0x38, (320, 235))])
        m.zoom()
        m.zoom_request()
        m.clock += 44
        return m

    def test_different_starting_gaps_produce_the_same_scale(self):
        for gap in (64, 120, 168, 256, 352):
            m = self.open_photo(gap, gap * 3 // 2)
            result = m.scale()
            self.assertEqual((result["current"], result["first"], result["index"]), (150, 150, 4))
            self.assertEqual((result["reference"], result["maximum"]), (937, 1874))
            self.assertFalse(m.keys)

    def test_opening_noise_and_parallel_motion(self):
        for gap in (64, 132, 300, 480):
            m = self.begin(gap)
            self.move(m, gap + 8)
            self.pair(m, 302 - gap // 2, 302 + gap // 2)
            self.move(m, gap + (14 if gap < 160 else 26))
            self.assertFalse(m.activated)
            self.move(m, gap + 50)
            m.wait(36)
            self.assertEqual(len(m.activated), 1)

    def test_both_axes_and_finger_order(self):
        for dx, dy in ((10, 0), (0, 10), (6, 8)):
            for first in (0, 1):
                m = ControlPayload(self)
                m.preferences(native=2)
                m.put(SYSTEM + 0x4B0, 1)
                for length in (8, 12):
                    for slot in ((0, 1) if length == 8 else (first, 1 - first)):
                        pos = length if slot else -length
                        self.emit(m, slot, 1 if length == 8 else gestures.SLIDE,
                                  280 + pos * dx, 208 + pos * dy, stamp=length, advance=10)
                m.wait(36)
                self.assertEqual(m.activated, [(WIDGET, 0x38, (280, 208))])
                m.zoom()
                m.zoom_request()
                self.assertEqual(m.scale()["current"], 150)

    def test_drag_after_full_release_preserves_native_motion_and_scale(self):
        for option in (0, 2):
            for disabled in (0, 1):
                for first in (False, True):
                    m = ControlPayload(self)
                    m.preferences(native=option, double_off=disabled)
                    m.put(SYSTEM + 0x4B0, 1)
                    self.start(m, 240, 400)
                    self.move(m, 240)
                    m.wait(36)
                    m.zoom()
                    m.zoom_request()
                    scale = m.scale()
                    self.assertEqual(scale["current"], 150 if option else 100)
                    self.assertEqual(scale["reference"], 937)
                    self.move(m, 320)
                    m.wait(40)
                    self.assertTrue(m.keys)
                    # Preserve the pixel reference in the next calculation.
                    out = m.scale(1, 0, current=161, first=0)
                    self.assertEqual(out["reference"], 937)
                    if option:
                        self.assertEqual(out["current"], 200)
                    self.lift(m, 160, 480, primary_first=first)
                    m.wait(1200)
                    self.emit(m, 0, 1, 310)
                    m.send(PRESS, 310, 235, m.clock)
                    trail = [(354, 245), (381, 289), (412, 304)]
                    for x, y in trail:
                        self.emit(m, 0, gestures.SLIDE, x, y)
                        m.send(MOVE, x, y, m.clock)
                    self.assertEqual(m.native_moves[-3:], [(x, y, False) for x, y in trail])

    def test_small_update_reversal_and_held_finger(self):
        m = self.open_photo()
        self.assertEqual(m.scale()["current"], 120)
        for gap, direction, want in [(200, 1, 125), (216, 1, 135), (208, 2, 130),
                                     (192, 2, 120), (256, 1, 160), (320, 1, 200)]:
            self.move(m, gap)
            self.assertEqual(m.keys[-1], ZOOM_IN if direction == 1 else ZOOM_OUT)
            result = m.scale(direction, 0, current=121, first=0)
            self.assertEqual((result["current"], result["first"]), (want, 0))
        self.emit(m, 1, gestures.SLIDE, 512)
        m.wait(26)
        self.assertEqual(m.scale(1, 0)["current"], 220)

    def test_wait_for_the_last_command_and_do_not_replay_after_lift(self):
        for first in (False, True):
            m = self.open_photo()
            m.scale()
            self.move(m, 216)
            for gap in (234, 250, 272):
                self.move(m, gap, advance=17)
            self.assertEqual(m.keys, [ZOOM_IN])
            self.assertEqual(m.scale(1, 0)["current"], 135)
            m.wait(5)
            self.assertEqual(m.keys, [ZOOM_IN, ZOOM_IN])
            self.assertEqual(m.scale(1, 0)["current"], 170)
            self.move(m, 320, advance=10)
            self.lift(m, 160, 480, primary_first=first)
            m.wait(200)
            self.assertEqual(len(m.keys), 2)

    def test_startup_is_one_shot_and_preserves_other_actions(self):
        m = self.open_photo()
        for move, shift in [(0, 0), (1, 0), (2, 0), (0, 3)]:
            self.assertEqual(m.scale(move, shift)["current"], 937)
        self.assertEqual(m.scale()["current"], 120)
        self.assertEqual(m.scale()["current"], 937)
        # A later firmware report is also the baseline for the next movement.
        self.assertEqual(m.scale(0, 0, current=120)["current"], 120)
        self.move(m, 288)
        self.assertEqual(m.keys, [ZOOM_IN])
        self.assertEqual(m.scale(2, 0)["current"], 937)
        self.assertEqual(m.scale(1, 0)["current"], 180)
        self.assertEqual(m.scale(1, 0)["current"], 937)

    def test_incompatible_scale_records_are_unchanged(self):
        for fields in (dict(reference=0), dict(minimum=80), dict(steps=0), dict(steps=49),
                       dict(mode=0), dict(mode=2), dict(first=0), dict(initial=220),
                       dict(maximum=100), dict(maximum=5000), dict(index=42)):
            m = self.open_photo()
            out = m.scale(**fields)
            self.assertEqual(out["current"], 937, fields)

    def test_invalid_context_or_expired_ticket_does_not_take_effect(self):
        for case in ("off", "overlay", "movie", "wb", "new", "expired", "double", "lost"):
            m = self.open_photo()
            if case == "off":
                m.call(m.off, 0)
            elif case == "overlay":
                m.put(m.status, 0x30012)
            elif case == "movie":
                m.put(m.view + R.MOVIE_FLAG, 1)
            elif case == "wb":
                m.put(m.status, 0x30410)
            elif case == "new":
                self.lift(m, 224, 416)
                self.emit(m, 0, 1, 212)
            elif case == "expired":
                m.clock += 901
            elif case == "lost":
                m.put(m.status, 0)
                m.wait(1)
                m.put(m.status, 0x10010)
            else:
                m.double(0x33)
            self.assertEqual(m.scale()["current"], 937, case)

    def test_ratio_range_and_return_to_normal(self):
        m = self.open_photo()
        m.scale()
        self.move(m, 176)
        self.assertEqual(m.scale(2, 0)["current"], 110)
        self.move(m, 160)
        self.assertEqual(m.scale(2, 0)["current"], 100)
        self.move(m, 152)
        self.move(m, 142)
        self.lift(m, 249, 391)
        self.assertEqual(m.keys, [ZOOM_OUT, ZOOM_OUT, ENTER])
        self.assertFalse(m.selections)

    def test_resume_from_current_scale(self):
        m = self.open_photo(160, 320)
        self.assertEqual(m.scale()["current"], 200)
        self.lift(m, 160, 480)
        self.start(m, 220, 420)
        self.move(m, 300)
        self.assertEqual(m.scale(1, 0)["current"], 300)
        self.move(m, 180)
        self.assertEqual(m.scale(2, 0)["current"], 180)
        self.move(m, 100)
        self.assertEqual(m.scale(2, 0)["current"], 100)
        self.move(m, 90)
        self.assertEqual(m.keys, [ZOOM_IN, ZOOM_OUT, ZOOM_OUT, ENTER])

    def test_fast_spread_uses_last_gap_before_lift(self):
        for first in (False, True):
            m = self.begin()
            for gap in (184, 225, 276, 306):
                self.move(m, gap, advance=9)
            self.assertFalse(m.activated)
            # Small delays before the lift model a burst of quick reports.
            if first:
                self.emit(m, 0, 0, 167, advance=4)
                self.emit(m, 1, 0, 473, advance=0)
            else:
                self.emit(m, 1, 0, 473, advance=4)
                self.emit(m, 0, 0, 167, advance=0)
            self.assertEqual(m.activated, [(WIDGET, 0x38, (320, 235))])
            m.zoom()
            m.zoom_request()
            self.assertEqual(m.scale()["current"], 191)
            m.wait(500)
            self.assertFalse(m.keys)

    def test_retracted_opening_never_leaves_a_delayed_action(self):
        m = self.begin()
        self.move(m, 194)
        self.move(m, 160, advance=10)
        m.wait(80)
        self.lift(m, 240, 400)
        self.assertFalse(m.activated)
        self.assertFalse(m.keys)

    def test_clamp_to_model_maximum(self):
        m = self.open_photo(80, 240)
        fields = dict(initial=153, first=153, reference=153, current=153,
                      maximum=306, steps=12, index=4)
        self.assertEqual(m.scale(**fields)["current"], 300)
        self.move(m, 336)
        self.assertEqual(m.scale(1, 0, **fields)["current"], 306)
        self.move(m, 384)
        self.assertEqual(m.keys, [ZOOM_IN])

    def closing_frame(self, one_lane=False):
        m = self.open_photo()
        self.assertEqual(m.scale()["current"], 120)
        if one_lane:
            self.emit(m, 0, gestures.SLIDE, 160, advance=8)
        else:
            self.move(m, 320, advance=8)
        self.emit(m, 1, 0, 480, advance=5)
        self.emit(m, 0, 0, 160, advance=1)
        m.put(SYSTEM + 0x4B0, 0)
        self.assertEqual(m.keys, [])
        return m

    def test_one_completion_if_the_first_frame_was_loading(self):
        m = self.closing_frame()
        m.wait(80)
        self.assertEqual(m.keys, [ZOOM_IN])
        self.assertEqual(m.scale(1, 0, current=133, first=0)["current"], 200)
        m.wait(80)
        m.wait(300)
        self.assertEqual(m.keys, [ZOOM_IN])
        self.assertEqual(m.scale(1, 0, current=214, first=0)["current"], 214)

    def test_incomplete_or_interrupted_opening_has_no_completion(self):
        for case in ("time", "new", "wheel", "one", "double", "off", "touch", "menu", "mode",
                     "secondary", "busy", "allocation"):
            with self.subTest(case=case):
                m = self.closing_frame(one_lane=case == "one")
                if case == "time":
                    m.wait(163)
                elif case == "new":
                    self.emit(m, 0, 1, 245, advance=5)
                elif case == "wheel":
                    m.scale(1, 0, current=133, first=0)
                elif case == "double":
                    m.double(0x33)
                elif case == "off":
                    m.call(m.off, 0)
                    m.call(m.on, 1)
                elif case == "touch":
                    m.touch = 0
                elif case == "menu":
                    m.put(m.status, 0x30012)
                elif case == "mode":
                    m.put(m.status, 0x30410)
                elif case == "secondary":
                    m.put(SYSTEM + 0x4C4, 1)
                elif case == "busy":
                    m.put(SYSTEM + 0x4B0, 1)
                elif case == "allocation":
                    m.alloc_ok = False
                m.wait(80)
                m.wait(300)
                self.assertFalse(m.keys)
                self.assertEqual(m.scale(1, 0, current=161, first=0)["current"], 161)

    def test_all_speeds_share_the_same_target(self):
        for speed in range(4):
            m = self.open_photo(speed=speed)
            self.assertEqual(m.scale()["current"], 120)
            self.move(m, 320)
            self.assertEqual(m.keys, [ZOOM_IN])
            self.assertEqual(m.scale(1, 0, current=133, first=0)["current"], 200)
            self.move(m, 240)
            self.assertEqual(m.keys, [ZOOM_IN, ZOOM_OUT])
            self.assertEqual(m.scale(2, 0, current=177, first=0)["current"], 150)

    def test_movie_dial_and_white_balance_bits_only_cancel_on_change(self):
        for flags in (0x10010, 0x30410, 0x10810, 0x30C10):
            m = ControlPayload(self)
            m.preferences(native=2)
            if flags & 0x800:
                m.movie_dial()
            m.clock = 0xFFFFFF41
            m.put(m.status, flags)
            m.put(SYSTEM + 0x4B0, 1)
            self.start(m, 240, 400)
            self.move(m, 240)
            m.wait(36)
            m.zoom()
            m.zoom_request()
            self.assertEqual(m.scale()["current"], 150)
            self.move(m, 320)
            m.put(m.status, flags ^ 0x400)
            self.assertEqual(m.scale(1, 0, current=161, first=0)["current"], 161)
            m.put(m.status, flags)
            self.assertEqual(m.scale(1, 0, current=177, first=0)["current"], 177)

    def test_safe_rejection_cannot_leak_into_the_next_frame(self):
        for fields in (dict(mode=0), dict(first=125), dict(reference=0), dict(minimum=101)):
            m = self.open_photo()
            self.assertEqual(m.scale(**fields)["current"], 937)
            self.assertEqual(m.scale()["current"], 937)
            self.move(m, 320)
            self.assertFalse(m.keys)

    def test_expired_movement_does_not_intercept_a_later_wheel_event(self):
        m = self.open_photo()
        m.scale()
        self.move(m, 320)
        self.assertEqual(m.keys, [ZOOM_IN])
        m.clock += 251
        self.assertEqual(m.scale(1, 0, current=133, first=0)["current"], 133)
        self.assertEqual(m.scale(1, 0, current=146, first=0)["current"], 146)

    def test_fw200_mr_dial_ratio_low_double_off_and_wide_edge(self):
        for mr in (0x01000000, 0x02000000, 0x04000000):
            for var in (0, 0x20000, 0x400):
                flags = mr | var | 0x10010
                with self.subTest(mr=hex(mr), var=hex(var), mode="ratio"):
                    m = ControlPayload(self)
                    m.preferences(native=2)
                    m.put(m.status, flags)
                    m.put(SYSTEM + 0x4B0, 1)
                    self.start(m, 240, 400)
                    self.move(m, 240)
                    m.wait(36)
                    m.zoom()
                    m.zoom_request()
                    self.assertEqual(m.scale()["current"], 150)
                    self.move(m, 320)
                    self.assertEqual(m.keys, [ZOOM_IN])
                    self.assertEqual(m.scale(1, 0, current=161, first=0)["current"], 200)
                    self.move(m, 240)
                    self.assertEqual(m.keys, [ZOOM_IN, ZOOM_OUT])
                    self.assertEqual(m.scale(2, 0, current=177, first=0)["current"], 150)

                with self.subTest(mr=hex(mr), var=hex(var), mode="low"):
                    m = ControlPayload(self)
                    m.preferences(native=0)
                    m.put(m.status, flags)
                    m.put(SYSTEM + 0x4B0, 1)
                    self.start(m, 240, 400)
                    self.move(m, 240)
                    m.wait(36)
                    m.zoom()
                    m.zoom_request()
                    self.assertEqual(m.scale()["current"], 100)

                with self.subTest(mr=hex(mr), var=hex(var), mode="double_off"):
                    m = ControlPayload(self)
                    m.preferences(native=2, double_off=1)
                    m.put(m.status, flags)
                    m.send(PRESS, 297, 234, m.clock)
                    m.double(0x38)
                    self.assertFalse(m.activated)
                    m.zoom()
                    m.send(PRESS, 297, 234, m.clock + 50)
                    m.double(0x33)
                    self.assertFalse(m.activated)

            with self.subTest(mr=hex(mr), mode="wide_edge"):
                m = ControlPayload(self)
                m.preferences(wide=1)
                m.index()
                m.put(m.status, mr | 0x10030)
                m.panel(28, 78, ms=50, stamp=10, phase=0)
                m.panel(28, 78, ms=40, stamp=11, phase=0)
                self.assertEqual(m.keys, [UP])

        m = ControlPayload(self)
        m.preferences(wide=1)
        m.index()
        m.put(m.status, 0x03010030)
        m.panel(28, 78, ms=50, stamp=10, phase=0)
        m.panel(28, 78, ms=40, stamp=11, phase=0)
        self.assertEqual(m.keys, [])

    def test_fw200_mr_dial_change_or_multibit_rejects_scale_ticket(self):
        transitions = (
            (0x01010010, 0x02010010),
            (0x01010010, 0x00010010),
            (0x00010010, 0x04010010),
            (0x01010010, 0x03010010),
            (0x01010010, 0x07010010),
        )
        for before, after in transitions:
            with self.subTest(before=hex(before), after=hex(after)):
                m = ControlPayload(self)
                m.preferences(native=2)
                m.put(m.status, before)
                m.put(SYSTEM + 0x4B0, 1)
                self.start(m, 240, 400)
                self.move(m, 240)
                m.wait(36)
                m.zoom()
                m.zoom_request()
                m.put(m.status, after)
                self.assertEqual(m.scale()["current"], 937)
