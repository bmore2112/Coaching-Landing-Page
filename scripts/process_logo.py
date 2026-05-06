"""
Cleanly remove the solid black background from the AGENCY logo.
The source already has the neon glow baked in — we preserve it exactly,
just swap solid black for transparency so it can sit on dark UI.
"""

from PIL import Image
import sys
from pathlib import Path

SRC = Path(r"C:\Users\premi\Downloads\Telegram Desktop\photo_2026-05-05_12-39-54.jpg")
OUT_DIR = Path(r"C:\Users\premi\Coaching-Landing-Page\assets")
OUT = OUT_DIR / "pfg-coaching-logo.png"

# Pixels at or below this brightness become fully transparent (pure black bg).
PURE_BLACK = 8

# Pixels between PURE_BLACK and FEATHER_END get scaled alpha so the
# baked-in neon glow halo fades out smoothly into transparency
# instead of getting a hard cutoff.
FEATHER_END = 60


def remove_black_bg(img: Image.Image) -> Image.Image:
    img = img.convert("RGBA")
    pixels = img.load()
    w, h = img.size
    span = FEATHER_END - PURE_BLACK
    for y in range(h):
        for x in range(w):
            r, g, b, _ = pixels[x, y]
            brightness = max(r, g, b)
            if brightness <= PURE_BLACK:
                pixels[x, y] = (0, 0, 0, 0)
            elif brightness < FEATHER_END:
                a = int(((brightness - PURE_BLACK) / span) * 255)
                pixels[x, y] = (r, g, b, a)
            # else: keep RGB and full opacity
    return img


def main() -> int:
    if not SRC.exists():
        print(f"Source not found: {SRC}", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    src = Image.open(SRC)
    print(f"Source: {src.size} {src.mode}")

    result = remove_black_bg(src)

    bbox = result.getbbox()
    if bbox:
        pad = 12
        x0, y0, x1, y1 = bbox
        x0 = max(0, x0 - pad)
        y0 = max(0, y0 - pad)
        x1 = min(result.width, x1 + pad)
        y1 = min(result.height, y1 + pad)
        result = result.crop((x0, y0, x1, y1))

    result.save(OUT, "PNG", optimize=True)
    print(f"Wrote: {OUT} ({result.size})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
