"""Core state, timer progression, and color/intensity calculations for Christmas Lights."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

COLS_PER_ROW = 7
MIN_ROWS = 1
MAX_ROWS = 7
MIN_INTERVAL_MS = 50
MAX_INTERVAL_MS = 3000
DEFAULT_INTERVAL_MS = 400
MIN_INTENSITY = 0.10
MAX_INTENSITY = 1.00
DEFAULT_INTENSITY = 1.00
MIN_RADIUS = 12
MAX_RADIUS = 52
DEFAULT_RADIUS = 26

DEFAULT_COLORS: tuple[str, ...] = (
    "#FF2A2A",  # Red
    "#FF8C1A",  # Orange
    "#FFD700",  # Yellow
    "#22DD44",  # Green
    "#00E5FF",  # Cyan
    "#2979FF",  # Blue
    "#E040FB",  # Magenta
)

CANVAS_BG_HEX = "#0D1117"
DIM_INTENSITY_FACTOR = 0.24

RippleMode = Literal["sequential", "synced"]


def normalize_hex_color(color: str) -> str:
    """Validate and normalize a 6-digit hex color string to uppercase `#RRGGBB`."""
    cleaned = color.strip()
    if not cleaned.startswith("#"):
        cleaned = f"#{cleaned}"
    if len(cleaned) == 4:
        cleaned = "#" + "".join(ch * 2 for ch in cleaned[1:])
    if len(cleaned) != 7:
        raise ValueError(f"Invalid hex color: {color!r}")
    int(cleaned[1:], 16)
    return cleaned.upper()


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    """Convert a `#RRGGBB` hex string to an `(r, g, b)` integer tuple."""
    norm = normalize_hex_color(color)
    return (int(norm[1:3], 16), int(norm[3:5], 16), int(norm[5:7], 16))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    """Convert an `(r, g, b)` tuple (0..255) to `#RRGGBB`."""
    r, g, b = (max(0, min(255, int(round(c)))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def blend_colors(color_a: str, color_b: str, t: float) -> str:
    """Linearly interpolate from `color_a` (t=0) to `color_b` (t=1)."""
    t = max(0.0, min(1.0, float(t)))
    ra, ga, ba = hex_to_rgb(color_a)
    rb, gb, bb = hex_to_rgb(color_b)
    return rgb_to_hex((
        ra + (rb - ra) * t,
        ga + (gb - ga) * t,
        ba + (bb - ba) * t,
    ))


def compute_display_color(
    base_color: str,
    intensity: float,
    background: str = CANVAS_BG_HEX,
) -> str:
    """Compute a bulb's rendered color by blending `base_color` against `background`."""
    return blend_colors(background, base_color, max(0.05, min(1.0, intensity)))


@dataclass
class BulbConfig:
    """Visual configuration of an individual light bulb."""

    color: str
    radius: int = DEFAULT_RADIUS

    def __post_init__(self) -> None:
        self.color = normalize_hex_color(self.color)
        self.radius = max(MIN_RADIUS, min(MAX_RADIUS, int(self.radius)))


@dataclass
class ChristmasLightsEngine:
    """Manages the grid of Christmas light bulbs and ripple state transitions."""

    rows: int = 1
    interval_ms: int = DEFAULT_INTERVAL_MS
    intensity: float = DEFAULT_INTENSITY
    ripple_mode: RippleMode = "sequential"
    running: bool = False
    active_step: int = -1
    bulbs: list[list[BulbConfig]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.rows = max(MIN_ROWS, min(MAX_ROWS, int(self.rows)))
        self.interval_ms = max(MIN_INTERVAL_MS, min(MAX_INTERVAL_MS, int(self.interval_ms)))
        self.intensity = max(MIN_INTENSITY, min(MAX_INTENSITY, float(self.intensity)))
        if not self.bulbs:
            self.bulbs = [self._default_row() for _ in range(self.rows)]
        else:
            self._sync_row_count()

    @staticmethod
    def _default_row() -> list[BulbConfig]:
        return [BulbConfig(color=DEFAULT_COLORS[col], radius=DEFAULT_RADIUS) for col in range(COLS_PER_ROW)]

    def _sync_row_count(self) -> None:
        while len(self.bulbs) < self.rows:
            self.bulbs.append(self._default_row())
        if len(self.bulbs) > self.rows:
            self.bulbs = self.bulbs[: self.rows]
        for row in self.bulbs:
            while len(row) < COLS_PER_ROW:
                col = len(row)
                row.append(BulbConfig(color=DEFAULT_COLORS[col], radius=DEFAULT_RADIUS))
            if len(row) > COLS_PER_ROW:
                del row[COLS_PER_ROW:]

    @property
    def total_bulbs(self) -> int:
        return self.rows * COLS_PER_ROW

    @property
    def cycle_length(self) -> int:
        return self.total_bulbs if self.ripple_mode == "sequential" else COLS_PER_ROW

    def start(self) -> None:
        """Start the light display; immediately lights the first bulb if idle."""
        self.running = True
        if self.active_step < 0:
            self.active_step = 0

    def stop(self) -> None:
        """Stop the light display and return all bulbs to normal intensity."""
        self.running = False
        self.active_step = -1

    def toggle(self) -> bool:
        """Toggle between running and stopped states; returns the new running state."""
        if self.running:
            self.stop()
        else:
            self.start()
        return self.running

    def step(self) -> int:
        """Advance the ripple by one tick so the next bulb brightens and its predecessor dims."""
        cycle = self.cycle_length
        self.active_step = (self.active_step + 1) % cycle
        return self.active_step

    def set_rows(self, rows: int) -> int:
        """Set the number of rows (1..7), preserving existing row configurations."""
        self.rows = max(MIN_ROWS, min(MAX_ROWS, int(rows)))
        self._sync_row_count()
        if self.active_step >= self.cycle_length:
            self.active_step = self.active_step % self.cycle_length
        return self.rows

    def set_interval_ms(self, interval_ms: int) -> int:
        """Update the timer interval in milliseconds."""
        self.interval_ms = max(MIN_INTERVAL_MS, min(MAX_INTERVAL_MS, int(interval_ms)))
        return self.interval_ms

    def set_intensity(self, intensity: float) -> float:
        """Update the brightened intensity (0.10..1.00)."""
        self.intensity = max(MIN_INTENSITY, min(MAX_INTENSITY, float(intensity)))
        return self.intensity

    def set_ripple_mode(self, mode: RippleMode) -> RippleMode:
        """Set how ripples travel across multiple rows ('sequential' or 'synced')."""
        if mode not in ("sequential", "synced"):
            raise ValueError(f"Unsupported ripple mode: {mode!r}")
        self.ripple_mode = mode
        if self.active_step >= self.cycle_length:
            self.active_step = self.active_step % self.cycle_length
        return self.ripple_mode

    def set_bulb_color(self, row: int, col: int, color: str) -> str:
        """Set the color of the bulb at `(row, col)`."""
        self._validate_coords(row, col)
        norm = normalize_hex_color(color)
        self.bulbs[row][col].color = norm
        return norm

    def set_bulb_radius(self, row: int, col: int, radius: int) -> int:
        """Set the circle radius in pixels for the bulb at `(row, col)`."""
        self._validate_coords(row, col)
        clamped = max(MIN_RADIUS, min(MAX_RADIUS, int(radius)))
        self.bulbs[row][col].radius = clamped
        return clamped

    def reset_bulbs(self) -> None:
        """Restore all rows to the default 7 colors and default radius."""
        self.bulbs = [self._default_row() for _ in range(self.rows)]

    def is_bulb_brightened(self, row: int, col: int) -> bool:
        """Return True if the bulb at `(row, col)` is currently brightened."""
        self._validate_coords(row, col)
        if self.active_step < 0:
            return False
        if self.ripple_mode == "synced":
            return col == (self.active_step % COLS_PER_ROW)
        linear_index = row * COLS_PER_ROW + col
        return linear_index == (self.active_step % self.total_bulbs)

    def bulb_intensity(self, row: int, col: int) -> float:
        """Return the effective intensity (0..1) for the bulb at `(row, col)`."""
        if self.is_bulb_brightened(row, col):
            return self.intensity
        return max(0.08, self.intensity * DIM_INTENSITY_FACTOR)

    def bulb_render_color(self, row: int, col: int, background: str = CANVAS_BG_HEX) -> str:
        """Return the rendered hex fill color for `(row, col)` given its current intensity."""
        bulb = self.bulbs[row][col]
        return compute_display_color(bulb.color, self.bulb_intensity(row, col), background)

    def _validate_coords(self, row: int, col: int) -> None:
        if not (0 <= row < self.rows):
            raise IndexError(f"Row {row} out of range 0..{self.rows - 1}")
        if not (0 <= col < COLS_PER_ROW):
            raise IndexError(f"Column {col} out of range 0..{COLS_PER_ROW - 1}")
