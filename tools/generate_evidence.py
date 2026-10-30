"""Generate evidence chart and wallpaper-composited glassmorphic social preview."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def _glass_panel(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    tint_rgba: tuple[int, int, int, int],
    border_rgba: tuple[int, int, int, int],
    blur_radius: int = 18,
) -> None:
    x0, y0, x1, y1 = box
    crop = canvas.crop(box).filter(ImageFilter.GaussianBlur(blur_radius))
    tint = Image.new("RGBA", (x1 - x0, y1 - y0), tint_rgba)
    frosted = Image.alpha_composite(crop.convert("RGBA"), tint)
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, x1 - x0, y1 - y0), radius=radius, fill=255)
    canvas.paste(frosted, (x0, y0), mask)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rounded_rectangle(box, radius=radius, outline=border_rgba, width=2)


def build_chart(m: dict) -> None:
    out = ROOT / "docs" / "evidence" / "bedrock_routing_overview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=160)
    fig.patch.set_facecolor("#FDE9EB")
    for ax in (ax1, ax2):
        ax.set_facecolor("#FFFFFF")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    pols = ["Blind Retry", "Naive Fallback", "Circuit Breaker\n+ Cross-Region"]
    avails = [m["blind_availability_pct"], m["naive_availability_pct"], m["cb_availability_pct"]]
    colors = ["#D1C9DE", "#DFCADD", "#E5879C"]
    bars = ax1.bar(pols, avails, color=colors, edgecolor="#3B2A40", width=0.52)
    for b, v in zip(bars, avails):
        ax1.text(
            b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold"
        )
    ax1.set_ylim(0, 112)
    ax1.set_ylabel("Availability (%)")
    ax1.set_title("Availability Under 429 Throttling Bursts", fontsize=11, fontweight="bold")

    amps = [m["blind_amplification"], m["naive_amplification"], m["cb_amplification"]]
    bars2 = ax2.bar(pols, amps, color=colors, edgecolor="#3B2A40", width=0.52)
    for b, v in zip(bars2, amps):
        ax2.text(
            b.get_x() + b.get_width() / 2, v + 0.04, f"{v:.2f}x", ha="center", fontweight="bold"
        )
    ax2.set_ylabel("Attempts / Request")
    ax2.set_title("Retry Amplification Ratio", fontsize=11, fontweight="bold")
    fig.tight_layout(pad=2.0)
    fig.savefig(out, dpi=160)
    plt.close(fig)


def build_social_preview(m: dict) -> None:
    bg_path = ROOT / "docs" / "bg-starlight-clouds.jpg"
    bg = Image.open(bg_path).convert("RGBA").resize((1280, 640), Image.Resampling.LANCZOS)
    scrim = Image.new("RGBA", (1280, 640), (46, 30, 52, 126))
    canvas = Image.alpha_composite(bg, scrim)

    _glass_panel(
        canvas,
        (54, 46, 1226, 594),
        radius=28,
        tint_rgba=(48, 32, 54, 150),
        border_rgba=(250, 176, 189, 138),
        blur_radius=20,
    )
    draw = ImageDraw.Draw(canvas, "RGBA")

    f_pill = _font("/usr/share/fonts/truetype/remy-style-packs/PlusJakartaSans-Bold.ttf", 15)
    f_title = _font("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 46)
    f_sub = _font("/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf", 22)
    f_lbl = _font("/usr/share/fonts/truetype/remy-style-packs/PlusJakartaSans-Bold.ttf", 14)
    f_val = _font("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 33)
    f_foot = _font("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 16)

    pill_text = "AWS BEDROCK RESILIENCE SIMULATOR"
    pill_w = int(draw.textbbox((0, 0), pill_text, font=f_pill)[2]) + 44
    draw.rounded_rectangle(
        (94, 84, 94 + pill_w, 120),
        radius=18,
        fill=(250, 176, 189, 82),
        outline=(253, 233, 235, 200),
        width=1,
    )
    draw.text((116, 93), pill_text, fill=(255, 250, 252, 255), font=f_pill)
    draw.text((94, 140), "bedrock-routing-fallback-sim", fill=(255, 255, 255, 255), font=f_title)
    draw.text(
        (94, 204),
        "Multi-model circuit breaking and cross-region fallback under 429 throttling bursts.",
        fill=(250, 238, 244, 242),
        font=f_sub,
    )

    kpis = [
        ("CB AVAILABILITY", f"{m['cb_availability_pct']:.2f}%", (250, 176, 189, 255)),
        ("AVAILABILITY GAIN", f"+{m['availability_gain_pct']:.1f}%", (209, 201, 222, 255)),
        ("RETRY AMPLIFICATION", f"{m['cb_amplification']:.2f}x", (246, 198, 209, 255)),
        ("LINE COVERAGE", f"{m['coverage_line_pct']:.1f}%", (255, 255, 255, 255)),
    ]
    card_w, gap, start_x, y0, y1 = 256, 22, 94, 286, 456
    for i, (lbl, val, accent) in enumerate(kpis):
        x0 = start_x + i * (card_w + gap)
        x1 = x0 + card_w
        _glass_panel(
            canvas,
            (x0, y0, x1, y1),
            radius=20,
            tint_rgba=(255, 255, 255, 32),
            border_rgba=(250, 176, 189, 102),
            blur_radius=12,
        )
        d2 = ImageDraw.Draw(canvas, "RGBA")
        d2.rounded_rectangle((x0 + 20, y0 + 22, x0 + 62, y0 + 27), radius=3, fill=accent)
        d2.text((x0 + 20, y0 + 44), lbl, fill=(246, 235, 242, 235), font=f_lbl)
        d2.text((x0 + 20, y0 + 82), val, fill=(255, 255, 255, 255), font=f_val)

    d3 = ImageDraw.Draw(canvas, "RGBA")
    d3.line((94, 502, 1186, 502), fill=(255, 255, 255, 56), width=1)
    d3.text(
        (94, 526),
        "Navyasri Amand  |  Python 3.12 + SQLite  |  Zero Runtime Dependencies",
        fill=(248, 238, 244, 235),
        font=f_foot,
    )
    out = ROOT / "assets" / "social-preview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out, "PNG", optimize=True)


def main() -> None:
    m = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    build_chart(m)
    build_social_preview(m)
    print("Generated evidence chart and glassmorphic social preview.")


if __name__ == "__main__":
    main()
