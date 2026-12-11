from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "figures" / "project_architecture.png"
WIDTH, HEIGHT = 1800, 980
BACKGROUND = "#ffffff"
INK = "#14323d"
ACCENT = "#087e8b"
PALE = "#eaf5f6"
ARROW = "#526b78"


def load_font(size, bold=False):
    name = "timesbd.ttf" if bold else "times.ttf"
    return ImageFont.truetype(str(Path("C:/Windows/Fonts") / name), size)


def centered_text(draw, box, lines, font, fill=INK, gap=8):
    left, top, right, bottom = box
    heights = [draw.textbbox((0, 0), line, font=font)[3] for line in lines]
    total = sum(heights) + gap * (len(lines) - 1)
    y = top + (bottom - top - total) / 2
    for line, height in zip(lines, heights):
        bounds = draw.textbbox((0, 0), line, font=font)
        x = left + (right - left - (bounds[2] - bounds[0])) / 2
        draw.text((x, y), line, font=font, fill=fill)
        y += height + gap


def node(draw, bounds, title, details):
    draw.rounded_rectangle(bounds, radius=20, fill=PALE, outline=ACCENT, width=4)
    left, top, right, bottom = bounds
    title_lines = title.split("|")
    title_bottom = 74 if len(title_lines) > 1 else 58
    body_top = 82 if len(title_lines) > 1 else 64
    centered_text(draw, (left + 10, top + 8, right - 10, top + title_bottom), title_lines, load_font(26, True), gap=2)
    centered_text(draw, (left + 14, top + body_top, right - 14, bottom - 10), details, load_font(22), gap=5)


def arrow(draw, start, end):
    draw.line([start, end], fill=ARROW, width=5)
    import math

    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    length = 18
    points = [
        end,
        (
            end[0] - length * math.cos(angle - math.pi / 6),
            end[1] - length * math.sin(angle - math.pi / 6),
        ),
        (
            end[0] - length * math.cos(angle + math.pi / 6),
            end[1] - length * math.sin(angle + math.pi / 6),
        ),
    ]
    draw.polygon(points, fill=ARROW)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)
    title = "RETAIL DIGITAL TWIN - SYSTEM ARCHITECTURE"
    title_font = load_font(42, True)
    title_box = draw.textbbox((0, 0), title, font=title_font)
    draw.text(((WIDTH - (title_box[2] - title_box[0])) / 2, 28), title, fill=INK, font=title_font)

    source = (45, 205, 365, 435)
    prep = (445, 205, 765, 435)
    twin = (845, 85, 1165, 315)
    models = (845, 405, 1165, 635)
    journey = (845, 705, 1165, 915)
    store = (1245, 250, 1565, 500)
    app = (1630, 250, 1780, 500)

    node(draw, source, "Event Sources", ["RetailRocket history", "Observed views, carts,", "transactions (2015)", "Synthetic scenarios"])
    node(draw, prep, "Preparation", ["Validation and", "event provenance", "Customer features"])
    node(draw, twin, "Digital Twin", ["Behaviour profiles", "State persistence"])
    node(draw, models, "Prediction +|Recommender", ["Point-in-time prediction", "Hybrid item ranking"])
    node(draw, journey, "Journey Simulation", ["Markov transitions", "Counterfactual scenarios"])
    node(draw, store, "Data Services", ["DuckDB analytics", "SQLite twin state", "API and authentication"])
    node(draw, app, "Interface", ["Dashboard"])

    arrow(draw, (365, 320), (445, 320))
    arrow(draw, (765, 280), (845, 200))
    arrow(draw, (765, 325), (845, 510))
    arrow(draw, (765, 365), (845, 805))
    arrow(draw, (1165, 205), (1245, 315))
    arrow(draw, (1165, 510), (1245, 385))
    arrow(draw, (1165, 805), (1245, 450))
    arrow(draw, (1565, 375), (1630, 375))

    note = "Historical observations remain distinct from synthetic scenario events."
    note_font = load_font(22)
    note_box = draw.textbbox((0, 0), note, font=note_font)
    draw.text(((WIDTH - (note_box[2] - note_box[0])) / 2, 944), note, fill=ARROW, font=note_font)
    image.save(OUTPUT, format="PNG", optimize=True)
    print(OUTPUT)


if __name__ == "__main__":
    main()
