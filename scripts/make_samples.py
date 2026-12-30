"""Make every sample asset of the demo: python scripts/make_samples.py  (needs Pillow).

Nothing here is real reference data. Tables are filled by simple arithmetic or placeholder
words, and the pictures are plain shapes marked SAMPLE.
"""
import csv
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ROOT))

GALLERIES = {"panchayatan": 3, "drashti-map": 3, "samran": 3, "mandover": 3}
INK, PAPER, ACCENT = "#5B4636", "#F6EFE4", "#B5452F"


def tables():
    from pages.matrix_view import NAKSHATRA_MAPPING as names
    s = "નમૂનો"  # "sample"
    data = {str(n): {"Index": str(n), "નક્ષત્ર": names[n].strip(), "દિશા": f"{s} {n % 4 + 1}",
                     "ગણ": f"{s} {n % 3 + 1}", "રાશિ": f"{s} {n % 12 + 1}"} for n in range(1, 28)}
    (ASSETS / "matrix_data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def save(name, rows):
        with open(ASSETS / name, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(rows)

    # Four quadrants round an empty row and column. Headers are plain counts; answers are
    # remainders of header products, so a demo user can check them by hand.
    cols, rows = list(range(1, 9)), list(range(1, 9))
    right, below = list(range(9, 21)), list(range(9, 21))
    grid = [[0, *cols, "", *right]]
    for r in rows:
        grid.append([r, *[r * c % 8 or 8 for c in cols], "", *[f"{r}-{c}" for c in right]])
    grid.append([""] * len(grid[0]))
    for r in below:
        grid.append([r, *[f"{r}-{c}" for c in cols], "", *[r * c % 27 or 27 for c in right]])
    save("sample-matrix.csv", grid)
    save("sample-south.csv", [["માપ", "નક્ષત્ર", "ગણ"], *[[f"{n}-0 * {n}-0", names[n], s] for n in range(1, 7)]])
    save("sample-squares.csv", [["Sample"], [""],
         *[[names[n], f"{n}-0", "", names[n + 9], f"{n}-6", "", names[n + 18], f"{n}-12"] for n in range(1, 9)]])
    save("sample-reference.csv", [
        ["અંક", *[f"Column {c}" for c in "ABCDEFGHIJ"], "", "અંક", *[f"Column {c}" for c in "WXYZ"]],
        *[[n, *[f"{s} {n}{c}" for c in "ABCDEFGHIJ"], "", n, *[f"{s} {n}{c}" for c in "WXYZ"]] for n in range(1, 7)]])
    save("sample-match.csv", [["", *[f"Group {c}" for c in "ABCDEF"]], ["Row", *[f"No. {n}" for n in range(1, 7)]],
         *[[f"{s} {r}", *["A" if (r + c) % 3 else "B" for c in range(6)]] for r in range(1, 7)]])


def pictures():
    font = ImageFont.load_default(28)

    def sheet(name, draw_shape, size=(800, 800)):
        im = Image.new("RGB", size, PAPER)
        d = ImageDraw.Draw(im)
        draw_shape(d)
        d.text((24, size[1] - 48), f"SAMPLE  {name}", fill=ACCENT, font=font)
        im.save(ASSETS / f"{name}.webp", quality=80)

    def nested(kind, i):
        def draw(d):
            for k in range(i + 2):
                m = 120 + k * 55
                box = (m, m, 800 - m, 800 - m)
                if kind == "panchayatan":
                    d.rectangle(box, outline=INK, width=4)
                elif kind == "drashti-map":
                    d.line((120, m, 680, m), fill=INK, width=4)
                elif kind == "samran":
                    d.polygon([(400, m), (800 - m, 680), (m, 680)], outline=INK, width=4)
                else:
                    d.rectangle((120 + k * 30, 640 - k * 70, 680 - k * 30, 700 - k * 70), outline=INK, width=4)
        return draw

    for kind, count in GALLERIES.items():
        for i in range(1, count + 1):
            sheet(f"{kind}-{i}", nested(kind, i))

    def block(d):
        d.polygon([(300, 250), (650, 180), (900, 270), (550, 350)], outline=INK, width=4)
        d.line((300, 250, 300, 380, 550, 490, 900, 400, 900, 270), fill=INK, width=4)
        d.line((550, 350, 550, 490), fill=INK, width=4)
    sheet("sample-shila", block, (1200, 600))

    logo = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(logo)
    d.rounded_rectangle((0, 0, 511, 511), 96, fill=ACCENT)
    points = [(256 + r * math.sin(k * math.pi / 8), 256 - r * math.cos(k * math.pi / 8))
              for k in range(16) for r in [190 if k % 2 == 0 else 96]]
    d.polygon(points, fill=PAPER)
    d.ellipse((206, 206, 306, 306), fill=ACCENT)
    logo.save(ASSETS / "logo.webp")
    logo.save(ASSETS / "icon.android.png")
    logo.save(ASSETS / "icon.windows.ico", sizes=[(s, s) for s in (16, 32, 48, 256)])


if __name__ == "__main__":
    tables()
    pictures()
