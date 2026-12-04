<div align="center">

# 🎄 Christmas Lights

**An interactive, zero-dependency Python & Tkinter desktop app that renders a customizable rippling display of holiday lights.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-Tkinter%20(stdlib)-2C5E8A)](https://docs.python.org/3/library/tkinter.html)
[![Tests](https://img.shields.io/badge/Tests-unittest%20(9%20passing)-2EA44F)](#-testing)
[![License](https://img.shields.io/badge/License-TODO-lightgrey)](#-license)
[![Build Status](https://img.shields.io/badge/Build-TODO%20(No%20CI%20configured)-lightgrey)](#-roadmap)

</div>

---

## 📑 Table of Contents

- [📖 About the Project](#-about-the-project)
- [✨ Features](#-features)
- [🛠️ Tech Stack](#-tech-stack)
- [📸 Screenshots / Demo](#-screenshots--demo)
- [📂 Project Structure](#-project-structure)
- [⚙️ Getting Started](#-getting-started)
- [🧪 Testing](#-testing)
- [📡 Usage & Engine API Reference](#-usage--engine-api-reference)
- [🗺️ Roadmap](#-roadmap)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)
- [👤 Author / Contact](#-author--contact)
- [🙏 Acknowledgments](#-acknowledgments)

---

## 📖 About the Project

**Christmas Lights** simulates a string of rippling holiday lights in a desktop window. It draws seven colored circles per row against a dark canvas (`#0D1117`), advances a timer to brighten each bulb in turn, and returns the previous bulb to its resting intensity.

Inspired by the beginner **Christmas Lights** app challenge, it pairs a pure-Python state and color-blending engine (`lights_model.py`) with an interactive Tkinter canvas (`app.py`)—requiring no third-party packages to install or run.

---

## ✨ Features

- 🔴 **Seven-Bulb Row Display**: Renders seven colored circles per row (defaulting to Red, Orange, Yellow, Green, Cyan, Blue, and Magenta) with connecting wires, socket caps, glow halos, and glass highlights.
- ⏯️ **Start & Stop Toggle**: Start or stop the rippling animation at any time with live status feedback.
- ⏱️ **Real-Time Timer Interval**: Adjust the transition speed between `50 ms` and `3000 ms` (default `400 ms`) via slider or spinbox, even while running.
- 🎨 **Per-Circle Color Selection**: Click any circle on the canvas (or select by Row and Circle `1–7`) to pick any custom hex color or apply a quick preset swatch.
- 💡 **Adjustable Light Intensity**: Set peak brightness from `10%` to `100%`, dynamically scaling both bulb fill and outer glow rings.
- 📐 **Individual Circle Resizing**: Resize any individual circle independently between `12 px` and `52 px` radius (`26 px` default).
- 🪟 **1 to 7 Rows & Ripple Modes**: Display from `1` to `7` rows of lights with either **Sequential** (cascading across every bulb) or **Synced Rows** (column-synchronized) ripple patterns.
- 🔄 **One-Click Reset**: Restore default colors, sizes, timing, and single-row layout anytime.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend / GUI** | `tkinter`, `tkinter.ttk`, `tkinter.colorchooser` | Desktop window, responsive canvas rendering, controls, and color picker |
| **Backend / Engine** | Python 3 Standard Library (`dataclasses`, `typing`) | Ripple state machine, bounds clamping, and RGB/hex color interpolation |
| **Testing & Tooling** | `unittest`, `git` | Automated model and UI controller tests |

> **Note:** No database or external runtime dependencies are used.

---

## 📸 Screenshots / Demo

> **TODO:** Add screenshots or a GIF recording of the running Tkinter window under an `assets/` folder (for example, `assets/demo.png` or `assets/demo.gif`) and update the placeholders below.

```markdown
<!-- TODO: Replace with actual screenshot paths once captured -->
![Main Display](assets/screenshot-main.png)
![Multi-Row Display](assets/screenshot-multi-row.png)
```

---

## 📂 Project Structure

```text
Christmas-lights/
├── .gitignore                 # Excludes Python caches, virtualenvs, and macOS metadata
├── README.md                  # Project documentation
├── main.py                    # Application entry point (calls run_app())
├── app.py                     # Tkinter GUI, canvas renderer, and event handlers
├── lights_model.py            # Pure-Python light engine, config, and color math
└── tests/                     # Automated test suite
    └── test_lights_model.py   # Unit and Tkinter integration tests (9 tests)
```

---

## ⚙️ Getting Started

### ✅ Prerequisites

- **Python 3.10+** with **Tkinter** support included (verified with Python `3.14.3` and Tk `9.0` on macOS).
- **Git** (optional, for cloning the repository).

Check that Tkinter is available in your Python environment:

```bash
python3 -c "import tkinter as tk; print(tk.TkVersion)"
```

### 📥 Installation

```bash
# 1. Clone the repository
git clone https://github.com/pabitralenka07/Christmas-lights.git

# 2. Move into the project directory
cd Christmas-lights
```

No `pip install` step is needed because the app relies exclusively on Python's standard library.

### 🔑 Environment Variables

This application does not require any environment variables or `.env` configuration files.

### ▶️ Running the Project

Launch the desktop application:

```bash
python3 main.py
```

---

## 🧪 Testing

The test suite uses Python's built-in `unittest` module and covers hex color blending, start/stop transitions, predecessor dimming, interval/intensity/radius clamping, `1–7` row ripple modes, and end-to-end Tkinter UI controller callbacks.

Run all tests from the project root:

```bash
python3 -m unittest discover -s tests -v
```

> **Note:** `TestChristmasLightsAppUI` creates a hidden `tk.Tk()` window and automatically skips if no graphical display is available (for example, in a headless CI container without Xvfb).

---

## 📡 Usage & Engine API Reference

### Interactive GUI Controls

| Control | Range / Options | Behavior |
| :--- | :--- | :--- |
| **Start / Stop Display** | Running / Stopped | Starts the ripple at circle 1 or stops and dims all bulbs |
| **Reset Defaults** | Button | Restores default colors, `26 px` radius, `400 ms` interval, `100%` intensity, and `1` row |
| **Interval (ms)** | `50` – `3000` ms | Controls timer step delay (updates immediately while running) |
| **Intensity (%)** | `10%` – `100%` | Sets brightened bulb intensity and outer glow halo strength |
| **Rows (1–7)** | `1` – `7` | Adds or removes rows of 7 bulbs dynamically |
| **Ripple Mode** | `Sequential` / `Synced Rows` | Cascades bulb-by-bulb across rows or illuminates matching columns together |
| **Selected Circle** | Click bulb or Row/Circle `1–7` | Opens color chooser, preset swatches, and size slider (`12` – `52` px) for that bulb |

### Core Engine API (`lights_model.py`)

<details>
<summary>Click to expand Python API reference for <code>ChristmasLightsEngine</code> and color helpers</summary>

#### `ChristmasLightsEngine`

| Method / Property | Signature | Description |
| :--- | :--- | :--- |
| `start()` | `() -> None` | Sets `running = True` and activates step `0` if idle |
| `stop()` | `() -> None` | Sets `running = False` and resets `active_step = -1` |
| `toggle()` | `() -> bool` | Toggles running state and returns the new boolean state |
| `step()` | `() -> int` | Advances `active_step` modulo `cycle_length`, brightening the next bulb and dimming its predecessor |
| `set_rows(rows)` | `(int) -> int` | Clamps rows to `1..7` and preserves existing bulb configurations |
| `set_interval_ms(interval_ms)` | `(int) -> int` | Clamps interval to `50..3000` ms |
| `set_intensity(intensity)` | `(float) -> float` | Clamps brightened intensity to `0.10..1.00` |
| `set_ripple_mode(mode)` | `("sequential" \| "synced") -> str` | Sets multi-row ripple behavior |
| `set_bulb_color(row, col, color)` | `(int, int, str) -> str` | Sets normalized `#RRGGBB` color for `(row, col)` |
| `set_bulb_radius(row, col, radius)` | `(int, int, int) -> int` | Clamps circle radius to `12..52` px for `(row, col)` |
| `is_bulb_brightened(row, col)` | `(int, int) -> bool` | Returns whether `(row, col)` is active on the current step |
| `bulb_render_color(row, col)` | `(int, int, str) -> str` | Computes the rendered `#RRGGBB` fill blended against background `#0D1117` |

#### Color Utility Functions

```python
from lights_model import ChristmasLightsEngine, blend_colors, normalize_hex_color

engine = ChristmasLightsEngine(rows=2, interval_ms=300, intensity=0.85)
engine.set_bulb_color(0, 0, "#ff0")       # -> "#FFFF00"
engine.set_bulb_radius(0, 0, 36)
engine.start()
engine.step()

print(engine.is_bulb_brightened(0, 1))    # True
print(engine.bulb_render_color(0, 1))     # Hex color at 85% intensity
print(blend_colors("#0D1117", "#FF2A2A", 0.5))
```

</details>

---

## 🗺️ Roadmap

- [x] Draw 7 colored circles in a row with timer-based intensity rippling
- [x] Start / Stop toggle button and adjustable timer interval (`50–3000 ms`)
- [x] Per-circle color picker, intensity slider, individual circle sizing, and `1–7` rows
- [ ] **TODO:** Add screenshots / demo GIF to `assets/`
- [ ] **TODO:** Add a `LICENSE` file (e.g., MIT)
- [ ] **TODO:** Add GitHub Actions CI workflow for automated test runs (`xvfb-run` on Linux / macOS)
- [ ] **TODO:** Optional preset patterns (wave, alternating, random sparkle) and save/load configuration

---

## 🤝 Contributing

Contributions are welcome!

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/your-feature`)
3. **Commit** your changes (`git commit -m "Add your feature"`)
4. **Push** to your branch (`git push origin feature/your-feature`)
5. **Open** a Pull Request

Please make sure `python3 -m unittest discover -s tests -v` passes before opening a PR.

---

## 📄 License

> **TODO:** No `LICENSE` file is currently present in this repository. Add a `LICENSE` file (for example, MIT License) and update the badge at the top of this README.

---

## 👤 Author / Contact

- **Pabitra Lenka** — GitHub: [@pabitralenka07](https://github.com/pabitralenka07)
- **TODO:** Add preferred contact links (website, LinkedIn, or email) if you want them public.

---

## 🙏 Acknowledgments

- Inspired by the [App Ideas Collection — Christmas Lights](https://github.com/florinpop17/app-ideas) specification.
- Built with Python and Tkinter.
