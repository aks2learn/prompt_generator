"""Generate the Prompt Agent app icon (.ico) — run once during setup."""

import struct
import zlib

def create_ico(path: str) -> None:
    sizes = [16, 32, 48, 256]
    images = []

    for size in sizes:
        images.append(_build_png(size))

    # ICO header: reserved(2) + type(2) + count(2)
    header = struct.pack("<HHH", 0, 1, len(images))

    # Calculate offsets: header(6) + entries(16 each) + image data
    offset = 6 + 16 * len(images)
    entries = b""
    for i, (size, data) in enumerate(zip(sizes, images)):
        w = 0 if size == 256 else size
        h = 0 if size == 256 else size
        entries += struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(data), offset)
        offset += len(data)

    with open(path, "wb") as f:
        f.write(header + entries)
        for data in images:
            f.write(data)


def _build_png(size: int) -> bytes:
    """Build a minimal PNG with a gradient purple circle + 'P' letter."""
    import io

    pixels = bytearray()
    cx, cy = size / 2, size / 2
    r = size / 2 - 1

    for y in range(size):
        pixels.append(0)  # PNG filter byte: None
        for x in range(size):
            dx, dy = x - cx, y - cy
            dist = (dx * dx + dy * dy) ** 0.5

            if dist <= r:
                t = dist / r
                # Gradient: #667eea -> #764ba2
                red = int(102 + (118 - 102) * t)
                green = int(126 + (75 - 126) * t)
                blue = int(234 + (162 - 234) * t)

                # Draw a "P" letter in white in the center region
                alpha = 255
                letter_alpha = _sample_P(x, y, size)
                if letter_alpha > 0:
                    blend = letter_alpha / 255
                    red = int(red * (1 - blend) + 255 * blend)
                    green = int(green * (1 - blend) + 255 * blend)
                    blue = int(blue * (1 - blend) + 255 * blend)

                # Smooth edge
                if dist > r - 1:
                    alpha = int(255 * (r - dist + 1))
                    alpha = max(0, min(255, alpha))

                pixels.extend([red, green, blue, alpha])
            else:
                pixels.extend([0, 0, 0, 0])

    raw = zlib.compress(bytes(pixels))
    return _make_png(size, size, raw)


def _sample_P(x: int, y: int, size: int) -> int:
    """Return 0-255 alpha for a blocky 'P' letter centered in the icon."""
    # Normalize to a 10x10 grid
    gx = int(x / size * 10)
    gy = int(y / size * 10)

    # 'P' shape on a 10x10 grid (rows 2-8, cols 3-7)
    p_pixels = {
        (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8),  # vertical bar
        (4, 2), (5, 2), (6, 2),                                     # top horizontal
        (4, 5), (5, 5), (6, 5),                                     # middle horizontal
        (7, 2), (7, 3), (7, 4), (7, 5),                             # right curve
        (6, 3), (6, 4),                                              # inner fill
    }

    if (gx, gy) in p_pixels:
        return 230
    return 0


def _make_png(w: int, h: int, compressed_data: bytes) -> bytes:
    """Assemble a minimal RGBA PNG file from pre-compressed IDAT data."""
    def chunk(ctype: bytes, data: bytes) -> bytes:
        c = ctype + data
        crc = zlib.crc32(c) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + c + struct.pack(">I", crc)

    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return sig + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed_data) + chunk(b"IEND", b"")


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompt_agent.ico")
    create_ico(out)
    print(f"Icon created: {out}")
