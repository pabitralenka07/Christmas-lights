# Christmas Lights (Python / Tkinter)

A desktop Christmas Lights display built with Python's standard library (`tkinter`).

## Features

- **7 Colored Circles per Row**: Renders a string of seven glowing light bulbs (defaulting to Red, Orange, Yellow, Green, Cyan, Blue, and Magenta) on a dark backdrop with connecting wires and glow halos.
- **Start & Stop Control**: Toggle the rippling light display at any time.
- **Adjustable Timer Interval**: Control how fast the ripple advances (`50 ms` – `3000 ms`) in real time.
- **Per-Circle Color Picker**: Click any circle on the canvas (or choose its Row and Circle number) and pick any custom color or preset swatch.
- **Adjustable Intensity**: Set the peak brightness (`10%` – `100%`) affecting both bulb fill and glow halo.
- **Individual Circle Resizing**: Adjust the radius (`12 px` – `52 px`) of any circle independently.
- **1 to 7 Rows**: Choose between 1 and 7 rows of lights, with **Sequential** (string-wide) or **Synced Rows** ripple patterns.

## Running the App

```bash
python3 main.py
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```
