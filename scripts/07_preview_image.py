"""07_preview_image.py

Draws the picture that shows up when someone texts or posts a link to the map
(the "link preview" that iMessage, Slack, X and Facebook show).

It reads map/ga_counties.geojson (made by 06_build_map_data.py), colors each
county the same way the web map does, and writes a 1200 x 630 PNG, the size
link previews expect.

Output:
  map/preview.png

Run it after 06 with (matplotlib is only needed for this one picture, so it
isn't a project dependency):
  uv run --with matplotlib python scripts/07_preview_image.py
"""
import json
import math

import matplotlib
matplotlib.use("Agg")  # draw to a file, no window
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

GEOJSON_PATH = "map/ga_counties.geojson"
IMAGE_OUT = "map/preview.png"

# Same colors as map/index.html, so the preview matches the live map
COLORS = ["#d6e6f5", "#9ecae1", "#5ea3cf", "#2a6fae", "#0b3d7a"]
ZERO_COLOR = "#e8a33d"
METRIC = "providers_per_100k"

with open(GEOJSON_PATH) as f:
    counties = json.load(f)["features"]

# Same quantile breaks as makeBreaks() in map/index.html
values = sorted(c["properties"][METRIC] for c in counties if c["properties"][METRIC] > 0)
breaks = [values[i * len(values) // len(COLORS)] for i in range(1, len(COLORS))]


def color_for(value):
    if value == 0:
        return ZERO_COLOR
    i = 0
    while i < len(breaks) and value >= breaks[i]:
        i += 1
    return COLORS[i]


def outer_rings(geometry):
    """A county is a Polygon or a MultiPolygon; return the outside edge of each piece."""
    if geometry["type"] == "Polygon":
        return [geometry["coordinates"][0]]
    return [piece[0] for piece in geometry["coordinates"]]


# 1200 x 630 pixels = 12 x 6.3 inches at 100 dots per inch
fig = plt.figure(figsize=(12, 6.3), dpi=100, facecolor="white")

# Left side: the map
ax = fig.add_axes([0.02, 0.04, 0.46, 0.92])
for c in counties:
    for ring in outer_rings(c["geometry"]):
        ax.add_patch(Polygon(ring, facecolor=color_for(c["properties"][METRIC]),
                             edgecolor="white", linewidth=0.6))
ax.autoscale_view()
# Longitude degrees are shorter than latitude degrees this far north,
# so stretch the map to the right shape (Georgia is around 32.7 degrees N)
ax.set_aspect(1 / math.cos(math.radians(32.7)))
ax.axis("off")

# Right side: title and three headline numbers, computed from the same data
props = [c["properties"] for c in counties]
total = sum(p["total_providers"] for p in props)
no_provider = sum(1 for p in props if p["no_providers"])
surgery_gap = sum(1 for p in props if p["surgery_but_no_providers"])

text = fig.add_axes([0.52, 0, 0.46, 1])
text.axis("off")
dark, muted = "#1d2330", "#5b6475"
text.text(0, 0.86, "Georgia Anesthesia Access", fontsize=27, fontweight="bold", color=dark)
text.text(0, 0.78, "Who can put patients to sleep for surgery\nand childbirth, county by county",
          fontsize=16, color=muted, va="top", linespacing=1.4)
stats = [
    (f"{total:,}", "anesthesia providers in Georgia"),
    (f"{no_provider} of 159", "counties with no provider based there"),
    (f"{surgery_gap}", "counties with a surgical hospital but no provider"),
]
y = 0.55
for big, small in stats:
    text.text(0, y, big, fontsize=28, fontweight="bold", color="#0b3d7a")
    text.text(0, y - 0.065, small, fontsize=14, color=muted)
    y -= 0.17

fig.savefig(IMAGE_OUT, dpi=100, facecolor="white")
print(f"Preview image: {IMAGE_OUT}")
