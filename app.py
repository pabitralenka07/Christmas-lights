"""Tkinter desktop UI for the Christmas Lights display."""

from __future__ import annotations

import tkinter as tk
from tkinter import colorchooser, ttk

from lights_model import (
    CANVAS_BG_HEX,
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
)

WIRE_COLOR = "#2B3830"
SOCKET_COLOR = "#4B5563"
SOCKET_RIM_COLOR = "#6B7280"
SELECTION_RING_COLOR = "#F8FAFC"


class ChristmasLightsApp:
    """Interactive Tkinter application rendering a rippling grid of Christmas lights."""

    def __init__(self, root: tk.Tk, engine: ChristmasLightsEngine | None = None) -> None:
        self.root = root
        self.engine = engine or ChristmasLightsEngine()
        self.selected_row = 0
        self.selected_col = 0
        self._after_id: str | None = None
        self._suppress_scale_callbacks = False
        self._bulb_hitboxes: list[tuple[int, int, float, float, float]] = []

        self.root.title("Christmas Lights")
        self.root.minsize(1020, 500)
        self.root.geometry("1080x640")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._init_variables()
        self._build_ui()
        self._sync_selected_controls()
        self._redraw_canvas()

    def _init_variables(self) -> None:
        self.status_var = tk.StringVar(value="Stopped")
        self.interval_var = tk.IntVar(value=self.engine.interval_ms)
        self.intensity_var = tk.IntVar(value=int(round(self.engine.intensity * 100)))
        self.rows_var = tk.IntVar(value=self.engine.rows)
        self.ripple_mode_var = tk.StringVar(value=self.engine.ripple_mode)
        self.sel_row_var = tk.IntVar(value=1)
        self.sel_col_var = tk.IntVar(value=1)
        self.sel_radius_var = tk.IntVar(value=self.engine.bulbs[0][0].radius)

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=12)
        outer.pack(fill=tk.BOTH, expand=True)

        # Header & primary Start/Stop controls
        header = ttk.Frame(outer)
        header.pack(fill=tk.X, pady=(0, 10))

        title_lbl = ttk.Label(header, text="Christmas Lights Display", font=("Helvetica", 18, "bold"))
        title_lbl.pack(side=tk.LEFT)

        controls_right = ttk.Frame(header)
        controls_right.pack(side=tk.RIGHT)

        self.status_badge = ttk.Label(controls_right, textvariable=self.status_var, width=10, anchor=tk.CENTER)
        self.status_badge.pack(side=tk.LEFT, padx=(0, 8))

        self.toggle_btn = ttk.Button(controls_right, text="Start Display", command=self.toggle_display, width=14)
        self.toggle_btn.pack(side=tk.LEFT, padx=(0, 6))

        ttk.Button(controls_right, text="Reset Defaults", command=self.reset_defaults).pack(side=tk.LEFT)

        # Light stage canvas
        canvas_frame = ttk.Frame(outer)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.canvas = tk.Canvas(
            canvas_frame,
            bg=CANVAS_BG_HEX,
            highlightthickness=1,
            highlightbackground="#2D333B",
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._redraw_canvas())
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        # Control panels below canvas
        panels = ttk.Frame(outer)
        panels.pack(fill=tk.X)
        panels.columnconfigure(0, weight=1, uniform="panels")
        panels.columnconfigure(1, weight=1, uniform="panels")

        self._build_display_controls(panels)
        self._build_bulb_editor(panels)

    def _build_display_controls(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Display & Timing", padding=10)
        frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        frame.columnconfigure(1, weight=1)

        # Interval slider + value
        ttk.Label(frame, text="Interval (ms):").grid(row=0, column=0, sticky="w", pady=4)
        interval_scale = ttk.Scale(
            frame,
            from_=MIN_INTERVAL_MS,
            to=MAX_INTERVAL_MS,
            orient=tk.HORIZONTAL,
        )
        interval_scale.set(self.engine.interval_ms)
        interval_scale.configure(command=self._on_interval_scale)
        interval_scale.grid(row=0, column=1, sticky="ew", padx=8)
        self.interval_scale = interval_scale

        interval_spin = ttk.Spinbox(
            frame,
            from_=MIN_INTERVAL_MS,
            to=MAX_INTERVAL_MS,
            increment=25,
            textvariable=self.interval_var,
            width=6,
            command=self._on_interval_spin,
        )
        interval_spin.grid(row=0, column=2, sticky="e")
        interval_spin.bind("<Return>", lambda _e: self._on_interval_spin())
        interval_spin.bind("<FocusOut>", lambda _e: self._on_interval_spin())

        # Intensity slider + percentage
        ttk.Label(frame, text="Intensity (%):").grid(row=1, column=0, sticky="w", pady=4)
        self.intensity_label = ttk.Label(frame, text=f"{self.intensity_var.get()}%", width=6, anchor="e")
        self.intensity_label.grid(row=1, column=2, sticky="e")

        intensity_scale = ttk.Scale(
            frame,
            from_=10,
            to=100,
            orient=tk.HORIZONTAL,
        )
        intensity_scale.set(self.intensity_var.get())
        intensity_scale.configure(command=self._on_intensity_scale)
        intensity_scale.grid(row=1, column=1, sticky="ew", padx=8)
        self.intensity_scale = intensity_scale

        # Rows selector (1..7) & Ripple mode
        row_box = ttk.Frame(frame)
        row_box.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(6, 0))

        ttk.Label(row_box, text="Rows (1–7):").pack(side=tk.LEFT)
        rows_spin = ttk.Spinbox(
            row_box,
            from_=MIN_ROWS,
            to=MAX_ROWS,
            textvariable=self.rows_var,
            width=3,
            command=self._on_rows_changed,
        )
        rows_spin.pack(side=tk.LEFT, padx=(4, 12))
        rows_spin.bind("<Return>", lambda _e: self._on_rows_changed())
        rows_spin.bind("<FocusOut>", lambda _e: self._on_rows_changed())

        ttk.Label(row_box, text="Ripple:").pack(side=tk.LEFT)
        ttk.Radiobutton(
            row_box,
            text="Sequential",
            value="sequential",
            variable=self.ripple_mode_var,
            command=self._on_ripple_mode_changed,
        ).pack(side=tk.LEFT, padx=(6, 6))
        ttk.Radiobutton(
            row_box,
            text="Synced Rows",
            value="synced",
            variable=self.ripple_mode_var,
            command=self._on_ripple_mode_changed,
        ).pack(side=tk.LEFT, padx=(0, 2))

    def _build_bulb_editor(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Selected Circle (click any circle above)", padding=10)
        frame.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        frame.columnconfigure(1, weight=1)

        # Row & circle index selectors
        selector_row = ttk.Frame(frame)
        selector_row.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 6))

        ttk.Label(selector_row, text="Row:").pack(side=tk.LEFT)
        self.sel_row_spin = ttk.Spinbox(
            selector_row,
            from_=1,
            to=self.engine.rows,
            textvariable=self.sel_row_var,
            width=3,
            command=self._on_selector_changed,
        )
        self.sel_row_spin.pack(side=tk.LEFT, padx=(4, 10))
        self.sel_row_spin.bind("<Return>", lambda _e: self._on_selector_changed())

        ttk.Label(selector_row, text="Circle (1–7):").pack(side=tk.LEFT)
        self.sel_col_spin = ttk.Spinbox(
            selector_row,
            from_=1,
            to=COLS_PER_ROW,
            textvariable=self.sel_col_var,
            width=3,
            command=self._on_selector_changed,
        )
        self.sel_col_spin.pack(side=tk.LEFT, padx=(4, 10))
        self.sel_col_spin.bind("<Return>", lambda _e: self._on_selector_changed())

        # Color swatch & chooser button
        self.color_swatch = tk.Canvas(selector_row, width=24, height=20, highlightthickness=1, highlightbackground="#888")
        self.color_swatch.pack(side=tk.LEFT, padx=(2, 6))
        self.color_swatch.bind("<Button-1>", lambda _e: self._pick_color())

        ttk.Button(selector_row, text="Choose Color…", width=14, command=self._pick_color).pack(side=tk.LEFT)

        # Circle size slider
        ttk.Label(frame, text="Circle Size (px):").grid(row=1, column=0, sticky="w", pady=4)
        self.radius_label = ttk.Label(frame, text=f"{self.engine.bulbs[0][0].radius} px", width=7, anchor="e")
        self.radius_label.grid(row=1, column=2, sticky="e")

        self.radius_scale = ttk.Scale(
            frame,
            from_=MIN_RADIUS,
            to=MAX_RADIUS,
            orient=tk.HORIZONTAL,
        )
        self.radius_scale.set(self.engine.bulbs[0][0].radius)
        self.radius_scale.configure(command=self._on_radius_scale)
        self.radius_scale.grid(row=1, column=1, sticky="ew", padx=8)

        # Quick color swatches
        swatches_row = ttk.Frame(frame)
        swatches_row.grid(row=2, column=0, columnspan=3, sticky="w", pady=(6, 0))
        ttk.Label(swatches_row, text="Presets:").pack(side=tk.LEFT, padx=(0, 6))
        for hex_color in (*DEFAULT_COLORS, "#FFFFFF"):
            swatch = tk.Canvas(swatches_row, width=20, height=20, highlightthickness=1, highlightbackground="#555", cursor="hand2")
            swatch.create_rectangle(0, 0, 22, 22, fill=hex_color, outline="")
            swatch.pack(side=tk.LEFT, padx=2)
            swatch.bind("<Button-1>", lambda _e, c=hex_color: self._apply_color(c))

    # ------------------------------------------------------------------
    # Event handlers & control callbacks
    # ------------------------------------------------------------------

    def toggle_display(self) -> None:
        running = self.engine.toggle()
        if running:
            self.toggle_btn.configure(text="Stop Display")
            self.status_var.set("Running")
            self._redraw_canvas()
            self._schedule_next_tick()
        else:
            self._cancel_timer()
            self.toggle_btn.configure(text="Start Display")
            self.status_var.set("Stopped")
            self._redraw_canvas()

    def reset_defaults(self) -> None:
        was_running = self.engine.running
        self._cancel_timer()
        self.engine = ChristmasLightsEngine()
        if was_running:
            self.engine.start()
        self.selected_row = 0
        self.selected_col = 0
        self.interval_var.set(self.engine.interval_ms)
        pct = int(round(self.engine.intensity * 100))
        self.intensity_var.set(pct)
        self._suppress_scale_callbacks = True
        try:
            self.interval_scale.set(self.engine.interval_ms)
            self.intensity_scale.set(pct)
        finally:
            self._suppress_scale_callbacks = False
        self.intensity_label.configure(text=f"{pct}%")
        self.rows_var.set(self.engine.rows)
        self.ripple_mode_var.set(self.engine.ripple_mode)
        self.sel_row_spin.configure(to=self.engine.rows)
        self._sync_selected_controls()
        self._redraw_canvas()
        if self.engine.running:
            self._schedule_next_tick()

    def _schedule_next_tick(self) -> None:
        self._cancel_timer()
        if self.engine.running:
            self._after_id = self.root.after(self.engine.interval_ms, self._on_timer_tick)

    def _cancel_timer(self) -> None:
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
            self._after_id = None

    def _on_timer_tick(self) -> None:
        self._after_id = None
        if not self.engine.running:
            return
        self.engine.step()
        self._redraw_canvas()
        self._schedule_next_tick()

    def _on_interval_scale(self, value: str) -> None:
        if self._suppress_scale_callbacks:
            return
        ms = self.engine.set_interval_ms(int(float(value)))
        self.interval_var.set(ms)
        if self.engine.running:
            self._schedule_next_tick()

    def _on_interval_spin(self) -> None:
        try:
            raw = int(self.interval_var.get())
        except (tk.TclError, ValueError):
            raw = self.engine.interval_ms
        ms = self.engine.set_interval_ms(raw)
        self.interval_var.set(ms)
        self._suppress_scale_callbacks = True
        try:
            self.interval_scale.set(ms)
        finally:
            self._suppress_scale_callbacks = False
        if self.engine.running:
            self._schedule_next_tick()

    def _on_intensity_scale(self, value: str) -> None:
        if self._suppress_scale_callbacks:
            return
        pct = max(10, min(100, int(round(float(value)))))
        self.intensity_var.set(pct)
        self.engine.set_intensity(pct / 100.0)
        self.intensity_label.configure(text=f"{pct}%")
        self._redraw_canvas()

    def _on_rows_changed(self) -> None:
        try:
            raw = int(self.rows_var.get())
        except (tk.TclError, ValueError):
            raw = self.engine.rows
        rows = self.engine.set_rows(raw)
        self.rows_var.set(rows)
        self.sel_row_spin.configure(to=rows)
        if self.selected_row >= rows:
            self.selected_row = rows - 1
        self._sync_selected_controls()
        self._redraw_canvas()

    def _on_ripple_mode_changed(self) -> None:
        mode = self.ripple_mode_var.get()
        if mode in ("sequential", "synced"):
            self.engine.set_ripple_mode(mode)  # type: ignore[arg-type]
            self._redraw_canvas()

    def _on_selector_changed(self) -> None:
        try:
            r = int(self.sel_row_var.get()) - 1
            c = int(self.sel_col_var.get()) - 1
        except (tk.TclError, ValueError):
            self._sync_selected_controls()
            return
        self.selected_row = max(0, min(self.engine.rows - 1, r))
        self.selected_col = max(0, min(COLS_PER_ROW - 1, c))
        self._sync_selected_controls()
        self._redraw_canvas()

    def _on_radius_scale(self, value: str) -> None:
        if self._suppress_scale_callbacks:
            return
        radius = self.engine.set_bulb_radius(self.selected_row, self.selected_col, int(round(float(value))))
        self.sel_radius_var.set(radius)
        self.radius_label.configure(text=f"{radius} px")
        self._redraw_canvas()

    def _pick_color(self) -> None:
        current = self.engine.bulbs[self.selected_row][self.selected_col].color
        chosen = colorchooser.askcolor(color=current, title="Select Circle Color", parent=self.root)
        if chosen and chosen[1]:
            self._apply_color(chosen[1])

    def _apply_color(self, hex_color: str) -> None:
        self.engine.set_bulb_color(self.selected_row, self.selected_col, hex_color)
        self._sync_selected_controls()
        self._redraw_canvas()

    def _on_canvas_click(self, event: tk.Event) -> None:
        for row, col, cx, cy, radius in self._bulb_hitboxes:
            hit_radius = max(radius + 8, 22)
            dx = event.x - cx
            dy = event.y - cy
            if dx * dx + dy * dy <= hit_radius * hit_radius:
                self.selected_row = row
                self.selected_col = col
                self._sync_selected_controls()
                self._redraw_canvas()
                return

    def _sync_selected_controls(self) -> None:
        bulb = self.engine.bulbs[self.selected_row][self.selected_col]
        self.sel_row_var.set(self.selected_row + 1)
        self.sel_col_var.set(self.selected_col + 1)
        self.sel_radius_var.set(bulb.radius)
        self._suppress_scale_callbacks = True
        try:
            self.radius_scale.set(bulb.radius)
        finally:
            self._suppress_scale_callbacks = False
        self.radius_label.configure(text=f"{bulb.radius} px")
        self.color_swatch.delete("all")
        self.color_swatch.create_rectangle(0, 0, 26, 22, fill=bulb.color, outline="")

    # ------------------------------------------------------------------
    # Canvas rendering
    # ------------------------------------------------------------------

    def _redraw_canvas(self) -> None:
        self.canvas.delete("all")
        self._bulb_hitboxes.clear()

        width = max(self.canvas.winfo_width(), 640)
        height = max(self.canvas.winfo_height(), 280)

        rows = self.engine.rows
        cols = COLS_PER_ROW

        margin_x = 64
        margin_y = 36
        usable_w = max(width - 2 * margin_x, 300)
        usable_h = max(height - 2 * margin_y, 140)

        col_spacing = usable_w / cols
        row_spacing = usable_h / rows
        max_fit_radius = min(col_spacing * 0.36, row_spacing * 0.34)

        for r in range(rows):
            cy = margin_y + row_spacing * (r + 0.5)
            centers: list[tuple[float, float, int]] = []
            wire_points: list[float] = []

            for c in range(cols):
                cx = margin_x + col_spacing * (c + 0.5)
                bulb = self.engine.bulbs[r][c]
                draw_radius = max(8, min(bulb.radius, max_fit_radius))
                centers.append((cx, cy, int(round(draw_radius))))
                wire_y = cy - draw_radius - 6
                if c == 0:
                    wire_points.extend([max(16.0, cx - col_spacing * 0.45), wire_y - 4])
                wire_points.extend([cx, wire_y])
                if c < cols - 1:
                    next_r = min(self.engine.bulbs[r][c + 1].radius, max_fit_radius)
                    mid_y = (wire_y + (cy - next_r - 6)) / 2 + 8
                    wire_points.extend([cx + col_spacing * 0.5, mid_y])
                else:
                    wire_points.extend([min(width - 16.0, cx + col_spacing * 0.45), wire_y - 4])

            self.canvas.create_line(*wire_points, fill=WIRE_COLOR, width=3, smooth=True)

            for c, (cx, cy, radius) in enumerate(centers):
                self._draw_bulb(r, c, cx, cy, radius)
                self._bulb_hitboxes.append((r, c, cx, cy, float(radius)))

    def _draw_bulb(self, row: int, col: int, cx: float, cy: float, radius: int) -> None:
        bulb = self.engine.bulbs[row][col]
        bright = self.engine.is_bulb_brightened(row, col)
        fill_color = self.engine.bulb_render_color(row, col)

        # Glow halos when brightened, scaled by engine intensity
        if bright:
            intensity = self.engine.intensity
            for scale, alpha_factor in ((1.75, 0.16), (1.45, 0.28), (1.22, 0.44)):
                halo_r = radius * scale
                halo_color = blend_colors(CANVAS_BG_HEX, bulb.color, intensity * alpha_factor)
                self.canvas.create_oval(
                    cx - halo_r,
                    cy - halo_r,
                    cx + halo_r,
                    cy + halo_r,
                    fill=halo_color,
                    outline="",
                )

        # Selection indicator ring (drawn behind the socket cap so it never cuts across it)
        if row == self.selected_row and col == self.selected_col:
            sel_r = radius + 6
            self.canvas.create_oval(
                cx - sel_r,
                cy - sel_r,
                cx + sel_r,
                cy + sel_r,
                outline=SELECTION_RING_COLOR,
                dash=(4, 3),
                width=1.5,
            )

        # Socket cap above circle
        cap_w = max(5, radius * 0.28)
        cap_h = max(6, radius * 0.26)
        self.canvas.create_rectangle(
            cx - cap_w,
            cy - radius - cap_h * 0.75,
            cx + cap_w,
            cy - radius + cap_h * 0.25,
            fill=SOCKET_COLOR,
            outline=SOCKET_RIM_COLOR,
            width=1,
        )

        # Main colored circle
        outline_color = (
            blend_colors(bulb.color, "#FFFFFF", 0.35)
            if bright
            else blend_colors(CANVAS_BG_HEX, bulb.color, 0.35)
        )
        self.canvas.create_oval(
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius,
            fill=fill_color,
            outline=outline_color,
            width=2 if bright else 1,
        )

        # Specular glass highlight dot
        hl_r = max(2, radius * 0.22)
        hl_x = cx - radius * 0.34
        hl_y = cy - radius * 0.34
        hl_strength = 0.65 if bright else 0.18
        hl_color = blend_colors(fill_color, "#FFFFFF", hl_strength)
        self.canvas.create_oval(
            hl_x - hl_r,
            hl_y - hl_r,
            hl_x + hl_r,
            hl_y + hl_r,
            fill=hl_color,
            outline="",
        )

    def _on_close(self) -> None:
        self._cancel_timer()
        self.root.destroy()


def run_app() -> None:
    """Launch the Christmas Lights Tkinter GUI."""
    root = tk.Tk()
    ChristmasLightsApp(root)
    root.mainloop()
