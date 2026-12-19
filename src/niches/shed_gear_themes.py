"""Per-Short visual accent themes and 2x-supersampled technical schematics for Shed Gear AU.

Design architecture informed by:
- office233/MoneyPrinterPro (MIT): visual-context & scene-validator theme consistency.
- Strict YouTube Shorts UI safe-zone enforcement: every graphic/text bounding box
  is recorded and asserted strictly within x in [60, 900], y in [384, 1440] with
  extra inner margin so subtle FFmpeg zoompan motion never pushes pixels outside.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from typing import Iterable, Optional

from PIL import Image, ImageDraw, ImageFont

from niches.shed_gear_au import (
    BoundingBox,
    SAFE_X_MAX,
    SAFE_X_MIN,
    SAFE_Y_MAX,
    SAFE_Y_MIN,
    ShortBeat,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
)

# Inner safe bounds leaving >=18px buffer for subtle 1.03x zoompan motion
INNER_X_MIN = 80
INNER_X_MAX = 880
INNER_Y_MIN = 404
INNER_Y_MAX = 1418

SUPERSAMPLE = 2


@dataclass(frozen=True)
class VisualTheme:
    key: str
    label: str
    bg_top: str
    bg_bottom: str
    grid_color: str
    card_bg: str
    card_border: str
    accent: str
    accent_alt: str
    text_primary: str
    text_muted: str
    danger: str
    success: str


THEMES: dict[str, VisualTheme] = {
    "amber_workshop": VisualTheme(
        key="amber_workshop",
        label="WORKSHOP METALWORK",
        bg_top="#0E1117",
        bg_bottom="#17120C",
        grid_color="#231D16",
        card_bg="#181C24",
        card_border="#3A3126",
        accent="#F59E0B",
        accent_alt="#FB923C",
        text_primary="#F8FAFC",
        text_muted="#CBD5E1",
        danger="#EF4444",
        success="#22C55E",
    ),
    "steel_precision": VisualTheme(
        key="steel_precision",
        label="PRECISION HAND TOOLS",
        bg_top="#0A121C",
        bg_bottom="#111C2B",
        grid_color="#1A293B",
        card_bg="#142030",
        card_border="#2B415A",
        accent="#38BDF8",
        accent_alt="#60A5FA",
        text_primary="#F8FAFC",
        text_muted="#CBD5E1",
        danger="#F87171",
        success="#34D399",
    ),
    "highvis_electrical": VisualTheme(
        key="highvis_electrical",
        label="12V AUTO & SAFETY",
        bg_top="#0E1113",
        bg_bottom="#181911",
        grid_color="#25271E",
        card_bg="#171B1F",
        card_border="#3E412A",
        accent="#FACC15",
        accent_alt="#4ADE80",
        text_primary="#F8FAFC",
        text_muted="#D1D5DB",
        danger="#EF4444",
        success="#22C55E",
    ),
}


def get_theme(theme_key: str) -> VisualTheme:
    if theme_key not in THEMES:
        raise KeyError(f"Unknown theme_key {theme_key!r}; available: {sorted(THEMES)}")
    return THEMES[theme_key]


def _hex(color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = color.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha)


def _find_font_path(bold: bool = True) -> str:
    candidates = (
        [
            "/usr/share/fonts/truetype/inter/Inter-Bold.ttf",
            "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/inter/Inter-Regular.ttf",
            "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return path
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(_find_font_path(bold=bold), size * SUPERSAMPLE)


def _s(v: float) -> int:
    return int(round(v * SUPERSAMPLE))


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for w in words[1:]:
        trial = f"{cur} {w}"
        box = draw.textbbox((0, 0), trial, font=font)
        if box[2] - box[0] <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def _draw_background(theme: VisualTheme) -> Image.Image:
    w, h = VIDEO_WIDTH * SUPERSAMPLE, VIDEO_HEIGHT * SUPERSAMPLE
    img = Image.new("RGBA", (w, h), _hex(theme.bg_top))
    draw = ImageDraw.Draw(img)

    # Vertical gradient bands
    r1, g1, b1, _ = _hex(theme.bg_top)
    r2, g2, b2, _ = _hex(theme.bg_bottom)
    steps = 48
    band_h = h // steps + 1
    for i in range(steps):
        t = i / max(1, steps - 1)
        col = (
            int(r1 + (r2 - r1) * t),
            int(g1 + (g2 - g1) * t),
            int(b1 + (b2 - b1) * t),
            255,
        )
        draw.rectangle([0, i * band_h, w, (i + 1) * band_h], fill=col)

    # Crisp technical blueprint grid
    grid_col = _hex(theme.grid_color, 175)
    step = _s(48)
    for x in range(0, w, step):
        draw.line([(x, 0), (x, h)], fill=grid_col, width=_s(1))
    for y in range(0, h, step):
        draw.line([(0, y), (w, y)], fill=grid_col, width=_s(1))

    # Subtle accent corner glow behind safe-zone hero card
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    ar, ag, ab, _ = _hex(theme.accent)
    cx, cy = _s(480), _s(840)
    for rad, alpha in ((520, 14), (360, 20), (220, 26)):
        gdraw.ellipse([cx - _s(rad), cy - _s(rad), cx + _s(rad), cy + _s(rad)], fill=(ar, ag, ab, alpha))
    img = Image.alpha_composite(img, glow)
    return img


def _draw_drill_bits_3up(draw: ImageDraw.ImageDraw, theme: VisualTheme, x1: int, y1: int, x2: int, y2: int) -> None:
    """Three-bit technical cross-section schematic: HSS vs TiN Coated vs M35 Cobalt."""
    cols = [
        ("HSS", "Mild Steel", "#94A3B8", "#475569", "Softens fast\nin stainless"),
        ("TiN COATED", "Gold Shell Only", "#FACC15", "#64748B", "Coating gone\nafter 1st grind"),
        ("M35 COBALT", "5% Solid Alloy", "#D97706", "#B45309", "Through-hard\nresharpenable"),
    ]
    w = x2 - x1
    col_w = (w - 40) // 3
    f_title = _font(25, bold=True)
    f_sub = _font(19, bold=False)

    for idx, (name, sub, outer_hex, core_hex, note) in enumerate(cols):
        cx = x1 + 10 + idx * (col_w + 10) + col_w // 2
        card_x1 = x1 + 10 + idx * (col_w + 10)
        card_x2 = card_x1 + col_w
        is_winner = idx == 2
        border = _hex(theme.accent if is_winner else theme.card_border)
        draw.rounded_rectangle(
            [_s(card_x1), _s(y1 + 16), _s(card_x2), _s(y2 - 16)],
            radius=_s(16),
            fill=_hex("#11161F"),
            outline=border,
            width=_s(3 if is_winner else 2),
        )
        # Draw drill bit body + helical flutes + 135° split-point tip
        bx1, bx2 = cx - 22, cx + 22
        top_y, tip_y, bot_y = y1 + 52, y1 + 32, y1 + 250
        # Tip triangle
        draw.polygon(
            [(_s(cx), _s(tip_y)), (_s(bx1), _s(top_y)), (_s(bx2), _s(top_y))],
            fill=_hex("#E2E8F0" if idx == 1 else outer_hex),  # TiN worn tip shows bare steel!
        )
        # Shank / flute body
        draw.rectangle([_s(bx1), _s(top_y), _s(bx2), _s(bot_y)], fill=_hex(outer_hex))
        # Inner core cut-away stripe showing through-alloy vs surface coat
        draw.rectangle([_s(cx - 10), _s(top_y + 18), _s(cx + 10), _s(bot_y - 16)], fill=_hex(core_hex))
        # Diagonal flute lines
        for fy in range(top_y + 12, bot_y - 36, 30):
            draw.line([(_s(bx1 + 2), _s(fy)), (_s(bx2 - 2), _s(fy + 22))], fill=_hex("#0F172A"), width=_s(4))

        # Labels
        tbox = draw.textbbox((0, 0), name, font=f_title)
        draw.text((_s(cx) - (tbox[2] - tbox[0]) // 2, _s(y1 + 270)), name, font=f_title, fill=_hex(theme.accent if is_winner else theme.text_primary))
        sbox = draw.textbbox((0, 0), sub, font=f_sub)
        draw.text((_s(cx) - (sbox[2] - sbox[0]) // 2, _s(y1 + 306)), sub, font=f_sub, fill=_hex(theme.text_muted))
        for li, line in enumerate(note.split("\n")):
            lbox = draw.textbbox((0, 0), line, font=f_sub)
            draw.text((_s(cx) - (lbox[2] - lbox[0]) // 2, _s(y1 + 346 + li * 26)), line, font=f_sub, fill=_hex(theme.success if is_winner else theme.text_muted))


def _draw_drill_heat_bars(draw: ImageDraw.ImageDraw, theme: VisualTheme, x1: int, y1: int, x2: int, y2: int) -> None:
    """Horizontal heat-tolerance & stainless-steel rating meters."""
    rows = [
        ("Standard HSS", 0.35, "#94A3B8", "Wood / Mild Steel"),
        ("Titanium Nitride (TiN)", 0.58, "#FACC15", "Thin Coat — No Regrind"),
        ("M35 5% Cobalt", 0.94, theme.accent, "Stainless & Hardened Steel"),
    ]
    f_label = _font(26, bold=True)
    f_val = _font(21, bold=False)
    bar_x1 = x1 + 28
    bar_x2 = x2 - 28
    bar_w = bar_x2 - bar_x1

    for idx, (label, ratio, color, note) in enumerate(rows):
        ry = y1 + 34 + idx * 120
        draw.text((_s(bar_x1), _s(ry)), label, font=f_label, fill=_hex(theme.text_primary))
        nbox = draw.textbbox((0, 0), note, font=f_val)
        draw.text((_s(bar_x2) - (nbox[2] - nbox[0]), _s(ry + 4)), note, font=f_val, fill=_hex(color))
        # Track
        draw.rounded_rectangle([_s(bar_x1), _s(ry + 44), _s(bar_x2), _s(ry + 78)], radius=_s(10), fill=_hex("#0D1117"), outline=_hex(theme.card_border), width=_s(2))
        # Fill
        fill_w = max(24, int(bar_w * ratio))
        draw.rounded_rectangle([_s(bar_x1), _s(ry + 44), _s(bar_x1 + fill_w), _s(ry + 78)], radius=_s(10), fill=_hex(color))

    # Bottom RPM tip strip
    draw.rounded_rectangle([_s(bar_x1), _s(y2 - 74), _s(bar_x2), _s(y2 - 20)], radius=_s(12), fill=_hex("#1F180D"), outline=_hex(theme.accent), width=_s(2))
    tip = "SHED TIP: Slow RPM + steady pressure + cutting oil = 3x bit life"
    tbox = draw.textbbox((0, 0), tip, font=_font(18, bold=True))
    draw.text((_s((x1 + x2) // 2) - (tbox[2] - tbox[0]) // 2, _s(y2 - 56)), tip, font=_font(18, bold=True), fill=_hex(theme.accent))


def _draw_spanner_arc_protractor(draw: ImageDraw.ImageDraw, theme: VisualTheme, x1: int, y1: int, x2: int, y2: int) -> None:
    """Geometric 5° vs 30° swing-arc protractor comparison."""
    cx = (x1 + x2) // 2 - 120
    cy = (y1 + y2) // 2 + 15
    rad = 155
    bbox = [_s(cx - rad), _s(cy - rad), _s(cx + rad), _s(cy + rad)]

    # Base protractor circle
    draw.ellipse(bbox, fill=_hex("#0D1622"), outline=_hex(theme.card_border), width=_s(3))
    # 30° standard open-end arc (dim red/slate)
    draw.pieslice(bbox, start=-90, end=-60, fill=_hex("#334155", 220), outline=_hex("#94A3B8"), width=_s(2))
    # 5° 72-tooth ratcheting arc (bright cyan accent)
    draw.pieslice(bbox, start=-90, end=-85, fill=_hex(theme.accent, 255), outline=_hex("#FFFFFF"), width=_s(2))

    # Central hex nut
    pts = []
    for k in range(6):
        ang = math.radians(k * 60)
        pts.append((_s(cx + 34 * math.cos(ang)), _s(cy + 34 * math.sin(ang))))
    draw.polygon(pts, fill=_hex("#CBD5E1"), outline=_hex("#0F172A"), width=_s(3))
    draw.ellipse([_s(cx - 14), _s(cy - 14), _s(cx + 14), _s(cy + 14)], fill=_hex("#0D1622"))

    # Right-side callout cards
    rx1, rx2 = cx + 190, x2 - 24
    specs = [
        ("72-TOOTH RATCHET", "5° swing arc", theme.accent, "Tight engine bays"),
        ("STANDARD OPEN-END", "30° swing arc", "#94A3B8", "Needs 6x room"),
        ("RULE #1", "Crack with fixed end", theme.danger, "Protects pawl teeth"),
    ]
    for i, (k, v, col, sub) in enumerate(specs):
        sy = y1 + 42 + i * 130
        draw.rounded_rectangle([_s(rx1), _s(sy), _s(rx2), _s(sy + 108)], radius=_s(14), fill=_hex("#0F1824"), outline=_hex(col), width=_s(2))
        draw.text((_s(rx1 + 16), _s(sy + 12)), k, font=_font(18, bold=True), fill=_hex(col))
        draw.text((_s(rx1 + 16), _s(sy + 40)), v, font=_font(22, bold=True), fill=_hex(theme.text_primary))
        draw.text((_s(rx1 + 16), _s(sy + 74)), sub, font=_font(18, bold=False), fill=_hex(theme.text_muted))


def _draw_flare_nut_jaw(draw: ImageDraw.ImageDraw, theme: VisualTheme, x1: int, y1: int, x2: int, y2: int) -> None:
    """Side-by-side 2-flat open-end vs 5-flat flare-nut spanner jaw contact schematic."""
    mid = (x1 + x2) // 2
    panels = [
        (x1 + 20, mid - 12, "OPEN-END (2 FLATS)", "Rounds soft brass", theme.danger, False),
        (mid + 12, x2 - 20, "FLARE-NUT (5 FLATS)", "Grips brake & fuel lines", theme.success, True),
    ]
    for px1, px2, title, sub, col, is_flare in panels:
        draw.rounded_rectangle([_s(px1), _s(y1 + 24), _s(px2), _s(y2 - 24)], radius=_s(16), fill=_hex("#0E1722"), outline=_hex(col), width=_s(3))
        cx = (px1 + px2) // 2
        cy = y1 + 215
        # Hex brass nut
        pts = [(_s(cx + 62 * math.cos(math.radians(k * 60 + 30))), _s(cy + 62 * math.sin(math.radians(k * 60 + 30)))) for k in range(6)]
        draw.polygon(pts, fill=_hex("#D97706"), outline=_hex("#FEF3C7"), width=_s(3))
        draw.ellipse([_s(cx - 24), _s(cy - 24), _s(cx + 24), _s(cy + 24)], fill=_hex("#0E1722"))

        # Contact jaws highlighted
        if not is_flare:
            # Only 2 sides gripped
            draw.line([(_s(cx - 64), _s(cy - 54)), (_s(cx - 64), _s(cy + 54))], fill=_hex(col), width=_s(10))
            draw.line([(_s(cx + 64), _s(cy - 54)), (_s(cx + 64), _s(cy + 54))], fill=_hex(col), width=_s(10))
        else:
            # 5 of 6 flats wrapped cleanly (slot at bottom for brake pipe)
            for k in range(5):
                p1 = pts[k]
                p2 = pts[(k + 1) % 6]
                draw.line([p1, p2], fill=_hex(col), width=_s(10))

        tbox = draw.textbbox((0, 0), title, font=_font(24, bold=True))
        draw.text((_s(cx) - (tbox[2] - tbox[0]) // 2, _s(y1 + 48)), title, font=_font(24, bold=True), fill=_hex(col))
        sbox = draw.textbbox((0, 0), sub, font=_font(21, bold=False))
        draw.text((_s(cx) - (sbox[2] - sbox[0]) // 2, _s(y2 - 86)), sub, font=_font(21, bold=False), fill=_hex(theme.text_primary))


def _draw_multimeter_cat_tiers(draw: ImageDraw.ImageDraw, theme: VisualTheme, x1: int, y1: int, x2: int, y2: int) -> None:
    """CAT II / CAT III / CAT IV safety rating tiers + ceramic HRC fuse indicator."""
    tiers = [
        ("CAT II", "Plug-in appliances & bench work", "#94A3B8", 0.45),
        ("CAT III", "Shed switchboards & fixed circuits", theme.accent, 0.78),
        ("CAT IV", "Origin of supply & meter boxes", theme.success, 1.0),
    ]
    bx1, bx2 = x1 + 28, x2 - 28
    for idx, (cat, desc, col, w_ratio) in enumerate(tiers):
        ty = y1 + 32 + idx * 108
        card_right = bx1 + int((bx2 - bx1) * w_ratio)
        draw.rounded_rectangle([_s(bx1), _s(ty), _s(card_right), _s(ty + 86)], radius=_s(14), fill=_hex("#12171D"), outline=_hex(col), width=_s(3))
        draw.text((_s(bx1 + 20), _s(ty + 12)), cat, font=_font(28, bold=True), fill=_hex(col))
        draw.text((_s(bx1 + 20), _s(ty + 48)), desc, font=_font(19, bold=False), fill=_hex(theme.text_primary))

    # Ceramic HRC fuse callout
    draw.rounded_rectangle([_s(bx1), _s(y2 - 100), _s(bx2), _s(y2 - 22)], radius=_s(14), fill=_hex("#231414"), outline=_hex(theme.danger), width=_s(2))
    draw.text((_s(bx1 + 20), _s(y2 - 88)), "CHECK INSIDE: Ceramic HRC Fuses (NOT cheap glass fuses)", font=_font(21, bold=True), fill=_hex(theme.accent))
    draw.text((_s(bx1 + 20), _s(y2 - 54)), "240V mains work in AU requires a licensed electrician.", font=_font(19, bold=False), fill=_hex(theme.text_primary))


def _draw_ute_battery_meter(draw: ImageDraw.ImageDraw, theme: VisualTheme, x1: int, y1: int, x2: int, y2: int) -> None:
    """Digital multimeter LCD + 12V ute battery voltage health bar."""
    bx1, bx2 = x1 + 28, x2 - 28
    # LCD screen mockup
    draw.rounded_rectangle([_s(bx1 + 110), _s(y1 + 24), _s(bx2 - 110), _s(y1 + 150)], radius=_s(16), fill=_hex("#1B2A1E"), outline=_hex(theme.accent), width=_s(3))
    val_txt = "12.64 V DC"
    vbox = draw.textbbox((0, 0), val_txt, font=_font(54, bold=True))
    draw.text((_s((bx1 + bx2) // 2) - (vbox[2] - vbox[0]) // 2, _s(y1 + 52)), val_txt, font=_font(54, bold=True), fill=_hex("#4ADE80"))

    # Voltage bands
    bands = [
        ("< 12.2 V", "Discharged / Weak", theme.danger),
        ("12.6 V", "Healthy Resting", theme.success),
        ("13.8 – 14.4 V", "Alternator Charging", theme.accent),
    ]
    bw = (bx2 - bx1 - 24) // 3
    for i, (volts, label, col) in enumerate(bands):
        cx1 = bx1 + i * (bw + 12)
        cx2 = cx1 + bw
        draw.rounded_rectangle([_s(cx1), _s(y1 + 186), _s(cx2), _s(y1 + 332)], radius=_s(14), fill=_hex("#12161B"), outline=_hex(col), width=_s(3))
        vt = draw.textbbox((0, 0), volts, font=_font(28, bold=True))
        draw.text((_s((cx1 + cx2) // 2) - (vt[2] - vt[0]) // 2, _s(y1 + 216)), volts, font=_font(28, bold=True), fill=_hex(col))
        lt = draw.textbbox((0, 0), label, font=_font(19, bold=False))
        draw.text((_s((cx1 + cx2) // 2) - (lt[2] - lt[0]) // 2, _s(y1 + 266)), label, font=_font(19, bold=False), fill=_hex(theme.text_primary))

    # Safety note
    draw.rounded_rectangle([_s(bx1), _s(y2 - 80), _s(bx2), _s(y2 - 20)], radius=_s(12), fill=_hex("#1E1D10"), outline=_hex(theme.accent), width=_s(2))
    note = "12V DC ute check = safe DIY  |  240V mains = licensed sparky only"
    nt = draw.textbbox((0, 0), note, font=_font(20, bold=True))
    draw.text((_s((bx1 + bx2) // 2) - (nt[2] - nt[0]) // 2, _s(y2 - 60)), note, font=_font(20, bold=True), fill=_hex(theme.accent))


def _draw_spec_cards(draw: ImageDraw.ImageDraw, theme: VisualTheme, beat: ShortBeat, x1: int, y1: int, x2: int, y2: int) -> None:
    """Crisp structured spec comparison / takeaway rows inside the diagram card."""
    rows: list[tuple[str, str]] = list(beat.checklist)
    if not rows and beat.stats:
        rows = [(lbl, f"{val} — {sub}" if sub else val) for lbl, val, sub in beat.stats]
    if not rows:
        rows = [(beat.badge, beat.headline)]

    n = min(3, len(rows))
    pad = 22
    slot_h = (y2 - y1 - pad * (n + 1)) // max(1, n)
    f_k = _font(24, bold=True)
    f_v = _font(27, bold=True)

    for idx, (k, v) in enumerate(rows[:n]):
        ry1 = y1 + pad + idx * (slot_h + pad)
        ry2 = ry1 + slot_h
        is_first = idx == 0
        draw.rounded_rectangle(
            [_s(x1 + 20), _s(ry1), _s(x2 - 20), _s(ry2)],
            radius=_s(14),
            fill=_hex("#10151E"),
            outline=_hex(theme.accent if is_first else theme.card_border),
            width=_s(3 if is_first else 2),
        )
        draw.rounded_rectangle(
            [_s(x1 + 20), _s(ry1), _s(x1 + 32), _s(ry2)],
            radius=_s(6),
            fill=_hex(theme.accent if is_first else theme.accent_alt),
        )
        draw.text((_s(x1 + 50), _s(ry1 + 16)), k.upper(), font=f_k, fill=_hex(theme.accent if is_first else theme.accent_alt))
        lines = _wrap(draw, v, f_v, _s(x2 - x1 - 95))
        for li, line in enumerate(lines[:2]):
            draw.text((_s(x1 + 50), _s(ry1 + 52 + li * 34)), line, font=f_v, fill=_hex(theme.text_primary))


def render_v3_beat_scene(
    beat: ShortBeat,
    beat_index: int,
    total_beats: int,
    theme_key: str,
    diagram_kind: str = "spec_cards",
) -> tuple[Image.Image, list[BoundingBox]]:
    """Render one 1080x1920 2x-supersampled beat scene PNG and return safe-zone boxes."""
    theme = get_theme(theme_key)
    img = _draw_background(theme)
    draw = ImageDraw.Draw(img)
    boxes: list[BoundingBox] = []

    def record(label: str, x1: int, y1: int, x2: int, y2: int) -> None:
        boxes.append(BoundingBox(label=label, x1=x1, y1=y1, x2=x2, y2=y2))

    # 1. Header pill + segmented beat progress bar (y = 408..466)
    pill_text = f"SHED GEAR AU  •  {beat.badge.upper()}"
    f_pill = _font(22, bold=True)
    pbox = draw.textbbox((0, 0), pill_text, font=f_pill)
    pill_w = min(INNER_X_MAX - INNER_X_MIN, (pbox[2] - pbox[0]) // SUPERSAMPLE + 36)
    draw.rounded_rectangle(
        [_s(INNER_X_MIN), _s(408), _s(INNER_X_MIN + pill_w), _s(448)],
        radius=_s(20),
        fill=_hex(theme.accent),
    )
    draw.text((_s(INNER_X_MIN + 18), _s(415)), pill_text, font=f_pill, fill=_hex("#0B0E14"))
    record("header_pill", INNER_X_MIN, 408, INNER_X_MIN + pill_w, 448)

    step_txt = f"{beat_index + 1}/{total_beats}"
    f_step = _font(22, bold=True)
    stbox = draw.textbbox((0, 0), step_txt, font=f_step)
    draw.text((_s(INNER_X_MAX) - (stbox[2] - stbox[0]), _s(415)), step_txt, font=f_step, fill=_hex(theme.text_muted))
    record("beat_counter", INNER_X_MAX - 60, 408, INNER_X_MAX, 448)

    seg_gap = 10
    seg_w = (INNER_X_MAX - INNER_X_MIN - seg_gap * (total_beats - 1)) // max(1, total_beats)
    for i in range(total_beats):
        sx1 = INNER_X_MIN + i * (seg_w + seg_gap)
        sx2 = sx1 + seg_w
        fill = theme.accent if i <= beat_index else theme.card_border
        draw.rounded_rectangle([_s(sx1), _s(458), _s(sx2), _s(468)], radius=_s(5), fill=_hex(fill))
    record("progress_bar", INNER_X_MIN, 458, INNER_X_MAX, 468)

    # 2. Hero headline (y = 486..622)
    f_head = _font(54, bold=True)
    h_lines = _wrap(draw, beat.headline, f_head, _s(INNER_X_MAX - INNER_X_MIN))
    for li, line in enumerate(h_lines[:2]):
        draw.text((_s(INNER_X_MIN), _s(486 + li * 62)), line, font=f_head, fill=_hex(theme.text_primary))
    draw.rounded_rectangle([_s(INNER_X_MIN), _s(616), _s(INNER_X_MIN + 160), _s(623)], radius=_s(4), fill=_hex(theme.accent))
    record("headline", INNER_X_MIN, 486, INNER_X_MAX, 623)

    # 3. Main technical schematic / visual hero card (y = 644..1148)
    card_x1, card_y1, card_x2, card_y2 = INNER_X_MIN, 644, INNER_X_MAX, 1148
    draw.rounded_rectangle(
        [_s(card_x1), _s(card_y1), _s(card_x2), _s(card_y2)],
        radius=_s(24),
        fill=_hex(theme.card_bg, 240),
        outline=_hex(theme.card_border),
        width=_s(3),
    )
    if diagram_kind == "drill_bits_3up":
        _draw_drill_bits_3up(draw, theme, card_x1, card_y1, card_x2, card_y2)
    elif diagram_kind == "drill_heat_bars":
        _draw_drill_heat_bars(draw, theme, card_x1, card_y1, card_x2, card_y2)
    elif diagram_kind == "spanner_arc_protractor":
        _draw_spanner_arc_protractor(draw, theme, card_x1, card_y1, card_x2, card_y2)
    elif diagram_kind == "flare_nut_jaw":
        _draw_flare_nut_jaw(draw, theme, card_x1, card_y1, card_x2, card_y2)
    elif diagram_kind == "multimeter_cat_tiers":
        _draw_multimeter_cat_tiers(draw, theme, card_x1, card_y1, card_x2, card_y2)
    elif diagram_kind == "ute_battery_meter":
        _draw_ute_battery_meter(draw, theme, card_x1, card_y1, card_x2, card_y2)
    else:
        _draw_spec_cards(draw, theme, beat, card_x1, card_y1, card_x2, card_y2)
    record(f"diagram_{diagram_kind}", card_x1, card_y1, card_x2, card_y2)

    # 4. Dedicated high-contrast kinetic caption stage (y = 1188..1404)
    cap_x1, cap_y1, cap_x2, cap_y2 = INNER_X_MIN, 1188, INNER_X_MAX, 1404
    draw.rounded_rectangle(
        [_s(cap_x1), _s(cap_y1), _s(cap_x2), _s(cap_y2)],
        radius=_s(22),
        fill=_hex("#080B10", 225),
        outline=_hex(theme.accent, 150),
        width=_s(2),
    )
    record("caption_stage", cap_x1, cap_y1, cap_x2, cap_y2)

    final_img = img.convert("RGB").resize((VIDEO_WIDTH, VIDEO_HEIGHT), Image.Resampling.LANCZOS)
    return final_img, boxes
