#!/usr/bin/env python3
"""Entrypoint: write the pre-rendered broadsheet to /output/entry.png.

Standard library only. The grading sandbox has no Pillow and no fonts,
so this program draws nothing: it validates the bundled PNG (magic
bytes, dimensions, size cap) and copies it byte-identical. The image
is produced locally by build_entry.py (Pillow), which ships in this
repository alongside it.
"""

import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
WANT_WIDTH = 1024
WANT_HEIGHT = 1024
SIZE_LIMIT = 1048576


def header_size(path):
    """Return (width, height) from a PNG IHDR chunk, or raise."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file: %s" % path)
    if head[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR: %s" % path)
    return struct.unpack(">II", head[16:24])


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height = header_size(source)
    if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
        raise SystemExit("entry.png is %dx%d, expected %dx%d"
                         % (width, height, WANT_WIDTH, WANT_HEIGHT))
    size = os.path.getsize(source)
    if size > SIZE_LIMIT:
        raise SystemExit("entry.png is %d bytes, over the %d limit"
                         % (size, SIZE_LIMIT))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)
    print("copied entry.png (%dx%d, %d bytes) to %s"
          % (width, height, size, dest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
