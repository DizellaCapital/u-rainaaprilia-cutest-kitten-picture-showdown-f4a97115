"""Cutest Kitten Picture Showdown — entry program.

Reads the AI-generated kitten picture bundled with this repo
(assets/kitten.jpg) and writes it byte-identical to
$MAKEFUN_OUTPUT_DIR/entry.png (fallback: /output/entry.png),
then validates the written file against the bounty gate:
a whole JPEG, at most 1 MiB and at most 1024 by 1024 pixels.

Stdlib only. No network, no subprocesses, no image libraries:
the JPEG is copied as bytes and checked by parsing its markers.
The output path is always entry.png, whatever the source name,
because the bounty gate names that file.
"""

import hashlib
import os
import struct
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "assets", "kitten.jpg")
MAX_BYTES = 1048576
MAX_DIM = 1024


def read_jpeg_dimensions(data):
    """Parse SOF0/SOF2 markers; return (width, height) or raise."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError("not a JPEG: missing SOI marker")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("not a JPEG: missing EOI marker")
    pos = 2
    while pos + 9 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("bad JPEG marker at offset %d" % pos)
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + size
    raise ValueError("no SOF marker found")


def main():
    with open(ASSET, "rb") as fh:
        data = fh.read()
    width, height = read_jpeg_dimensions(data)
    if len(data) > MAX_BYTES:
        raise SystemExit("gate fail: %d bytes > 1 MiB" % len(data))
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit("gate fail: %dx%d > 1024x1024" % (width, height))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        raise SystemExit("read-back mismatch")
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (out_path, width, height, len(written),
             hashlib.sha256(written).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
