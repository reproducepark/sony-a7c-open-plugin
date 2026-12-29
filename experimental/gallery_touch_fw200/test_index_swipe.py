"""Verify the packed Thumb paths for the 9- and 25-image indexes."""
import unittest

import test_gestures as gestures
from test_gallery_touch import (
    DOWN, ENTER, INDEX, INDEX_ID, MOD, SIDEBAR, TABLE, UP, WIDGET, Payload, stock_tail,
)


class IndexSwipe(unittest.TestCase):
    emit = gestures.Gestures.emit
    lift = gestures.Gestures.lift

    @classmethod
    def setUpClass(cls):
        cls.payload, cls.tail = MOD.read_bytes(), stock_tail()

    def grid(self, side, **kwargs):
        m = Payload(self)
        m.call(m.on, 1)
        m.index(side, **kwargs)
        return m

    def test_page_matches_one_arrow_after_lift_in_both_directions(self):
        for side in (3, 5):
            for dy, y, key in ((-106, 386, DOWN), (106, 78, UP)):
                for first in (0, 7, 16 - side):
                    with self.subTest(side=side, dy=dy, first=first):
                        m, ref = self.grid(side), self.grid(side)
                        for p in (m, ref):
                            p.put(WIDGET + 0x850, 16)
                            p.put(WIDGET + 0x4AC, first)
                        ref.tap(46, y)
                        m.raw(1, 332, 230)
                        m.clock += 125
                        m.raw(gestures.SLIDE, 330, 230 + dy)
                        self.assertEqual((m.keys, m.focus_id, m.sidebar_visits), ([], INDEX_ID, 0))
                        m.raw(0, 330, 230 + dy)
                        self.assertEqual((m.keys, m.focus_id, m.sidebar_visits), ([key], SIDEBAR, 1))
                        self.assertEqual((m.keys, m.focus_id), (ref.keys, ref.focus_id))
                        self.assertFalse(m.selections or m.refreshes)

    def test_no_coasting_even_after_a_fast_full_height_flick(self):
        for side in (3, 5):
            for step_ms in (20, 190, 505):
                m = self.grid(side)
                m.raw(1, 329, 383)
                for y in (329, 284, 240, 189, 135, 83):
                    m.clock += step_ms
                    m.raw(gestures.SLIDE, 331, y)
                    self.assertFalse(m.keys or m.sidebar_visits)
                m.clock += 34
                m.raw(0, 331, 83)
                m.put(WIDGET + 0x4AC, 23 + side)
                m.raw(0, 331, 83)
                for wait in (118, 183, 600):
                    m.clock += wait
                    m.drain()
                self.assertEqual((m.keys, m.sidebar_visits), ([DOWN], 1))

    def test_distance_direction_and_dead_zone(self):
        for side in (3, 5):
            for sign in (-1, 1):
                for dx, dy, take in [(1, 71, False), (36, 72, True), (37, 72, False),
                                     (50, 96, False), (80, 160, True), (81, 170, False)]:
                    with self.subTest(side=side, sign=sign, dx=dx, dy=dy):
                        m = self.grid(side)
                        m.drag(dx, sign * dy)
                        expected = [UP if sign > 0 else DOWN] if take else []
                        self.assertEqual(m.keys, expected)
                        self.assertEqual(m.sidebar_visits, int(take))

    def test_stale_slow_drag_and_reversal_are_cancelled(self):
        for last, delay in [(87, 251), (180, 0), (85, 8500)]:
            m = self.grid(5)
            m.raw(1, 324, 363)
            for y in (290, 215, 155, 85):
                m.clock += 330
                m.raw(gestures.SLIDE, 324, y)
            m.clock += delay
            m.raw(0, 324, last)
            self.assertFalse(m.keys or m.sidebar_visits)

    def test_timestamps_can_wrap_during_the_swipe(self):
        m = self.grid(3)
        m.clock = 0xFFFFFFB0
        m.raw(1, 325, 114)
        m.clock = 6
        m.raw(gestures.SLIDE, 325, 244)
        m.raw(0, 325, 292)
        self.assertEqual((m.keys, m.sidebar_visits), ([UP], 1))

    def test_repeated_swipes_and_tile_open_from_sidebar(self):
        for side, target in ((3, 4), (5, 12)):
            m = self.grid(side)
            m.drag(0, 104)
            m.put(WIDGET + 0x4AC, 23 - side)
            m.drag(0, -98)
            m.put(WIDGET + 0x4AC, 23)
            self.assertEqual((m.keys, m.sidebar_visits), ([UP, DOWN], 1))
            self.assertFalse(m.refreshes or m.selections)
            m.tap(332, 232)
            self.assertEqual((m.focus_id, m.hidden, m.refreshes), (INDEX_ID, 1, [target]))
            m.tap(332, 232)
            self.assertEqual(m.keys, [UP, DOWN, ENTER])

    def test_empty_single_page_and_unavailable_line_count_keep_focus(self):
        for side in (3, 5):
            for first, total in ((0, 0), (0, 1), (0, side), (7, 7), (0, 0xFFFFFFFF)):
                m = self.grid(side)
                m.put(WIDGET + 0x4AC, first)
                m.put(WIDGET + 0x850, total)
                m.drag(0, -116)
                m.drag(0, 116)
                self.assertEqual((m.keys, m.focus_id, m.sidebar_visits), ([], INDEX_ID, 0))

    def test_incomplete_last_page_still_uses_native_paging(self):
        for side in (3, 5):
            m = self.grid(side, slots=[0, 1])
            m.put(WIDGET + 0x4AC, 1)
            m.put(WIDGET + 0x850, side + 1)
            m.drag(-8, 128)
            self.assertEqual((m.keys, m.sidebar_visits, m.refreshes), ([UP], 1, []))

    def test_unconfirmed_focus_does_not_move_the_selection_by_a_row(self):
        m = self.grid(5, selected=7)
        m.accept_selection = False
        m.drag(7, -117)
        self.assertEqual((m.keys, m.selected, m.focus_id, m.sidebar_visits), ([], 7, INDEX_ID, 1))

    def test_change_during_contact_drops_the_page(self):
        for reason in ('busy', 'page', 'tile', 'view', 'touch', 'dialog', 'size', 'mode', 'off'):
            with self.subTest(reason=reason):
                m = self.grid(3)
                m.raw(1, 339, 110)
                m.raw(gestures.SLIDE, 339, 230)
                if reason == 'busy':
                    m.put(WIDGET + 0x573E, 1)
                if reason == 'page':
                    m.put(WIDGET + 0x4AC, 22)
                if reason == 'tile':
                    m.selected = 2
                if reason == 'view':
                    m.put(INDEX + 0x154, 1)
                if reason == 'touch':
                    m.touch = 0
                if reason == 'dialog':
                    m.put(TABLE + 8, 0x28)
                if reason == 'size':
                    m.side = m.rows = 5
                if reason == 'mode':
                    m.uc.mem_write(m.bss + 16, b'\x01')
                if reason == 'off':
                    m.call(m.off, 0)
                    m.call(m.on, 1)
                m.raw(0, 339, 235)
                self.assertFalse(m.keys or m.sidebar_visits)

    def test_second_contact_cancels_pending_single_finger_page(self):
        for side in (3, 5):
            for primary_first in (True, False):
                m = self.grid(side)
                self.emit(m, 0, 1, 327, 83, mask=2)
                self.emit(m, 0, gestures.SLIDE, 326, 231, mask=2)
                self.emit(m, 1, 1, 461, 232, mask=2)
                self.lift(m, 326, 461, y=232, mask=2, primary_first=primary_first)
                self.assertFalse(m.keys or m.selections or m.sidebar_visits)
                m.drag(-1, -105)
                self.assertEqual((m.keys, m.sidebar_visits), ([DOWN], 1))

    def test_page_cancels_old_rows_momentum(self):
        m = self.grid(5, selected=1, row_swipe=True)
        m.raw(1, 329, 383)
        for y in (318, 252, 190, 120):
            m.clock += 32
            m.raw(gestures.SLIDE, 329, y)
        m.raw(0, 329, 120)
        m.selected = 6
        m.uc.mem_write(m.bss + 16, b'\x00')
        m.clock += 175
        m.drain()
        self.assertEqual((m.keys, m.sidebar_visits), ([DOWN], 0))
        m.drag(1, 124)
        self.assertEqual((m.keys, m.sidebar_visits), ([DOWN, UP], 1))

    def test_protect_grid_is_not_the_playback_index(self):
        m = Payload(self)
        m.call(m.on, 1)
        m.editor('protect_grid')
        m.drag(0, -106)
        self.assertEqual((m.keys, m.sidebar_visits, m.refreshes), ([DOWN], 0, []))

    def test_coordinates_do_not_overwrite_the_five_menu_bytes(self):
        for setting in (0, 1, 0xFF):
            m = self.grid(5)
            prefs = bytes((3, 1, 2, 1, setting))
            m.uc.mem_write(m.bss + 12, prefs)
            m.raw(1, 565, 383)
            m.raw(gestures.SLIDE, 565, 228)
            m.raw(0, 565, 206)
            self.assertEqual(bytes(m.uc.mem_read(m.bss + 12, 5)), prefs)
            self.assertEqual(m.keys, [DOWN] if setting < 2 else [])
            self.assertEqual(m.sidebar_visits, int(setting == 0))


if __name__ == '__main__':
    unittest.main()
