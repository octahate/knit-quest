#!/usr/bin/env python3
"""
Exact 1:1 Pixel-to-Pixel Extraction of the 8 Figures Knitted on the Sweater.
Builds:
  - exact_originals/<name>_1x.png          (1x native transparent PNG)
  - exact_originals/<name>_12x.png         (12x preview on sweater charcoal)
  - exact_originals/side_by_side_check.png (Photo vs Pixel Art side-by-side)
  - exact_originals/exact_originals.json
"""

import json
import os
import struct
import zlib

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exact_originals")
SCRATCH_DIR = "/Users/Geli1/.gemini/antigravity/brain/697b64a6-84aa-4b30-b8af-124b92e6212e/scratch"
ARTIFACT_DIR = "/Users/Geli1/.gemini/antigravity/brain/697b64a6-84aa-4b30-b8af-124b92e6212e"

# Exact 5-color knit palette calibrated from the well-lit close-up photos
PALETTE = {
    ".": (0, 0, 0, 0),
    "K": (36, 35, 34, 255),      # #242322 Heather Knit Charcoal
    "R": (238, 30, 52, 255),     # #EE1E34 Cherry Sweater Crimson
    "T": (44, 126, 140, 255),    # #2C7E8C Petrol Spruce Teal
    "S": (240, 202, 162, 255),   # #F0CAA2 Warm Apricot Peach
    "W": (240, 240, 236, 255),   # #F0F0EC Crisp Wool White
}

# =============================================================================
# EXACT 1:1 KNITTED FIGURES — stitch-counted from macro close-ups!
# =============================================================================
EXACT_FIGURES = {
    # 1. SANTA (14 cols x 19 rows)
    "santa": [
        "...WW.........",
        "...WW.........",
        "....RR........",
        "...RRRRR......",
        "....RRRRRR....",
        "...RRRRRRRR...",
        "...WWSSSSKS...",
        "..WSSSSSSSSSS.",
        "..WSSWWWWWWW..",
        "....WWWWWWW...",
        "...RRRRRWW....",
        "..RRRRWRRRRR..",
        ".RRRRRRRRRRRR.",
        ".WWRRRWRRRRWW.",
        ".SSSKKKKKKSSS.",
        ".SSRRRRRRRRSS.",
        "...RRR..RRR...",
        "..WWW....WWW..",
        ".WWWW....WWWW.",
    ],

    # 2. JUMPING ELF (16 cols x 17 rows)
    # Fixed:
    #  - Overall straps CONNECTED (col 6 -> col 7 -> W button; col 10 -> col 11 -> W button!)
    #  - Mouth narrowed cleanly (WW centered under eyes, peach on both sides, chin tucked at col 11!)
    "elf": [
        "....WW..........",
        "....WW..........",
        ".....TTT........",
        "......RRR.......",
        ".....TTTTT.SSS..",
        ".....RRRRR.SSS..",
        "....TTTTTTTTSS..",
        "....SKKSSKSSKTT.",
        "....SKSSSKSSKST.",
        "....SKKSSSWWSTT.",
        ".....SSSSSSSTT..",
        "..TTTTRTTTRTTT..",
        "SSTTTTTRTTTRTT.W",
        "SSSTTTTWRRRWRRWW",
        ".S..RTRRRRRRRRWW",
        "..WWWRRRRRRRRRWW",
        ".WWW.RRRRRRR....",
    ],

    # 3. RED COIN (8x10 — exact vertical oval/diamond coin from zoom_p1_coin.png!)
    "coin": [
        "..RRRR..",
        ".RRRRRR.",
        "RRRRRRRR",
        "RRR..RRR",
        "RR....RR",
        "RR....RR",
        "RRR..RRR",
        "RRRRRRRR",
        ".RRRRRR.",
        "..RRRR..",
    ],

    # 4. RED SNOWFLAKE (7x5 — exact knit 8-point star with chunky center & crisp gaps, no vertical walls!)
    "snowflake": [
        "R..R..R",
        ".R.R.R.",
        "R.RRR.R",
        ".R.R.R.",
        "R..R..R",
    ],

    # 5. CANDY CANE (17x10 — exact 10 alternating R/W stripes & tight hook from zoom_p4_cane.png!)
    "candycane": [
        "........RRRRRRR..",
        ".......WWWW..WWWW",
        "......RRRR....RRR",
        ".....WWWW....WWWW",
        "....RRRR...RRRR..",
        "...WWWW..........",
        "..RRRR...........",
        ".WWWW............",
        "RRRR.............",
        "WWW..............",
    ],

    # 6. CHRISTMAS TREE + WHITE STAR (11x14 — exact 9x7 thin-ray star from zoom_p3_star.png
    #    sitting directly on top of the notched teal tree with 4 red ornaments!)
    "tree": [
        ".W...W...W.",
        "..W..W..W..",
        "...W.W.W...",
        ".WWWWWWWWW.",
        "...W.W.W...",
        "..W..W..W..",
        ".W...W...W.",
        ".....T.....",
        "....TRT....",
        "...TTTTT...",
        ".TTTTTTRTT.",
        "...TTTTT...",
        "..TTRTTTT..",
        "TTTTTTTTTRT",
    ],

    # 7. TEAL GIFT (10x10)
    "tealgift": [
        "....WR....",
        "...TWWR...",
        "..TTTWWR..",
        ".TTTTTRRR.",
        "TTTTTRRWWR",
        ".TTTRRRTWW",
        "..TRRTTTT.",
        "...RTTTT..",
        "....TTT...",
        ".....T....",
    ],

    # 8. RED STONE / SNOW-CAPPED BRICK BLOCK (15x14 — 1-stitch scale from zoom_p3_stone.png:
    #    crisp 2px white snow top-left cap + thin 1px brick mortar grid!)
    "stone": [
        "......W........",
        ".....WWR.......",
        "....WWRRR......",
        "...WWRRRRR.....",
        "..WWRRRRWRR....",
        ".WWRRRRWRRRR...",
        "WWRRRWRWRRWRR..",
        ".RRRWRRRRWRRRR.",
        "..RRRRRRWRRRWRR",
        "...RRRRWRRRWRR.",
        "....RRWRRRWRR..",
        ".....WRRRWRR...",
        "......RRWRR....",
        ".......RRR.....",
    ],
}


def encode_png_rgba(w: int, h: int, pixels) -> bytes:
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"".join(bytes(c) for c in row) for row in pixels)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def read_bmp_rgb(path: str):
    with open(path, "rb") as f:
        data = f.read()
    offset = struct.unpack_from("<I", data, 10)[0]
    w, h = struct.unpack_from("<ii", data, 18)
    bpp = struct.unpack_from("<H", data, 28)[0]
    abs_h = abs(h)
    row_size = ((bpp * w + 31) // 32) * 4
    ch = bpp // 8
    px = []
    for y in range(abs_h):
        src_y = (abs_h - 1 - y) if h > 0 else y
        base = offset + src_y * row_size
        row = []
        for x in range(w):
            b, g, r = data[base + x * ch : base + x * ch + 3]
            row.append((r, g, b, 255))
        px.append(row)
    return w, abs_h, px


def resize_nn(img, tw, th):
    sh, sw = len(img), len(img[0])
    return [[img[int(y * sh / th)][int(x * sw / tw)] for x in range(tw)] for y in range(th)]


def render_grid(grid, bg=None):
    h = len(grid)
    w = len(grid[0])
    for r_i, row in enumerate(grid):
        assert len(row) == w, f"Row {r_i} len {len(row)} != {w}"
    out = []
    for row in grid:
        prow = []
        for ch in row:
            c = PALETTE[ch]
            if c[3] == 0 and bg is not None:
                c = bg
            prow.append(c)
        out.append(prow)
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bg = PALETTE["K"]

    for name, grid in EXACT_FIGURES.items():
        h, w = len(grid), len(grid[0])
        native = render_grid(grid, bg=None)
        with open(os.path.join(OUT_DIR, f"{name}_1x.png"), "wb") as f:
            f.write(encode_png_rgba(w, h, native))

        prev = resize_nn(render_grid(grid, bg=bg), w * 12, h * 12)
        with open(os.path.join(OUT_DIR, f"{name}_12x.png"), "wb") as f:
            f.write(encode_png_rgba(w * 12, h * 12, prev))

    _, _, p1 = read_bmp_rgb(os.path.join(SCRATCH_DIR, "p1_santa.bmp"))
    _, _, p2 = read_bmp_rgb(os.path.join(SCRATCH_DIR, "p2_elf.bmp"))
    _, _, p3 = read_bmp_rgb(os.path.join(SCRATCH_DIR, "p3_redgift.bmp"))
    _, _, p4 = read_bmp_rgb(os.path.join(SCRATCH_DIR, "p4_motifs.bmp"))

    def crop(px, x0, y0, x1, y1):
        return [row[x0:x1] for row in px[y0:y1]]

    pairs = [
        ("santa", crop(p1, 215, 395, 548, 800)),
        ("elf", crop(p2, 120, 400, 572, 782)),
        ("coin", crop(p1, 395, 140, 555, 310)),
        ("snowflake", crop(p3, 185, 108, 342, 232)),
        ("candycane", crop(p4, 205, 170, 435, 335)),
        ("tree", crop(p4, 475, 180, 655, 390)),
        ("tealgift", crop(p4, 175, 415, 400, 600)),
        ("stone", crop(p3, 255, 495, 525, 715)),
    ]

    cell_box = 220
    pad = 16
    pair_w = cell_box * 2 + pad
    sheet_w = pair_w * 2 + pad * 3
    sheet_h = (cell_box + pad) * 4 + pad
    sheet = [[(20, 20, 22, 255) for _ in range(sheet_w)] for _ in range(sheet_h)]

    def blit(dst, src, ox, oy):
        for y, row in enumerate(src):
            for x, px in enumerate(row):
                if 0 <= oy + y < len(dst) and 0 <= ox + x < len(dst[0]):
                    dst[oy + y][ox + x] = px

    for idx, (name, photo_crop) in enumerate(pairs):
        col = idx % 2
        row = idx // 2
        bx = pad + col * (pair_w + pad)
        by = pad + row * (cell_box + pad)

        ph, pw = len(photo_crop), len(photo_crop[0])
        scale = min(cell_box / pw, cell_box / ph)
        tw, th = max(1, int(pw * scale)), max(1, int(ph * scale))
        photo_scaled = resize_nn(photo_crop, tw, th)
        blit(sheet, photo_scaled, bx + (cell_box - tw) // 2, by + (cell_box - th) // 2)

        art = render_grid(EXACT_FIGURES[name], bg=bg)
        ah, aw = len(art), len(art[0])
        iscale = max(1, min(cell_box // aw, cell_box // ah))
        aw_s, ah_s = aw * iscale, ah * iscale
        art_scaled = resize_nn(art, aw_s, ah_s)
        for y in range(cell_box):
            for x in range(cell_box):
                sheet[by + y][bx + cell_box + pad // 2 + x] = bg
        blit(sheet, art_scaled, bx + cell_box + pad // 2 + (cell_box - aw_s) // 2, by + (cell_box - ah_s) // 2)

    out_cmp = os.path.join(OUT_DIR, "side_by_side_check.png")
    data = encode_png_rgba(sheet_w, sheet_h, sheet)
    with open(out_cmp, "wb") as f:
        f.write(data)
    with open(os.path.join(ARTIFACT_DIR, "side_by_side_check.png"), "wb") as f:
        f.write(data)

    with open(os.path.join(OUT_DIR, "exact_originals.json"), "w") as f:
        json.dump(EXACT_FIGURES, f, indent=2)

    print("Rebuilt side-by-side comparison:", out_cmp)


if __name__ == "__main__":
    main()
