"""Standalone teaching example using synthetic data. Run with Python 3.10+."""
from collections import defaultdict
from datetime import date, timedelta
from io import BytesIO
from math import sin
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor


def collect():
    """Simulate two independently dated feeds in basis points."""
    base, mortgage = {}, {}
    for i in range(181):
        day = date(2025, 1, 1) + timedelta(days=i)
        if day.weekday() < 5:
            base[day] = 410 + 14 * sin(i / 16)
            if i % 13:
                mortgage[day] = base[day] + 170 + i / 6 + 12 * sin(i / 12)
    return base, mortgage


def monthly(base, mortgage):
    buckets = defaultdict(list)
    for day in sorted(base.keys() & mortgage.keys()):
        buckets[day.strftime("%Y-%m")].append(mortgage[day] - base[day])
    if not buckets:
        raise ValueError("No overlapping observations")
    return [(month, mean(values), len(values)) for month, values in buckets.items()]


def export(rows, path):
    months, spreads, counts = zip(*rows)
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.bar(months, spreads, width=.56, color=["#254865"] * (len(rows)-1) + ["#008979"])
    ax.set_ylim(0, max(spreads) * 1.2)
    for i, value in enumerate(spreads):
        ax.text(i, value + 4, f"{value:.1f}", ha="center", color="#163550")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_yticks([])
    image = BytesIO()
    fig.tight_layout()
    fig.savefig(image, format="png", dpi=160)
    plt.close(fig)
    image.seek(0)
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    slide = deck.slides.add_slide(deck.slide_layouts[6])

    def label(y, text, size, color):
        box = slide.shapes.add_textbox(Inches(.65), Inches(y), Inches(12), Inches(.55))
        run = box.text_frame.paragraphs[0].add_run()
        run.text = text
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(color)

    label(.35, "PRIVATE CREDIT     /     SYNTHETIC RESEARCH EXAMPLE", 14, "008979")
    label(.95, "Average mortgage spread over benchmark (bp)", 29, "163550")
    slide.shapes.add_picture(image, Inches(.65), Inches(1.85), width=Inches(12))
    label(6.55, f"{sum(counts)} matched days   |   Missing dates excluded   |   Fictional rates", 14, "465F74")
    deck.save(path)


if __name__ == "__main__":
    base, mortgage = collect()
    rows = monthly(base, mortgage)
    assert sum(row[2] for row in rows) == len(base.keys() & mortgage.keys())
    assert len(rows) == 6
    for row in rows:
        print("%s  %6.1f bp  %d days" % row)
    output = Path("synthetic_spreads.pptx")
    export(rows, output)
    assert len(Presentation(output).slides[0].shapes) == 4
    print(output)
