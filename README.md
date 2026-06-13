# mac-hud-overlay

Create a small click-through macOS HUD overlay from Python.

```python
from time import sleep

from mac_hud_overlay import HUDStyle, create

style = HUDStyle(
  width=720,
  height=96,
  vertical_position="top",
  y_offset=96,
  background_color="#151515",
  background_alpha=0.82,
  text_color="#f8f8f8",
  font_size=32,
  corner_radius=24,
  padding_x=32,
)

with create("Click-through overlay", style=style) as hud:
  sleep(3)

print("closed")
```

The overlay is shown while the context manager is open and closes automatically
when the block exits, including exception exits.

Call `create()` and `HUD` methods from the Python main thread.

You can pass style options directly when creating a HUD.

```python
with create(
  "Saved",
  width=320,
  height=72,
  horizontal_position="right",
  vertical_position="bottom",
  x_offset=32,
  y_offset=32,
  background_color="#0b5fff",
  background_alpha=0.9,
  text_color="#ffffff",
  font_size=24,
  font_weight="bold",
  corner_radius=18,
  has_shadow=True,
):
  sleep(1)
```
