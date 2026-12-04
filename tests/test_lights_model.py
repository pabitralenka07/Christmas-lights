"""Unit tests for the Christmas Lights engine and Tkinter controller."""

from __future__ import annotations

import tkinter as tk
import unittest

from app import ChristmasLightsApp
from lights_model import (
    COLS_PER_ROW,
    DEFAULT_COLORS,
    MAX_INTERVAL_MS,
    MAX_RADIUS,
    MAX_ROWS,
    MIN_INTERVAL_MS,
    MIN_RADIUS,
    MIN_ROWS,
    ChristmasLightsEngine,
    blend_colors,
    compute_display_color,
    normalize_hex_color,
)


class TestColorUtilities(unittest.TestCase):
    def test_normalize_hex_color(self) -> None:
        self.assertEqual(normalize_hex_color("f0a"), "#FF00AA")
        self.assertEqual(normalize_hex_color(" #1a2b3c "), "#1A2B3C")
        with self.assertRaises(ValueError):
            normalize_hex_color("#12345")

    def test_blend_colors_endpoints(self) -> None:
        self.assertEqual(blend_colors("#000000", "#FFFFFF", 0.0), "#000000")
        self.assertEqual(blend_colors("#000000", "#FFFFFF", 1.0), "#FFFFFF")
        self.assertEqual(blend_colors("#000000", "#FFFFFF", 0.5), "#808080")


class TestChristmasLightsEngine(unittest.TestCase):
    def test_default_seven_circles_in_one_row(self) -> None:
        engine = ChristmasLightsEngine()
        self.assertEqual(engine.rows, 1)
        self.assertEqual(len(engine.bulbs), 1)
        self.assertEqual(len(engine.bulbs[0]), COLS_PER_ROW)
        self.assertEqual(tuple(b.color for b in engine.bulbs[0]), DEFAULT_COLORS)
        self.assertFalse(engine.running)

    def test_start_stop_and_ripple_predecessor_dimming(self) -> None:
        engine = ChristmasLightsEngine()
        engine.start()
        self.assertTrue(engine.running)
        self.assertTrue(engine.is_bulb_brightened(0, 0))
        for c in range(1, COLS_PER_ROW):
            self.assertFalse(engine.is_bulb_brightened(0, c))

        for expected_col in range(1, COLS_PER_ROW):
            engine.step()
            for col in range(COLS_PER_ROW):
                self.assertEqual(engine.is_bulb_brightened(0, col), col == expected_col)
            # Predecessor must return to normal intensity
            self.assertLess(
                engine.bulb_intensity(0, expected_col - 1),
                engine.bulb_intensity(0, expected_col),
            )

        # Wraps back to circle 0 and dims circle 6
        engine.step()
        self.assertTrue(engine.is_bulb_brightened(0, 0))
        self.assertFalse(engine.is_bulb_brightened(0, COLS_PER_ROW - 1))

        engine.stop()
        self.assertFalse(engine.running)
        for col in range(COLS_PER_ROW):
            self.assertFalse(engine.is_bulb_brightened(0, col))

    def test_interval_clamping(self) -> None:
        engine = ChristmasLightsEngine()
        self.assertEqual(engine.set_interval_ms(10), MIN_INTERVAL_MS)
        self.assertEqual(engine.set_interval_ms(99999), MAX_INTERVAL_MS)
        self.assertEqual(engine.set_interval_ms(750), 750)

    def test_intensity_affects_rendered_brightness(self) -> None:
        engine = ChristmasLightsEngine()
        engine.start()
        engine.set_intensity(1.0)
        bright_high = engine.bulb_render_color(0, 0)
        engine.set_intensity(0.35)
        bright_low = engine.bulb_render_color(0, 0)
        self.assertNotEqual(bright_high, bright_low)
        self.assertEqual(bright_low, compute_display_color(engine.bulbs[0][0].color, 0.35))

    def test_individual_circle_color_and_size(self) -> None:
        engine = ChristmasLightsEngine()
        engine.set_bulb_color(0, 3, "#12abef")
        engine.set_bulb_radius(0, 3, 44)
        self.assertEqual(engine.bulbs[0][3].color, "#12ABEF")
        self.assertEqual(engine.bulbs[0][3].radius, 44)
        self.assertEqual(engine.set_bulb_radius(0, 0, 2), MIN_RADIUS)
        self.assertEqual(engine.set_bulb_radius(0, 0, 500), MAX_RADIUS)

    def test_rows_between_one_and_seven_and_modes(self) -> None:
        engine = ChristmasLightsEngine()
        self.assertEqual(engine.set_rows(0), MIN_ROWS)
        self.assertEqual(engine.set_rows(12), MAX_ROWS)
        self.assertEqual(len(engine.bulbs), 7)
        for row in engine.bulbs:
            self.assertEqual(len(row), 7)

        # Sequential mode cascades across rows
        engine.set_rows(2)
        engine.set_ripple_mode("sequential")
        engine.start()
        for _ in range(7):
            engine.step()
        self.assertTrue(engine.is_bulb_brightened(1, 0))
        self.assertFalse(engine.is_bulb_brightened(0, 6))

        # Synced mode illuminates matching column in all rows
        engine.set_ripple_mode("synced")
        engine.active_step = 2
        self.assertTrue(engine.is_bulb_brightened(0, 2))
        self.assertTrue(engine.is_bulb_brightened(1, 2))
        self.assertFalse(engine.is_bulb_brightened(0, 1))


class TestChristmasLightsAppUI(unittest.TestCase):
    def test_app_controls_end_to_end(self) -> None:
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        root.withdraw()
        try:
            app = ChristmasLightsApp(root)
            self.assertEqual(app.status_var.get(), "Stopped")

            # Toggle Start / Stop
            app.toggle_display()
            self.assertTrue(app.engine.running)
            self.assertEqual(app.status_var.get(), "Running")

            # Change rows to 4, interval to 250ms, intensity to 70%
            app.rows_var.set(4)
            app._on_rows_changed()
            self.assertEqual(app.engine.rows, 4)

            app.interval_var.set(250)
            app._on_interval_spin()
            self.assertEqual(app.engine.interval_ms, 250)

            app._on_intensity_scale("70")
            self.assertAlmostEqual(app.engine.intensity, 0.70, places=2)

            # Select circle (2, 5) and customize color and size
            app.sel_row_var.set(2)
            app.sel_col_var.set(5)
            app._on_selector_changed()
            app._apply_color("#FF0099")
            app._on_radius_scale("40")
            self.assertEqual(app.engine.bulbs[1][4].color, "#FF0099")
            self.assertEqual(app.engine.bulbs[1][4].radius, 40)

            app.toggle_display()
            self.assertFalse(app.engine.running)
            self.assertEqual(app.status_var.get(), "Stopped")
        finally:
            app._cancel_timer()
            root.destroy()


if __name__ == "__main__":
    unittest.main()
