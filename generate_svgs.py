"""
Generate Minecraft-inspired Pixel Overworld SVGs for Hemant Pranjal's GitHub Profile.

Outputs both Dark (Night Overworld) and Light (Day Overworld) variants:
  - assets/hero-dark.svg, hero-light.svg
  - assets/player-dark.svg, player-light.svg
  - assets/quests-dark.svg, quests-light.svg
  - assets/inventory-dark.svg, inventory-light.svg
  - assets/advancements-dark.svg, advancements-light.svg

All display text, scenes, icons, and beveled UI frames are pure crisp SVG rects
(shape-rendering="crispEdges") so they render identically on GitHub's image proxy
with zero external font dependencies.
"""

from __future__ import annotations

import json
import os
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT_DIR = Path(__file__).parent / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MONO = "ui-monospace, 'Cascadia Mono', 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace"

# ---------------------------------------------------------------------------
# Color Palettes — Dark (Night Overworld) & Light (Day Overworld)
# Inspired by Minecraft's earthy palette: stone, moss, grass, oak, parchment, diamond
# ---------------------------------------------------------------------------
THEMES = {
    "dark": {
        "mode": "dark",
        # Sky / Scene
        "sky_top": "#0f1519",
        "sky_mid": "#162024",
        "sky_bot": "#1e2c26",
        "cloud": "#29393a",
        "cloud_hi": "#364b4c",
        "hill_far": "#1c2b21",
        "hill_near": "#243723",
        "hill_edge": "#334d2c",
        "celestial": "#f5efc8",
        "celestial_shade": "#d9cf9a",
        "celestial_halo": "#f5efc81c",
        "star": "#f8f5df",
        "star_dim": "#85c6ff",
        # Terrain
        "grass_hi": "#87d94a",
        "grass_top": "#78c63d",
        "grass_mid": "#5aa62d",
        "grass_dark": "#427d22",
        "dirt_hi": "#8b5a33",
        "dirt_mid": "#6e4729",
        "dirt_dark": "#4f321c",
        "stone_hi": "#555952",
        "stone_mid": "#3f433d",
        "stone_dark": "#2b2e2a",
        "wood_trunk": "#593a22",
        "wood_dark": "#3d2616",
        "wood_hi": "#784e2e",
        "leaf_hi": "#6dbf37",
        "leaf_mid": "#4c8b28",
        "leaf_dark": "#2d591a",
        # UI Frames
        "bg": "#151716",
        "panel": "#1c1f1c",
        "panel_alt": "#222622",
        "slot": "#131614",
        "slot_hi": "#282d28",
        "border_out": "#0b0d0c",
        "bevel_hi": "#3a4038",
        "bevel_lo": "#101211",
        "divider": "#2c312c",
        # Text
        "text_title": "#f8f5df",
        "text_main": "#e6e4dc",
        "text_muted": "#c4c9ac",
        "text_dim": "#8d927e",
        "text_shadow": "#0c0e0d",
        # Accents
        "accent": "#78c63d",
        "accent_soft": "#26331f",
        "accent_text": "#9ee362",
        "diamond": "#68bfff",
        "diamond_soft": "#162b3b",
        "gold": "#f5c84b",
        "gold_soft": "#332a12",
        "redstone": "#e65b55",
        "redstone_soft": "#361a19",
        "oak": "#b77d52",
        "oak_soft": "#2b1e14",
        "amethyst": "#b48ef2",
        "amethyst_soft": "#241d33",
        "flower_a": "#f5c84b",
        "flower_b": "#e65b55",
        "flower_c": "#85c6ff",
    },
    "light": {
        "mode": "light",
        # Sky / Scene
        "sky_top": "#5ea8e6",
        "sky_mid": "#8ac6f5",
        "sky_bot": "#cce8fb",
        "cloud": "#ffffff",
        "cloud_hi": "#f4faff",
        "hill_far": "#6bb347",
        "hill_near": "#4f942d",
        "hill_edge": "#78c63d",
        "celestial": "#ffe066",
        "celestial_shade": "#f5bc2c",
        "celestial_halo": "#fff4b855",
        "star": "#ffffff",
        "star_dim": "#e0f2fe",
        # Terrain
        "grass_hi": "#8fd952",
        "grass_top": "#70be36",
        "grass_mid": "#539927",
        "grass_dark": "#3d731b",
        "dirt_hi": "#9c663c",
        "dirt_mid": "#7d4f2c",
        "dirt_dark": "#5c381f",
        "stone_hi": "#8a8f85",
        "stone_mid": "#6f746b",
        "stone_dark": "#52574f",
        "wood_trunk": "#6e4729",
        "wood_dark": "#4d301b",
        "wood_hi": "#8c5c37",
        "leaf_hi": "#78c63d",
        "leaf_mid": "#559e29",
        "leaf_dark": "#3a731c",
        # UI Frames
        "bg": "#f4f0e1",
        "panel": "#ebe5d0",
        "panel_alt": "#e3dcc3",
        "slot": "#dad2b7",
        "slot_hi": "#f8f5ea",
        "border_out": "#473c2e",
        "bevel_hi": "#fffdf5",
        "bevel_lo": "#b8ae91",
        "divider": "#c9bfa0",
        # Text
        "text_title": "#201b14",
        "text_main": "#2c261d",
        "text_muted": "#4f4739",
        "text_dim": "#706755",
        "text_shadow": "#d8d0b8",
        # Accents
        "accent": "#468d21",
        "accent_soft": "#d4e8c1",
        "accent_text": "#2c6411",
        "diamond": "#1d6fa8",
        "diamond_soft": "#cfe4f5",
        "gold": "#a87209",
        "gold_soft": "#f5e4b8",
        "redstone": "#b8352f",
        "redstone_soft": "#f4d3d1",
        "oak": "#6e4729",
        "oak_soft": "#e8d6c4",
        "amethyst": "#6743a8",
        "amethyst_soft": "#e4daf5",
        "flower_a": "#f5bc2c",
        "flower_b": "#dc4b45",
        "flower_c": "#3a8dd9",
    },
}

# ---------------------------------------------------------------------------
# Crisp 5x7 Bitmap Pixel Font for Authentic Pixel Display Headlines
# ---------------------------------------------------------------------------
FONT_5X7: dict[str, list[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", "##...", "##..."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "&": [".##..", "#..#.", ".##..", ".#.#.", "#...#", "#..#.", ".##.#"],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
}


def pixel_text_width(text: str, scale: int, gap: int = 1) -> int:
    if not text:
        return 0
    return len(text) * (5 + gap) * scale - gap * scale


def render_pixel_text(
    text: str,
    x: int,
    y: int,
    scale: int,
    fill: str,
    shadow: str | None = None,
    shadow_offset: int | None = None,
    highlight: str | None = None,
    gap: int = 1,
) -> str:
    """Render bitmap pixel text as crisp SVG rects with optional top highlight & block shadow."""
    out: list[str] = []
    text = text.upper()
    step = (5 + gap) * scale
    so = shadow_offset if shadow_offset is not None else max(1, scale // 2)

    if shadow:
        rects = []
        for idx, ch in enumerate(text):
            glyph = FONT_5X7.get(ch, FONT_5X7[" "])
            gx = x + idx * step
            for r, row in enumerate(glyph):
                for c, pix in enumerate(row):
                    if pix == "#":
                        rects.append(
                            f'<rect x="{gx + c * scale + so}" y="{y + r * scale + so}" '
                            f'width="{scale}" height="{scale}"/>'
                        )
        out.append(f'<g fill="{shadow}">{"".join(rects)}</g>')

    rects = []
    hi_rects = []
    for idx, ch in enumerate(text):
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gx = x + idx * step
        for r, row in enumerate(glyph):
            for c, pix in enumerate(row):
                if pix == "#":
                    rects.append(
                        f'<rect x="{gx + c * scale}" y="{y + r * scale}" '
                        f'width="{scale}" height="{scale}"/>'
                    )
                    if highlight and r == 0:
                        hi_rects.append(
                            f'<rect x="{gx + c * scale}" y="{y + r * scale}" '
                            f'width="{scale}" height="{max(1, scale // 2)}"/>'
                        )
    out.append(f'<g fill="{fill}">{"".join(rects)}</g>')
    if hi_rects and highlight:
        out.append(f'<g fill="{highlight}" opacity="0.55">{"".join(hi_rects)}</g>')
    return "".join(out)


def render_sprite(grid: list[str], palette: dict[str, str], x: int, y: int, px: int) -> str:
    """Render a pixel matrix sprite into grouped SVG rects."""
    out: list[str] = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            color = palette.get(ch)
            if color:
                out.append(
                    f'<rect x="{x + c * px}" y="{y + r * px}" '
                    f'width="{px}" height="{px}" fill="{color}"/>'
                )
    return "".join(out)


def pixel_panel(
    x: int,
    y: int,
    w: int,
    h: int,
    fill: str,
    border_out: str,
    bevel_hi: str,
    bevel_lo: str,
    b: int = 2,
) -> str:
    """Authentic Minecraft-style notched beveled pixel box."""
    parts = [
        # Outer dark border with 1-step notched corners
        f'<rect x="{x + b}" y="{y}" width="{w - 2 * b}" height="{h}" fill="{border_out}"/>',
        f'<rect x="{x}" y="{y + b}" width="{w}" height="{h - 2 * b}" fill="{border_out}"/>',
        # Fill base
        f'<rect x="{x + b}" y="{y + b}" width="{w - 2 * b}" height="{h - 2 * b}" fill="{fill}"/>',
        # Top & left highlight bevel
        f'<rect x="{x + b}" y="{y + b}" width="{w - 2 * b}" height="{b}" fill="{bevel_hi}"/>',
        f'<rect x="{x + b}" y="{y + b}" width="{b}" height="{h - 2 * b}" fill="{bevel_hi}"/>',
        # Bottom & right shadow bevel
        f'<rect x="{x + b}" y="{y + h - 2 * b}" width="{w - 2 * b}" height="{b}" fill="{bevel_lo}"/>',
        f'<rect x="{x + w - 2 * b}" y="{y + b}" width="{b}" height="{h - 2 * b}" fill="{bevel_lo}"/>',
    ]
    return "".join(parts)


def pixel_slot(x: int, y: int, w: int, h: int, t: dict[str, str], fill: str | None = None) -> str:
    """Recessed Minecraft inventory slot (dark top/left bevel, light bottom/right bevel)."""
    bg = fill or t["slot"]
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["bevel_lo"]}"/>'
        f'<rect x="{x + 2}" y="{y + 2}" width="{w - 2}" height="{h - 2}" fill="{t["slot_hi"]}"/>'
        f'<rect x="{x + 2}" y="{y + 2}" width="{w - 4}" height="{h - 4}" fill="{bg}"/>'
    )


def svg_wrap(w: int, h: int, body: str, defs: str = "", title: str = "") -> str:
    title_tag = f"<title>{escape(title)}</title>" if title else ""
    defs_tag = f"<defs>{defs}</defs>" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges">'
        f"{title_tag}{defs_tag}{body}</svg>"
    )


# ---------------------------------------------------------------------------
# Pixel Sprites
# ---------------------------------------------------------------------------
HEART_SPRITE = [
    ".##.##.",
    "#W####.",
    "#######",
    "#######",
    ".#####.",
    "..###..",
    "...#...",
]

# Hemant's pixel-art developer portrait (glasses, dark hair, black shirt, red lanyard)
AVATAR_SPRITE = [
    "....HHHHHHHH....",
    "...HHHHHHHHHH...",
    "...HHHHHHHHHH...",
    "...HSSSSSSSSH...",
    "...SSGGSSGGSS...",
    "...SGkGSGGkGS...",
    "...SSGGSSGGSS...",
    "...SSSSNNSSSS...",
    "....SSMMMMSS....",
    ".....SSSSSS.....",
    "...BBBRSSRBBB...",
    "..BBBBBRRBBBBB..",
    "..BBBBBWWBBBBB..",
    "..BBBBBBBBBBBB..",
    "..BBBBBBBBBBBB..",
    "..BBBBBBBBBBBB..",
]

ICON_CHEST = [
    "OOOOOOOO",
    "ODDDDDDO",
    "ODDDDDDO",
    "OOOYYOOO",
    "OOOYWOOO",
    "ODDDDDDO",
    "ODDDDDDO",
    "OOOOOOOO",
]

ICON_STAR = [
    "...YY...",
    "...YW...",
    "..YYYY..",
    "YYYYYYYY",
    ".YYYYYY.",
    "..YYYY..",
    ".YY..YY.",
    "YY....YY",
]

ICON_SHIELD = [
    ".BBBBBB.",
    "BDDDDDDB",
    "BDWDDDDB",
    "BDDDDDDB",
    "BDDWWDDD",
    ".BDDDDB.",
    "..BDDB..",
    "...BB...",
]

ICON_FLAME = [
    "...RR...",
    "..RYYR..",
    "..RYYR..",
    ".RYYYYR.",
    "RYYWWYYR",
    "RYYWWYYR",
    ".RYYYYR.",
    "..RRRR..",
]

ICON_INGOT = [
    "..WWWW..",
    ".WLLLLW.",
    "WLLLLLLW",
    "WDDDDDDW",
    "WDDDDDDW",
    ".WWWWWW.",
]

ICON_EMERALD = [
    "..GGGG..",
    ".GWWWWG.",
    "GWWGGGG.",
    "GGGGDDG.",
    "GGGDDDG.",
    ".GDDDDG.",
    "..GGGG..",
]

ICON_DIAMOND = [
    "..BBBB..",
    ".BWWWWB.",
    "BWWBBBB.",
    "BBBBDDDB",
    "BBBDDDB.",
    ".BDDDDB.",
    "..BBBB..",
]

ICON_PICKAXE = [
    "..YYYYY.",
    ".YYYYYYY",
    "....O.YY",
    "...O..YY",
    "..O...Y.",
    ".O......",
    "O.......",
]

ICON_CROWN = [
    "Y..YY..Y",
    "Y..YY..Y",
    "YYYYYYYY",
    "YRYYYYBY",
    "YYYYYYYY",
    "DDDDDDDD",
]

ICON_BOOK = [
    ".BBBBBB.",
    "BWWWWWWB",
    "BWBBBBWB",
    "BWWWWWWB",
    "BWBBBBWB",
    "BWWWWWWB",
    ".BBBBBB.",
]

ICON_COMPASS = [
    "..DDDD..",
    ".DWWWWB.",
    "DWWWRWWB",
    "DWWRWWWB",
    "DWWBWWWB",
    ".DWWWWB.",
    "..DDDD..",
]

ICON_REACT = [
    "..BBBB..",
    ".B....B.",
    "B..WW..B",
    "B.WBBW.B",
    "B..WW..B",
    ".B....B.",
    "..BBBB..",
]


# ---------------------------------------------------------------------------
# 1. HERO BANNER (880 x 300) — Animated Minecraft Overworld Day / Night
# ---------------------------------------------------------------------------
def build_hero(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 880, 300
    rng = random.Random(42)

    defs = (
        f'<linearGradient id="sky-{theme_name}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{t["sky_top"]}"/>'
        f'<stop offset="55%" stop-color="{t["sky_mid"]}"/>'
        f'<stop offset="100%" stop-color="{t["sky_bot"]}"/>'
        f"</linearGradient>"
        f'<clipPath id="hero-clip-{theme_name}"><rect x="2" y="2" width="{w - 4}" height="{h - 4}"/></clipPath>'
    )

    p: list[str] = []
    p.append(f'<rect width="{w}" height="{h}" fill="{t["border_out"]}"/>')
    p.append(f'<g clip-path="url(#hero-clip-{theme_name})">')
    p.append(f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" fill="url(#sky-{theme_name})"/>')

    # Celestial body (Minecraft Full Moon for dark, Blocky Sun for light)
    cx, cy = 768, 52
    if theme_name == "dark":
        # Twinkling stars
        star_coords = [
            (48, 30, 4), (112, 22, 2), (186, 42, 4), (264, 24, 2), (344, 34, 4),
            (422, 20, 2), (510, 44, 4), (582, 26, 2), (642, 54, 4), (694, 22, 2),
            (724, 72, 2), (836, 36, 4), (848, 96, 2), (62, 82, 2), (470, 74, 2),
            (310, 68, 2), (610, 94, 2), (154, 76, 2),
        ]
        for i, (sx, sy, sz) in enumerate(star_coords):
            sc = t["star_dim"] if i % 4 == 0 else t["star"]
            dur = 2.0 + (i % 5) * 0.65
            p.append(
                f'<rect x="{sx}" y="{sy}" width="{sz}" height="{sz}" fill="{sc}">'
                f'<animate attributeName="opacity" values="0.9;0.25;0.9" dur="{dur:.1f}s" repeatCount="indefinite"/>'
                f"</rect>"
            )
        # Stepped soft glow halo + iconic Minecraft square full moon
        p.append(f'<rect x="{cx - 12}" y="{cy - 12}" width="60" height="60" fill="{t["celestial_halo"]}"/>')
        p.append(f'<rect x="{cx - 4}" y="{cy - 4}" width="44" height="44" fill="#f5efc81f"/>')
        p.append(f'<rect x="{cx}" y="{cy}" width="36" height="36" fill="{t["celestial"]}"/>')
        # Subtle moon craters
        p.append(f'<rect x="{cx + 6}" y="{cy + 6}" width="10" height="8" fill="{t["celestial_shade"]}"/>')
        p.append(f'<rect x="{cx + 22}" y="{cy + 20}" width="8" height="10" fill="{t["celestial_shade"]}"/>')
        p.append(f'<rect x="{cx + 8}" y="{cy + 24}" width="6" height="6" fill="{t["celestial_shade"]}" opacity="0.65"/>')
    else:
        # Pixel blocky sun with soft stepped glow
        p.append(f'<rect x="{cx - 14}" y="{cy - 14}" width="64" height="64" fill="{t["celestial_halo"]}"/>')
        p.append(f'<rect x="{cx - 4}" y="{cy - 4}" width="44" height="44" fill="{t["celestial_shade"]}"/>')
        p.append(f'<rect x="{cx}" y="{cy}" width="36" height="36" fill="{t["celestial"]}"/>')
        p.append(f'<rect x="{cx + 6}" y="{cy + 6}" width="12" height="12" fill="#fff9db"/>')

    # Animated drifting pixel clouds
    def cloud(x0: int, y0: int, cw: int, dur: int) -> str:
        c = (
            f'<g opacity="0.9">'
            f'<rect x="{x0}" y="{y0 + 8}" width="{cw}" height="10" fill="{t["cloud"]}"/>'
            f'<rect x="{x0 + 12}" y="{y0}" width="{cw - 28}" height="8" fill="{t["cloud_hi"]}"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0,0; 26,0; 0,0" dur="{dur}s" repeatCount="indefinite"/>'
            f"</g>"
        )
        return c

    p.append(cloud(82, 34, 88, 22))
    p.append(cloud(382, 24, 108, 28))
    p.append(cloud(616, 48, 76, 19))

    # Distant pixel hills
    hill_far_steps = [
        (0, 178, 120), (110, 162, 140), (240, 174, 160), (390, 154, 170),
        (550, 168, 150), (690, 152, 200),
    ]
    for hx, hy, hw in hill_far_steps:
        p.append(f'<rect x="{hx}" y="{hy}" width="{hw}" height="{h - hy}" fill="{t["hill_far"]}"/>')

    hill_near_steps = [
        (0, 202, 170), (160, 188, 150), (300, 198, 210), (500, 184, 170), (660, 176, 220),
    ]
    for hx, hy, hw in hill_near_steps:
        p.append(f'<rect x="{hx}" y="{hy}" width="{hw}" height="{h - hy}" fill="{t["hill_near"]}"/>')
        p.append(f'<rect x="{hx}" y="{hy}" width="{hw}" height="6" fill="{t["hill_edge"]}"/>')

    # Foreground pixel Minecraft terrain (grass + dirt + cobblestone)
    gy = 232
    tile = 8
    for tx in range(0, w, tile):
        # Grass top with subtle variation
        c_top = t["grass_hi"] if (tx // tile) % 5 == 0 else t["grass_top"]
        p.append(f'<rect x="{tx}" y="{gy}" width="{tile}" height="{tile}" fill="{c_top}"/>')
        fringe_h = tile if (tx // tile) % 3 != 1 else tile * 2
        c_fringe = t["grass_mid"] if (tx // tile) % 2 == 0 else t["grass_dark"]
        p.append(f'<rect x="{tx}" y="{gy + tile}" width="{tile}" height="{fringe_h}" fill="{c_fringe}"/>')
        # Dirt layer
        for ty in range(gy + tile + fringe_h, gy + 44, tile):
            dc = rng.choice([t["dirt_hi"], t["dirt_mid"], t["dirt_mid"], t["dirt_dark"]])
            p.append(f'<rect x="{tx}" y="{ty}" width="{tile}" height="{tile}" fill="{dc}"/>')
        # Stone layer
        for ty in range(gy + 44, h, tile):
            sc = rng.choice([t["stone_hi"], t["stone_mid"], t["stone_mid"], t["stone_dark"]])
            p.append(f'<rect x="{tx}" y="{ty}" width="{tile}" height="{tile}" fill="{sc}"/>')

    # Pixel grass tufts & tiny flowers along the terrain edge
    for fx, fc in [(68, t["flower_a"]), (132, t["flower_b"]), (624, t["flower_c"]), (838, t["flower_a"])]:
        p.append(f'<rect x="{fx + 2}" y="{gy - 6}" width="4" height="6" fill="{t["grass_dark"]}"/>')
        p.append(f'<rect x="{fx}" y="{gy - 12}" width="8" height="6" fill="{fc}"/>')

    # Right-side miniature Minecraft scene: Oak Tree + Crafting Table + Campfire/Torch
    # Oak tree
    tx0, ty0 = 768, gy
    p.append(f'<rect x="{tx0}" y="{ty0 - 64}" width="20" height="64" fill="{t["wood_trunk"]}"/>')
    p.append(f'<rect x="{tx0}" y="{ty0 - 64}" width="6" height="64" fill="{t["wood_dark"]}"/>')
    p.append(f'<rect x="{tx0 + 14}" y="{ty0 - 64}" width="6" height="64" fill="{t["wood_hi"]}"/>')
    # Leaves canopy
    leaf_blocks = [
        (tx0 - 32, ty0 - 92, 84, 34, t["leaf_dark"]),
        (tx0 - 24, ty0 - 110, 68, 28, t["leaf_mid"]),
        (tx0 - 14, ty0 - 122, 48, 16, t["leaf_hi"]),
        (tx0 + 10, ty0 - 96, 36, 12, t["leaf_hi"]),
        (tx0 - 34, ty0 - 76, 22, 16, t["leaf_mid"]),
        (tx0 + 30, ty0 - 80, 26, 20, t["leaf_dark"]),
    ]
    for lx, ly, lw, lh, lc in leaf_blocks:
        p.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" fill="{lc}"/>')
    # Subtle leaf highlights
    for lx, ly in [(tx0 - 16, ty0 - 102), (tx0 + 4, ty0 - 114), (tx0 + 26, ty0 - 88)]:
        p.append(f'<rect x="{lx}" y="{ly}" width="8" height="6" fill="{t["grass_hi"]}" opacity="0.65"/>')

    # Pixel Crafting Table
    cbx, cby = 684, gy - 32
    p.append(f'<rect x="{cbx}" y="{cby}" width="32" height="32" fill="{t["dirt_hi"]}"/>')
    p.append(f'<rect x="{cbx}" y="{cby}" width="32" height="6" fill="{t["oak"]}"/>')
    p.append(f'<rect x="{cbx + 4}" y="{cby + 10}" width="10" height="8" fill="{t["dirt_dark"]}"/>')
    p.append(f'<rect x="{cbx + 18}" y="{cby + 10}" width="10" height="8" fill="{t["dirt_dark"]}"/>')
    p.append(f'<rect x="{cbx + 8}" y="{cby + 20}" width="16" height="8" fill="{t["dirt_dark"]}"/>')
    # Tiny diamond sitting on top of the table
    p.append(render_sprite(ICON_DIAMOND, {"B": t["diamond"], "W": "#e6f7ff", "D": "#1b5a8a"}, cbx + 9, cby - 16, 2))

    # Glowing Torch / Campfire next to table
    tr_x, tr_y = 656, gy - 26
    p.append(f'<rect x="{tr_x}" y="{tr_y}" width="6" height="26" fill="{t["wood_trunk"]}"/>')
    p.append(f'<rect x="{tr_x - 10}" y="{tr_y - 16}" width="26" height="26" fill="#f5c84b26"><animate attributeName="opacity" values="0.6;1;0.5;0.9" dur="1.4s" repeatCount="indefinite"/></rect>')
    p.append(f'<rect x="{tr_x - 2}" y="{tr_y - 8}" width="10" height="10" fill="#ff9f2e"/>')
    p.append(f'<rect x="{tr_x}" y="{tr_y - 6}" width="6" height="6" fill="#fff3b0"/>')
    # Rising ember pixel
    p.append(
        f'<rect x="{tr_x + 2}" y="{tr_y - 14}" width="4" height="4" fill="#f5c84b">'
        f'<animate attributeName="y" values="{tr_y - 14};{tr_y - 34}" dur="2.1s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;0" dur="2.1s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # Pixel Floating Grass Block Icon / Logo Accent on far right above horizon
    # Left content — crisp status pill, massive pixel headline, role & stats
    pill_x, pill_y = 44, 34
    p.append(
        pixel_panel(
            pill_x, pill_y, 232, 26,
            t["accent_soft"], t["border_out"],
            t["grass_top"] if theme_name == "dark" else t["grass_hi"],
            t["grass_dark"], b=2,
        )
    )
    p.append(
        f'<rect x="{pill_x + 12}" y="{pill_y + 9}" width="8" height="8" fill="{"#ef4444" if theme_name == "dark" else "#dc2626"}">'
        f'<animate attributeName="opacity" values="1;0.15;1" dur="1.2s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    p.append(
        f'<text x="{pill_x + 28}" y="{pill_y + 17}" font-family="{MONO}" font-size="11" '
        f'font-weight="700" letter-spacing="0.8" fill="{t["accent_text"]}">LIVE // OPEN TO WORK</text>'
    )

    # Giant pure-pixel HEMANT / PRANJAL display name
    name_shadow = "#090c0a" if theme_name == "dark" else "#16260d"
    p.append(
        render_pixel_text(
            "HEMANT",
            x=44, y=78, scale=6,
            fill=t["text_title"] if theme_name == "dark" else "#1b2416",
            shadow=name_shadow, shadow_offset=4,
            highlight="#ffffff" if theme_name == "dark" else "#4f7a30",
        )
    )
    p.append(
        render_pixel_text(
            "PRANJAL",
            x=44, y=130, scale=6,
            fill=t["grass_top"] if theme_name == "dark" else "#ffffff",
            shadow=name_shadow, shadow_offset=4,
            highlight=t["grass_hi"] if theme_name == "dark" else "#d9f5be",
        )
    )

    # Role subtitle + school line (with crisp readability backdrop on light hills)
    if theme_name == "light":
        p.append(f'<rect x="38" y="177" width="372" height="46" fill="#182911" opacity="0.72"/>')
        p.append(f'<rect x="38" y="177" width="4" height="46" fill="{t["grass_hi"]}"/>')
    p.append(
        f'<text x="46" y="195" font-family="{MONO}" font-size="15" font-weight="700" '
        f'fill="#f8f5df">'
        f"Full-Stack Developer  ·  Data Analyst</text>"
    )
    p.append(
        f'<text x="46" y="216" font-family="{MONO}" font-size="12" '
        f'fill="{t["text_muted"] if theme_name == "dark" else "#e2f0d5"}">'
        f"B.E. CSE '29 @ Sir MVIT  ·  Bengaluru, IN</text>"
    )

    # Bottom XP-style stat strip embedded neatly into the stone/dirt ground!
    strip_y = 250
    if theme_name == "dark":
        badges = [
            ("LVL 2029", t["grass_top"], "#141f0d"),
            ("4+ HACKATHONS", t["gold"], "#261d06"),
            ("TOP 8 BLR · IIT-D", t["redstone"], "#2b100e"),
        ]
    else:
        badges = [
            ("LVL 2029", "#3c7e1a", "#fffdf5"),
            ("4+ HACKATHONS", "#b8790b", "#fffdf5"),
            ("TOP 8 BLR · IIT-D", "#a82d27", "#fffdf5"),
        ]
    bx = 44
    for label, bg_c, fg_c in badges:
        bw = len(label) * 7.6 + 22
        p.append(f'<rect x="{bx}" y="{strip_y}" width="{bw:.0f}" height="28" fill="{t["border_out"]}"/>')
        p.append(f'<rect x="{bx + 2}" y="{strip_y + 2}" width="{bw - 4:.0f}" height="24" fill="{bg_c}"/>')
        p.append(f'<rect x="{bx + 2}" y="{strip_y + 2}" width="{bw - 4:.0f}" height="3" fill="#ffffff" opacity="0.28"/>')
        p.append(
            f'<text x="{bx + bw / 2:.1f}" y="{strip_y + 18}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="11" font-weight="800" fill="{fg_c}">{escape(label)}</text>'
        )
        bx += int(bw) + 16

    # Tiny Minecraft HUD XP progress bar on the bottom right (with dark backing plate for high contrast!)
    xpb_x, xpb_y, xpb_w = 576, 250, 260
    p.append(f'<rect x="{xpb_x - 6}" y="{xpb_y - 4}" width="{xpb_w + 12}" height="36" fill="#0e120f" opacity="0.82"/>')
    p.append(
        f'<text x="{xpb_x}" y="{xpb_y + 7}" font-family="{MONO}" font-size="9" font-weight="700" '
        f'fill="#9ee362">XP · B.E. CSE PROGRESS</text>'
    )
    p.append(
        f'<text x="{xpb_x + xpb_w}" y="{xpb_y + 7}" text-anchor="end" font-family="{MONO}" '
        f'font-size="9" font-weight="700" fill="#f8f5df">SEM 03</text>'
    )
    p.append(f'<rect x="{xpb_x}" y="{xpb_y + 12}" width="{xpb_w}" height="14" fill="#0a0d0b"/>')
    p.append(f'<rect x="{xpb_x + 2}" y="{xpb_y + 14}" width="{xpb_w - 4}" height="10" fill="#182414"/>')
    for seg in range(8):
        sx = xpb_x + 4 + seg * 32
        filled = seg < 3
        fc = "#87d94a" if filled else "#283a21"
        p.append(f'<rect x="{sx}" y="{xpb_y + 16}" width="28" height="6" fill="{fc}"/>')

    p.append("</g>")
    # Crisp inner border
    p.append(
        f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" fill="none" '
        f'stroke="{t["bevel_hi"]}" stroke-width="2" opacity="0.5"/>'
    )
    return svg_wrap(w, h, "".join(p), defs=defs, title="Hemant Pranjal — Minecraft Pixel Overworld Banner")


# ---------------------------------------------------------------------------
# 2. PLAYER CARD (880 x 268) — Avatar, Hearts, Spawn Stats & Focus Bars
# ---------------------------------------------------------------------------
def build_player(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 880, 268
    p: list[str] = []

    p.append(pixel_panel(0, 0, w, h, t["bg"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=3))

    # Top title bar
    p.append(f'<rect x="3" y="3" width="{w - 6}" height="38" fill="{t["panel"]}"/>')
    p.append(f'<rect x="3" y="39" width="{w - 6}" height="2" fill="{t["divider"]}"/>')
    p.append(render_pixel_text("PLAYER PROFILE", x=22, y=15, scale=2, fill=t["accent_text"], shadow=t["text_shadow"], shadow_offset=1))
    p.append(
        f'<text x="{w - 22}" y="26" text-anchor="end" font-family="{MONO}" font-size="11" '
        f'font-weight="600" fill="{t["text_dim"]}">hemant@mvit · overworld</text>'
    )

    # Left avatar slot card
    p.append(pixel_panel(22, 56, 224, 190, t["panel"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=2))
    # Dark CRT portrait frame with high-visibility 60x60 emerald pixel portrait (RLE-merged)
    slot_x, slot_y, slot_sz = 71, 64, 126
    screen_bg = "#0a100c" if theme_name == "dark" else "#0d140f"
    p.append(pixel_slot(slot_x, slot_y, slot_sz, slot_sz, t, fill=screen_bg))
    matrix_path = Path(__file__).parent / "avatar_matrix.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    dot_pal = [
        "#10280e", "#1b4314", "#29611c", "#3c8024", "#54a02f",
        "#71be3a", "#92d858", "#b5ec86", "#d8f8ba", "#f0ffde",
    ]
    cell = 2  # Exact integer 2px pitch (60 * 2 = 120px inside 126px slot -> 3px margin)
    ox0 = slot_x + (slot_sz - len(matrix) * cell) // 2
    oy0 = slot_y + (slot_sz - len(matrix) * cell) // 2
    # Horizontal run-length merge per tone: tiny SVG size & zero hairline seams
    level_rects: dict[int, list[str]] = {k: [] for k in range(1, len(dot_pal) + 1)}
    for my, row in enumerate(matrix):
        n = len(row)
        mx = 0
        while mx < n:
            lvl = row[mx]
            if lvl == 0:
                mx += 1
                continue
            run_end = mx + 1
            while run_end < n and row[run_end] == lvl:
                run_end += 1
            rx = ox0 + mx * cell
            ry = oy0 + my * cell
            rw = (run_end - mx) * cell
            level_rects[lvl].append(
                f'<rect x="{rx}" y="{ry}" width="{rw}" height="{cell}"/>'
            )
            mx = run_end
    for lvl in range(1, len(dot_pal) + 1):
        if level_rects[lvl]:
            p.append(f'<g fill="{dot_pal[lvl - 1]}">{"".join(level_rects[lvl])}</g>')

    # 5 Minecraft Hearts row
    heart_pal = {"#": "#e03e3e", "W": "#ffb3b3"}
    for i in range(5):
        p.append(render_sprite(HEART_SPRITE, heart_pal, 81 + i * 22, 196, 2.5))

    p.append(
        f'<text x="134" y="229" text-anchor="middle" font-family="{MONO}" font-size="11" '
        f'font-weight="700" fill="{t["text_title"]}">HEMANT PRANJAL</text>'
    )
    p.append(
        f'<text x="134" y="241" text-anchor="middle" font-family="{MONO}" font-size="10" '
        f'fill="{t["text_dim"]}">@hemantpranjal007 · he/him</text>'
    )

    # Right info grid
    rx = 266
    rw = w - rx - 22
    p.append(pixel_panel(rx, 56, rw, 108, t["panel"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=2))

    info_rows = [
        ("SPAWN", "Sir MVIT, Bengaluru  ·  B.E. CSE (2025 – 2029)  ·  CGPA 8.13", t["accent_text"]),
        ("GUILD", "Technical Executive @ E-Cell SMVIT  (Oct 2026 – Present)", t["gold"]),
        ("CLASS", "Full-Stack Developer  ·  Frontend Engineer  ·  Data Analyst", t["diamond"]),
        ("QUEST", "Shipping full-stack systems, CV pipelines & BI dashboards", t["text_main"]),
    ]
    for i, (k, val, vc) in enumerate(info_rows):
        ry = 79 + i * 23
        p.append(
            f'<text x="{rx + 18}" y="{ry}" font-family="{MONO}" font-size="11" '
            f'font-weight="800" fill="{t["text_dim"]}">{k}</text>'
        )
        p.append(
            f'<text x="{rx + 84}" y="{ry}" font-family="{MONO}" font-size="12" '
            f'font-weight="600" fill="{vc}">{escape(val)}</text>'
        )
        if i < 3:
            p.append(f'<line x1="{rx + 16}" y1="{ry + 7}" x2="{rx + rw - 16}" y2="{ry + 7}" stroke="{t["divider"]}" stroke-width="1"/>')

    # Bottom right: Focus / Skill Tier Bars (segmented pixel bars, qualitative & honest!)
    p.append(pixel_panel(rx, 174, rw, 72, t["panel"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=2))
    bars = [
        ("REACT & FULL-STACK", 10, t["accent"], "CORE", rx + 18, 198),
        ("PYTHON / CV / AI", 8, t["diamond"], "BUILD", rx + 312, 198),
        ("ANALYTICS & BI", 8, t["gold"], "ACTIVE", rx + 18, 226),
        ("TESTING & DEVOPS", 9, t["redstone"], "SHIP", rx + 312, 226),
    ]
    for label, filled, color, tag, bx, by in bars:
        p.append(
            f'<text x="{bx}" y="{by}" font-family="{MONO}" font-size="10" '
            f'font-weight="700" fill="{t["text_muted"]}">{escape(label)}</text>'
        )
        p.append(
            f'<text x="{bx + 266}" y="{by}" text-anchor="end" font-family="{MONO}" '
            f'font-size="9" font-weight="800" fill="{color}">{tag}</text>'
        )
        for seg in range(12):
            sx = bx + seg * 22.3
            sc = color if seg < filled else t["slot"]
            p.append(f'<rect x="{sx:.1f}" y="{by + 6}" width="18" height="7" fill="{sc}"/>')
            if seg < filled:
                p.append(f'<rect x="{sx:.1f}" y="{by + 6}" width="18" height="2" fill="#ffffff" opacity="0.28"/>')

    return svg_wrap(w, h, "".join(p), title="Hemant Pranjal — Player Profile & Stats")


# ---------------------------------------------------------------------------
# 3. FEATURED QUESTS — Header + 4 Individual Clickable Cards (2x2 Grid)
# ---------------------------------------------------------------------------
QUEST_CARDS = [
    {
        "slug": "stockroom",
        "num": "01",
        "title": "STOCKROOM",
        "tag": "FULL-STACK · DEC 2026",
        "action": "↗ LIVE",
        "accent_key": "accent",
        "accent_soft_key": "accent_soft",
        "icon": ICON_CHEST,
        "pal_dark": {"O": "#4a2c14", "D": "#8b5a33", "Y": "#f5c84b", "W": "#fff3b0"},
        "pal_light": {"O": "#4a2c14", "D": "#8b5a33", "Y": "#c98a0b", "W": "#f7d463"},
        "line1": "Multi-tenant inventory & POS billing system",
        "line2": "20 REST APIs · atomic checkout · 75+ tests",
        "chips": ["React", "Node/Express", "Postgres", "Docker", "CI/CD"],
    },
    {
        "slug": "ecell",
        "num": "02",
        "title": "E-CELL PLATFORMS",
        "tag": "FRONTEND · DEC 2026",
        "action": "↗ LIVE",
        "accent_key": "gold",
        "accent_soft_key": "gold_soft",
        "icon": ICON_STAR,
        "pal_dark": {"Y": "#f5c84b", "W": "#fff7cc"},
        "pal_light": {"Y": "#c98a0b", "W": "#f7d463"},
        "line1": "StarPitch 4.0 event site & Member Portal",
        "line2": "Flagship pitch fest · Google OAuth onboarding",
        "chips": ["React.js", "Tailwind", "Vite", "OAuth", "Vercel"],
    },
    {
        "slug": "aegis",
        "num": "03",
        "title": "AEGISSHIELD AI",
        "tag": "SAP HACKFEST FINALIST",
        "action": "↗ PORTFOLIO",
        "accent_key": "diamond",
        "accent_soft_key": "diamond_soft",
        "icon": ICON_SHIELD,
        "pal_dark": {"B": "#1d5d8c", "D": "#68bfff", "W": "#e6f7ff"},
        "pal_light": {"B": "#1d5d8c", "D": "#68bfff", "W": "#e6f7ff"},
        "line1": "Supply-chain disruption decision platform",
        "line2": "UI/UX lead (team of 4) · Grand Finale pick",
        "chips": ["React", "SAP UI5", "Fiori", "Scenario UI"],
    },
    {
        "slug": "fireguard",
        "num": "04",
        "title": "FIREGUARD AI",
        "tag": "ELECTROHACK 4.0 · 24H",
        "action": "↗ REPO",
        "accent_key": "redstone",
        "accent_soft_key": "redstone_soft",
        "icon": ICON_FLAME,
        "pal_dark": {"R": "#e0483e", "Y": "#f7b731", "W": "#fff3b0"},
        "pal_light": {"R": "#d63b31", "Y": "#e69a12", "W": "#fff3b0"},
        "line1": "Real-time fire & smoke hazard detection",
        "line2": "190+ frames · YOLO11 (0.74 P · 0.59 mAP50)",
        "chips": ["Python", "YOLO11", "PyTorch", "OpenCV", "FastAPI"],
    },
]


def build_quests_header(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 880, 44
    p: list[str] = []
    p.append(pixel_panel(0, 0, w, h, t["panel"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=3))
    p.append(
        render_pixel_text(
            "FEATURED QUESTS", x=22, y=15, scale=2,
            fill=t["gold"], shadow=t["text_shadow"], shadow_offset=1,
        )
    )
    p.append(
        f'<text x="{w - 22}" y="26" text-anchor="end" font-family="{MONO}" font-size="11" '
        f'font-weight="600" fill="{t["text_dim"]}">click any quest card to open</text>'
    )
    return svg_wrap(w, h, "".join(p), title="Featured Quests")


def build_single_quest(card: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 432, 126
    accent = t[card["accent_key"]]
    accent_soft = t[card["accent_soft_key"]]
    pal = card["pal_dark"] if theme_name == "dark" else card["pal_light"]

    p: list[str] = []
    p.append(pixel_panel(0, 0, w, h, t["panel"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=2))
    # Left accent stripe
    p.append(f'<rect x="2" y="2" width="5" height="{h - 4}" fill="{accent}"/>')
    # Icon slot
    p.append(pixel_slot(18, 16, 36, 36, t))
    p.append(render_sprite(card["icon"], pal, 24, 22, 3))
    # Title & tag
    p.append(
        f'<text x="64" y="30" font-family="{MONO}" font-size="14.5" '
        f'font-weight="800" fill="{t["text_title"]}">{escape(card["title"])}</text>'
    )
    p.append(
        f'<text x="64" y="46" font-family="{MONO}" font-size="10" '
        f'font-weight="700" fill="{accent}">{escape(card["tag"])}</text>'
    )
    # Clickable action pill in top-right corner
    action = card["action"]
    aw = len(action) * 6.4 + 14
    ax = w - 16 - aw
    p.append(f'<rect x="{ax:.0f}" y="14" width="{aw:.0f}" height="20" fill="{accent_soft}"/>')
    p.append(
        f'<rect x="{ax:.0f}" y="14" width="{aw:.0f}" height="20" fill="none" '
        f'stroke="{accent}" stroke-width="1"/>'
    )
    p.append(
        f'<text x="{ax + aw / 2:.1f}" y="27.5" text-anchor="middle" font-family="{MONO}" '
        f'font-size="9.5" font-weight="800" fill="{accent}">{escape(action)}</text>'
    )
    # Body lines
    p.append(
        f'<text x="18" y="70" font-family="{MONO}" font-size="11.5" '
        f'fill="{t["text_main"]}">{escape(card["line1"])}</text>'
    )
    p.append(
        f'<text x="18" y="86" font-family="{MONO}" font-size="11.5" '
        f'fill="{t["text_muted"]}">{escape(card["line2"])}</text>'
    )
    # Tech chips
    chx = 18
    for chip in card["chips"]:
        chw = len(chip) * 6.4 + 14
        p.append(f'<rect x="{chx}" y="97" width="{chw:.0f}" height="18" fill="{accent_soft}"/>')
        p.append(
            f'<rect x="{chx}" y="97" width="{chw:.0f}" height="18" fill="none" '
            f'stroke="{accent}" stroke-width="1" opacity="0.5"/>'
        )
        p.append(
            f'<text x="{chx + chw / 2:.1f}" y="109" text-anchor="middle" '
            f'font-family="{MONO}" font-size="9.2" font-weight="700" fill="{accent}">{escape(chip)}</text>'
        )
        chx += int(chw) + 6

    return svg_wrap(w, h, "".join(p), title=f"{card['title']} — {card['action']}")


# ---------------------------------------------------------------------------
# 4. TECH INVENTORY (880 x 262) — Minecraft Hotbar Slot Matrix
# ---------------------------------------------------------------------------
def build_inventory(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 880, 262
    p: list[str] = []

    p.append(pixel_panel(0, 0, w, h, t["bg"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=3))
    p.append(f'<rect x="3" y="3" width="{w - 6}" height="38" fill="{t["panel"]}"/>')
    p.append(f'<rect x="3" y="39" width="{w - 6}" height="2" fill="{t["divider"]}"/>')
    p.append(render_pixel_text("TECH INVENTORY", x=22, y=15, scale=2, fill=t["diamond"], shadow=t["text_shadow"], shadow_offset=1))
    p.append(
        f'<text x="{w - 22}" y="26" text-anchor="end" font-family="{MONO}" font-size="11" '
        f'font-weight="600" fill="{t["text_dim"]}">crafting loadout · full-stack + data</text>'
    )

    rows = [
        (
            "LANGUAGES",
            ICON_INGOT,
            {"W": "#e6e8ec", "L": "#bfc6cf", "D": "#7d8794"},
            t["text_main"],
            ["JavaScript ES6+", "Python", "SQL", "C / C++"],
        ),
        (
            "FRONTEND",
            ICON_EMERALD,
            {"G": "#2e7d1d", "W": "#a7f06e", "D": "#1e5213"},
            t["accent_text"],
            ["React.js", "Tailwind CSS", "Vite", "HTML5 / CSS3", "SAP UI5 / Fiori"],
        ),
        (
            "BACKEND",
            ICON_DIAMOND,
            {"B": "#1d5d8c", "W": "#b3e5ff", "D": "#123c5c"},
            t["diamond"],
            ["Node.js", "Express.js", "FastAPI", "PostgreSQL"],
        ),
        (
            "DEVOPS & QA",
            ICON_PICKAXE,
            {"Y": "#f5c84b", "O": "#8b5a33"},
            t["gold"],
            ["Git & GitHub", "Docker", "GH Actions", "Vercel / Render", "Vitest", "Supertest"],
        ),
        (
            "TOOLS",
            ICON_COMPASS,
            {"D": t["amethyst"], "W": "#f8f5df", "B": "#68bfff", "R": "#e0483e"},
            t["amethyst"],
            ["YOLO11", "Power BI", "Tableau"],
        ),
    ]

    for i, (cat, icon, pal, color, items) in enumerate(rows):
        ry = 52 + i * 40
        # Category slot
        p.append(pixel_panel(22, ry, 148, 32, t["panel_alt"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=2))
        p.append(render_sprite(icon, pal, 32, ry + 8, 2))
        p.append(
            f'<text x="56" y="{ry + 20}" font-family="{MONO}" font-size="11" '
            f'font-weight="800" fill="{color}">{escape(cat)}</text>'
        )

        # Item inventory slots (exact right-edge alignment across all rows)
        ix = 180
        right_edge = w - 22
        total_w = right_edge - ix
        gap = 6
        n = len(items)
        for j, item in enumerate(items):
            sx = round(ix + j * (total_w + gap) / n)
            sx_end = round(ix + (j + 1) * (total_w + gap) / n - gap)
            sw = sx_end - sx
            p.append(pixel_slot(sx, ry, sw, 32, t))
            p.append(
                f'<text x="{sx + sw / 2:.1f}" y="{ry + 20}" text-anchor="middle" '
                f'font-family="{MONO}" font-size="10.5" font-weight="700" '
                f'fill="{t["text_title"]}">{escape(item)}</text>'
            )

    return svg_wrap(w, h, "".join(p), title="Hemant Pranjal — Tech Inventory")


# ---------------------------------------------------------------------------
# 5. ADVANCEMENTS UNLOCKED (880 x 208) — Minecraft Toast Cards (2x3)
# ---------------------------------------------------------------------------
def build_advancements(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 880, 208
    p: list[str] = []

    p.append(pixel_panel(0, 0, w, h, t["bg"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=3))
    p.append(f'<rect x="3" y="3" width="{w - 6}" height="38" fill="{t["panel"]}"/>')
    p.append(f'<rect x="3" y="39" width="{w - 6}" height="2" fill="{t["divider"]}"/>')
    p.append(render_pixel_text("ADVANCEMENTS", x=22, y=15, scale=2, fill=t["accent_text"], shadow=t["text_shadow"], shadow_offset=1))
    p.append(
        f'<text x="{w - 22}" y="26" text-anchor="end" font-family="{MONO}" font-size="11" '
        f'font-weight="600" fill="{t["text_dim"]}">hackathons &amp; certifications unlocked</text>'
    )

    items = [
        ("Top 8 BLR Finalist", "eDC Blueprint 6.0 · IIT Delhi", t["gold"], ICON_CROWN, {"Y": "#f5c84b", "R": "#e0483e", "B": "#68bfff", "D": "#9c7210"}),
        ("SAP Grand Finalist", "SAP Hackfest 2026 · AegisShield", t["diamond"], ICON_SHIELD, {"B": "#1d5d8c", "D": "#68bfff", "W": "#e6f7ff"}),
        ("4+ Hackathons", "wHACKiest · ElectroHack 4.0", t["redstone"], ICON_FLAME, {"R": "#e0483e", "Y": "#f7b731", "W": "#fff3b0"}),
        ("React Certified", "HackerRank Frontend · Dec 2026", t["accent"], ICON_REACT, {"B": t["accent"], "W": "#e8ffe0"}),
        ("Python Essentials 1 & 2", "Cisco Networking Academy", t["amethyst"], ICON_BOOK, {"B": t["amethyst"], "W": "#f3ebff"}),
        ("Analytics & GenAI", "Deloitte · HCL GUVI · Microsoft", t["oak"], ICON_COMPASS, {"D": "#6e4729", "W": "#f8f5df", "B": "#68bfff", "R": "#e0483e"}),
    ]

    cw, ch = 270, 66
    gx, gy = 13, 14
    for idx, (title, sub, accent, icon, pal) in enumerate(items):
        col = idx % 3
        row = idx // 3
        cx = 22 + col * (cw + gx)
        cy = 56 + row * (ch + gy)
        p.append(pixel_panel(cx, cy, cw, ch, t["panel"], t["border_out"], t["bevel_hi"], t["bevel_lo"], b=2))
        p.append(pixel_slot(cx + 12, cy + 14, 38, 38, t))
        p.append(render_sprite(icon, pal, cx + 19, cy + 22, 3))
        p.append(
            f'<text x="{cx + 60}" y="{cy + 24}" font-family="{MONO}" font-size="9" '
            f'font-weight="800" fill="{accent}">ADVANCEMENT MADE!</text>'
        )
        p.append(
            f'<text x="{cx + 60}" y="{cy + 40}" font-family="{MONO}" font-size="11.5" '
            f'font-weight="800" fill="{t["text_title"]}">{escape(title)}</text>'
        )
        p.append(
            f'<text x="{cx + 60}" y="{cy + 54}" font-family="{MONO}" font-size="9.5" '
            f'fill="{t["text_muted"]}">{escape(sub)}</text>'
        )

    return svg_wrap(w, h, "".join(p), title="Hemant Pranjal — Advancements & Certifications")


def main() -> None:
    builders = {
        "hero": build_hero,
        "player": build_player,
        "quests-header": build_quests_header,
        "inventory": build_inventory,
        "advancements": build_advancements,
    }
    for name, fn in builders.items():
        for mode in ("dark", "light"):
            svg = fn(mode)
            out_path = OUT_DIR / f"{name}-{mode}.svg"
            out_path.write_text(svg, encoding="utf-8")
            print(f"wrote {out_path.relative_to(OUT_DIR.parent)} ({len(svg):,} bytes)")

    for card in QUEST_CARDS:
        for mode in ("dark", "light"):
            svg = build_single_quest(card, mode)
            out_path = OUT_DIR / f"quest-{card['slug']}-{mode}.svg"
            out_path.write_text(svg, encoding="utf-8")
            print(f"wrote {out_path.relative_to(OUT_DIR.parent)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
