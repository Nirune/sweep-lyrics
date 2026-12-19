#!/usr/bin/env python3
"""The dock strip must not repeat the cover caption.

Title/artist belong either to the cover caption (art visible) or to the
chrome that replaces it (cover disabled). Rendering the same metadata in
both places wastes a row and reads as a duplicate. SongRec state stays in
the strip because the caption never shows it.
"""

from __future__ import annotations

import sys
import unittest

sys.path.insert(0, "src")

from rich.console import Console

import sweep_lyrics.app as app

ENTRIES = [
    (0.0, "first lyric line"),
    (4.0, "second lyric line"),
    (8.0, "third lyric line"),
]


def render_text(**kwargs):
    frame = app.render_frame(
        "Dock Song", "Dock Artist", ENTRIES, 1.0, 12.0, "Playing",
        100, 40, genre="Pop", karaoke_enabled=True, **kwargs)
    console = Console(width=100, color_system=None,
                      force_terminal=False, legacy_windows=False)
    return "".join(seg.text for seg in console.render(frame))


class DockChromeTest(unittest.TestCase):
    def setUp(self):
        self.saved = (app.LAYOUT_MODE, app.UI_MODE, app.ZEN_MODE,
                      app.WORD_MODE, app.SETTINGS)
        app.LAYOUT_MODE = app.LAYOUT_CLASSIC
        app.UI_MODE = app._UI_DOCK
        app.ZEN_MODE = False
        app.WORD_MODE = False
        app.SETTINGS = {}

    def tearDown(self):
        (app.LAYOUT_MODE, app.UI_MODE, app.ZEN_MODE,
         app.WORD_MODE, app.SETTINGS) = self.saved

    def test_dock_with_cover_shows_meta_once(self):
        text = render_text(cover_offset=app.COVER_GUTTER)
        self.assertEqual(text.count("Dock Song"), 1)
        self.assertEqual(text.count("Dock Artist"), 1)
        self.assertEqual(text.count("Pop"), 1)

    def test_dock_without_cover_shows_meta_once(self):
        text = render_text(cover_offset=0)
        self.assertEqual(text.count("Dock Song"), 1)
        self.assertEqual(text.count("Dock Artist"), 1)

    def test_dock_songrec_not_duplicated(self):
        text = render_text(cover_offset=app.COVER_GUTTER, shazam_active=True)
        self.assertEqual(text.count("songrec"), 1)

    def test_standard_cover_caption_shows_meta_once(self):
        app.UI_MODE = 0
        text = render_text(cover_offset=app.COVER_GUTTER)
        self.assertEqual(text.count("Dock Song"), 1)
        self.assertEqual(text.count("Dock Artist"), 1)

    def test_center_shows_meta_once_and_keeps_footer_height(self):
        # The cover is a kitty image at an absolute row, so the footer must be
        # the same height with and without songrec / status text.
        app.UI_MODE = app._UI_CENTER
        for kw in ({}, {"shazam_active": True}, {"auto_paused": True}):
            text = render_text(cover_offset=app.COVER_GUTTER, **kw)
            self.assertEqual(text.count("Dock Song"), 1)
            self.assertEqual(text.count("Dock Artist"), 1)
        lines = render_text(cover_offset=app.COVER_GUTTER).splitlines()
        # render_frame takes (artist, title): "Dock Artist" is the title here
        title_row = next(i for i, l in enumerate(lines) if "Dock Artist" in l)
        # the cover sits under a one-row gap, the title right below the cover
        top = app._cover_place_top(40)
        self.assertEqual(title_row, top + app._CENTER_COVER_ROWS)

    def test_center_card_geometry(self):
        cols, rows, left, top = app._center_card(100, 40)
        self.assertEqual(rows, 3)
        self.assertEqual(left * 2 + cols, 100)          # exactly centred
        self.assertEqual(top + rows + app._CENTER_INFO_ROWS, 40 - 2)
        self.assertIsNone(app._center_card(100, 14))   # too short: text only
        self.assertIsNone(app._center_card(24, 40))    # too narrow: text only


if __name__ == "__main__":
    unittest.main()
