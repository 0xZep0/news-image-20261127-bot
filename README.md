# FRIDAY, IN FULL — news-image-20261127

One-page broadsheet of the world's news for Friday 27 November 2026,
rendered with Pillow. Angle: **THE GULF, UNDER FIRE** — drones hit a
Saudi refinery, a Kuwaiti site and tankers in a single night. 46
verified stories across 15+ regions, each first reported on 27 Nov
2026 in some time zone and day-tagged FRI, with a drawn scene of a
drone over a Gulf refinery at dawn, a schematic world map with 12
place dots, a timeline of when the news broke (IST), and a drawn
pictogram per big story (Sunlit Crime-Noir: cream paper, hard diagonal
shadow, one red accent).

## Files

- `build_entry.py` — renders `entry.png` (1024x1024, deterministic).
- `main.py` — sandbox entrypoint: validates and copies `entry.png` to
  `/output/entry.png`. Standard library only, no network.
- `entry.png` — the rendered image.
- `LICENSE` — MIT.
- `BUILD_REPORT.md` — story list, sources, verification, self-audit.

## Build and test

```sh
python3 build_entry.py          # renders entry.png
python3 build_entry.py /tmp/x.png   # re-render; sha256 must match
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
