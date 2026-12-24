#!/usr/bin/env python3
"""
Builds the Sweater Pixel Art Pack:
  - 1x native transparent PNG character sheets (16x20 frames -> 64x160 sheets)
  - 1x native transparent PNG tileset (16x16 tiles -> 128x144 sheet)
  - 6x upscaled charcoal-knit preview sheets + 4x live platformer mockup PNG
  - Palette files (.hex, .gpl, .json)
  - Engine-ready JSON metadata (Godot/Unity/Phaser/Aseprite friendly)
  - Self-contained interactive HTML previewer & tilemap sandbox (preview.html)
Zero external dependencies (pure Python stdlib).
"""

import base64
import json
import os
import struct
import zlib

from sprites_data import CHAR_H, CHAR_W, ELF_ANIMS, PALETTE, PALETTE_INFO, SANTA_ANIMS
from tileset_data import TILESET_ROWS

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# Pure-Python RGBA PNG encoder
# ---------------------------------------------------------------------------
def encode_png(width: int, height: int, rgba_rows: list[bytes]) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw = b"".join(b"\x00" + row for row in rgba_rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def save_png(path: str, width: int, height: int, pixels: list[list[tuple[int, int, int, int]]]) -> bytes:
    rgba_rows = [b"".join(bytes(px) for px in row) for row in pixels]
    data = encode_png(width, height, rgba_rows)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return data


def make_canvas(width: int, height: int, fill=(0, 0, 0, 0)):
    return [[fill for _ in range(width)] for _ in range(height)]


def validate_grid(grid: list[str], label: str, expected_w: int = 16, expected_h: int = 16):
    if len(grid) != expected_h:
        raise ValueError(f"{label}: expected {expected_h} rows, got {len(grid)}")
    for r_idx, row in enumerate(grid):
        if len(row) != expected_w:
            raise ValueError(f"{label} row {r_idx}: expected {expected_w} cols, got {len(row)} ({row!r})")
        for c_idx, ch in enumerate(row):
            if ch not in PALETTE:
                raise ValueError(f"{label} ({r_idx},{c_idx}): invalid palette char {ch!r}")


def blit_grid(canvas, grid: list[str], ox: int, oy: int, flip_x: bool = False):
    gw = len(grid[0])
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            rgba = PALETTE[ch]
            if rgba[3] == 0:
                continue
            tx = ox + ((gw - 1 - x) if flip_x else x)
            ty = oy + y
            if 0 <= ty < len(canvas) and 0 <= tx < len(canvas[0]):
                canvas[ty][tx] = rgba


def upscale_nearest(pixels, scale: int):
    out = []
    for row in pixels:
        scaled_row = []
        for px in row:
            scaled_row.extend([px] * scale)
        for _ in range(scale):
            out.append(list(scaled_row))
    return out


def render_preview_with_grid(
    pixels,
    scale: int,
    bg_rgba=(36, 35, 34, 255),
    grid_rgba=(60, 58, 56, 255),
    cell_w: int = 16,
    cell_h: int = 16,
):
    h = len(pixels)
    w = len(pixels[0])
    out_w = w * scale
    out_h = h * scale
    out = make_canvas(out_w, out_h, bg_rgba)
    for y in range(h):
        for x in range(w):
            px = pixels[y][x]
            if px[3] > 0:
                for dy in range(scale):
                    for dx in range(scale):
                        out[y * scale + dy][x * scale + dx] = px
    for gy in range(0, out_h, cell_h * scale):
        for x in range(out_w):
            if out[gy][x] == bg_rgba:
                out[gy][x] = grid_rgba
    for gx in range(0, out_w, cell_w * scale):
        for y in range(out_h):
            if out[y][gx] == bg_rgba:
                out[y][gx] = grid_rgba
    return out


# ---------------------------------------------------------------------------
# Build Character Sheet (16x20 frames)
# ---------------------------------------------------------------------------
def build_character(name: str, anims):
    cols = 4
    rows = len(anims)
    w, h = cols * CHAR_W, rows * CHAR_H
    canvas = make_canvas(w, h)
    meta = {
        "name": name,
        "frame_width": CHAR_W,
        "frame_height": CHAR_H,
        "columns": cols,
        "rows": rows,
        "sheet_width": w,
        "sheet_height": h,
        "animations": [],
    }
    for r_idx, (anim_name, fps, frames) in enumerate(anims):
        if len(frames) != cols:
            raise ValueError(f"{name}.{anim_name}: expected {cols} frames, got {len(frames)}")
        frame_rects = []
        for c_idx, grid in enumerate(frames):
            validate_grid(grid, f"{name}.{anim_name}[{c_idx}]", CHAR_W, CHAR_H)
            blit_grid(canvas, grid, c_idx * CHAR_W, r_idx * CHAR_H)
            frame_rects.append({"x": c_idx * CHAR_W, "y": r_idx * CHAR_H, "w": CHAR_W, "h": CHAR_H})
        meta["animations"].append({
            "name": anim_name,
            "row": r_idx,
            "fps": fps,
            "frame_count": len(frames),
            "frames": frame_rects,
        })

    sheet_path = os.path.join(OUT_DIR, "sprites", f"{name}_sheet.png")
    png_bytes = save_png(sheet_path, w, h, canvas)

    prev = render_preview_with_grid(canvas, scale=6, cell_w=CHAR_W, cell_h=CHAR_H)
    save_png(os.path.join(OUT_DIR, "previews", f"{name}_preview_6x.png"), len(prev[0]), len(prev), prev)

    meta_path = os.path.join(OUT_DIR, "sprites", f"{name}_sheet.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    return png_bytes, meta, canvas


# ---------------------------------------------------------------------------
# Build Tileset Sheet (16x16 tiles)
# ---------------------------------------------------------------------------
def build_tileset():
    cols = 8
    rows = len(TILESET_ROWS)
    w, h = cols * 16, rows * 16
    canvas = make_canvas(w, h)
    tile_lookup = {}
    meta = {
        "name": "sweater_tileset",
        "tile_width": 16,
        "tile_height": 16,
        "columns": cols,
        "rows": rows,
        "sheet_width": w,
        "sheet_height": h,
        "categories": [],
        "tiles": [],
    }
    tile_id = 0
    for r_idx, (cat_name, tiles) in enumerate(TILESET_ROWS):
        if len(tiles) != cols:
            raise ValueError(f"tileset row {cat_name}: expected {cols} tiles, got {len(tiles)}")
        meta["categories"].append({"name": cat_name, "row": r_idx})
        for c_idx, (t_name, desc, grid) in enumerate(tiles):
            validate_grid(grid, f"tile.{t_name}", 16, 16)
            blit_grid(canvas, grid, c_idx * 16, r_idx * 16)
            tile_lookup[t_name] = grid
            meta["tiles"].append({
                "id": tile_id,
                "name": t_name,
                "category": cat_name,
                "description": desc,
                "col": c_idx,
                "row": r_idx,
                "x": c_idx * 16,
                "y": r_idx * 16,
                "w": 16,
                "h": 16,
            })
            tile_id += 1

    sheet_path = os.path.join(OUT_DIR, "tileset", "tileset.png")
    png_bytes = save_png(sheet_path, w, h, canvas)

    prev = render_preview_with_grid(canvas, scale=6, cell_w=16, cell_h=16)
    save_png(os.path.join(OUT_DIR, "previews", "tileset_preview_6x.png"), len(prev[0]), len(prev), prev)

    meta_path = os.path.join(OUT_DIR, "tileset", "tileset.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    return png_bytes, meta, tile_lookup


# ---------------------------------------------------------------------------
# Build Live Platformer Scene Mockup (20x12 tiles = 320x192 -> 4x = 1280x768)
# ---------------------------------------------------------------------------
def build_mockup(tile_lookup):
    tw, th = 20, 12
    w, h = tw * 16, th * 16
    canvas = make_canvas(w, h, PALETTE["K"])

    for y in range(th):
        for x in range(tw):
            if (x * 7 + y * 13) % 5 == 0:
                blit_grid(canvas, tile_lookup["bg_snowfall_b"], x * 16, y * 16)
            elif (x + y) % 2 == 0:
                blit_grid(canvas, tile_lookup["bg_snowfall_a"], x * 16, y * 16)

    def place(tile_name, gx, gy):
        blit_grid(canvas, tile_lookup[tile_name], gx * 16, gy * 16)

    # HUD top
    place("hud_santa_icon", 0, 0)
    place("hud_heart_full", 1, 0)
    place("hud_heart_full", 2, 0)
    place("hud_heart_empty", 3, 0)
    place("hud_elf_icon", 17, 0)
    place("item_ring_0", 18, 0)

    # Bottom terrain islands
    place("terrain_tl", 0, 10)
    for x in range(1, 6):
        place("terrain_top", x, 10)
    place("terrain_tr", 6, 10)
    place("terrain_left", 0, 11)
    for x in range(1, 6):
        place("terrain_center", x, 11)
    place("terrain_right", 6, 11)

    place("terrain_tl", 11, 10)
    for x in range(12, 19):
        place("terrain_top", x, 10)
    place("terrain_tr", 19, 10)
    place("terrain_left", 11, 11)
    for x in range(12, 19):
        place("terrain_center", x, 11)
    place("terrain_right", 19, 11)

    # Hazard pit + moving sleigh
    for x in range(7, 11):
        place("spikes_up", x, 11)
    place("moving_sleigh_left", 7, 9)
    place("moving_sleigh_mid", 8, 9)
    place("moving_sleigh_right", 9, 9)

    # Vertical chimney (right) & teal column (left)
    place("v_chimney_top", 18, 6)
    place("v_chimney_mid", 18, 7)
    place("v_chimney_mid", 18, 8)
    place("v_chimney_base", 18, 9)

    place("v_teal_top", 1, 5)
    place("v_teal_mid", 1, 6)
    place("v_teal_mid", 1, 7)
    place("v_teal_mid", 1, 8)
    place("v_teal_base", 1, 9)

    # Horizontal snow platform + ladder beside it
    place("plat_snow_left", 2, 6)
    place("plat_snow_mid_a", 3, 6)
    place("plat_snow_mid_b", 4, 6)
    place("plat_snow_right", 5, 6)

    place("ladder_top", 6, 6)
    place("ladder_mid", 6, 7)
    place("ladder_mid", 6, 8)
    place("ladder_mid", 6, 9)

    # Horizontal candy-cane beam + one-way knit ledge
    place("h_candycane_left", 8, 5)
    place("h_candycane_mid", 9, 5)
    place("h_candycane_mid", 10, 5)
    place("h_candycane_right", 11, 5)

    place("oneway_left", 13, 4)
    place("oneway_mid", 14, 4)
    place("oneway_mid", 15, 4)
    place("oneway_right", 16, 4)

    # Interactive snow-brick / gift / '?' / cracked ice blocks
    place("block_breakable", 12, 7)
    place("block_gift_red", 13, 7)
    place("block_mystery", 14, 7)
    place("block_gift_teal", 15, 7)
    place("block_cracked_ice", 16, 7)

    # Vertical candy-cane pole + spring
    place("v_candycane_pole", 11, 6)
    place("v_candycane_pole", 11, 7)
    place("v_candycane_pole", 11, 8)
    place("block_spring_idle", 12, 9)

    # Scenery & props
    place("prop_tree_small", 2, 9)
    place("prop_signpost", 4, 9)
    place("prop_tree_tall_top", 14, 8)
    place("prop_tree_tall_bot", 14, 9)
    place("prop_lamp_top", 16, 8)
    place("prop_lamp_base", 16, 9)
    place("checkpoint_flag", 3, 5)
    place("goal_door", 15, 3)

    # Collectibles
    place("item_candycane", 7, 4)
    place("item_ring_0", 9, 3)
    place("item_ring_1", 10, 3)
    place("item_snowflake_0", 6, 3)
    place("item_snowflake_1", 12, 2)
    place("item_mini_gift", 14, 6)
    place("item_star_white", 18, 4)

    # 16x20 Characters (feet planted cleanly at bottom of ground tile: y = (gy+1)*16 - 20)
    santa_idle = SANTA_ANIMS[0][2][0]
    santa_run = SANTA_ANIMS[1][2][0]
    elf_jump = ELF_ANIMS[2][2][1]      # Exact approved sweater jump pose!
    elf_flip = ELF_ANIMS[2][2][2]      # Exact 180-deg upside-down flip!

    blit_grid(canvas, santa_idle, 3 * 16, 10 * 16 - CHAR_H)
    blit_grid(canvas, santa_run, 2 * 16 + 6, 6 * 16 - CHAR_H)
    blit_grid(canvas, elf_jump, 9 * 16, 5 * 16 - CHAR_H + 2)
    blit_grid(canvas, elf_flip, 12 * 16, 6 * 16 - CHAR_H)

    save_png(os.path.join(OUT_DIR, "previews", "mockup_scene_1x.png"), w, h, canvas)
    up = upscale_nearest(canvas, 4)
    save_png(os.path.join(OUT_DIR, "previews", "mockup_scene_4x.png"), len(up[0]), len(up), up)


# ---------------------------------------------------------------------------
# Export Palette Files
# ---------------------------------------------------------------------------
def build_palette_files():
    with open(os.path.join(OUT_DIR, "palette.hex"), "w") as f:
        for p in PALETTE_INFO:
            f.write(p["hex"].lstrip("#").lower() + "\n")

    with open(os.path.join(OUT_DIR, "palette.gpl"), "w") as f:
        f.write("GIMP Palette\n")
        f.write("Name: Sweater 5-Color Knit\n")
        f.write("Columns: 5\n#\n")
        for p in PALETTE_INFO:
            r, g, b = p["rgb"]
            f.write(f"{r:3d} {g:3d} {b:3d}\t{p['name']}\n")

    with open(os.path.join(OUT_DIR, "palette.json"), "w") as f:
        json.dump({"name": "Sweater 5-Color Knit", "colors": PALETTE_INFO}, f, indent=2)


# ---------------------------------------------------------------------------
# Build Self-Contained Interactive HTML Previewer & Tilemap Sandbox
# ---------------------------------------------------------------------------
def build_html_previewer(santa_png: bytes, elf_png: bytes, tileset_png: bytes, santa_meta, elf_meta, tileset_meta):
    b64_santa = base64.b64encode(santa_png).decode("ascii")
    b64_elf = base64.b64encode(elf_png).decode("ascii")
    b64_tiles = base64.b64encode(tileset_png).decode("ascii")

    embedded_data = json.dumps({
        "palette": PALETTE_INFO,
        "santa": santa_meta,
        "elf": elf_meta,
        "tileset": tileset_meta,
    })

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Sweater Pixel Art Pack — Interactive Previewer</title>
<style>
  :root {{
    --bg: #171615;
    --panel: #21201f;
    --border: #363432;
    --text: #f0f0ec;
    --muted: #a29f99;
    --red: #ee1e34;
    --teal: #2c7e8c;
    --cream: #f0caa2;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }}
  header {{
    padding: 18px 24px;
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    background: #1b1a19;
  }}
  header h1 {{
    margin: 0;
    font-size: 18px;
    letter-spacing: 0.03em;
  }}
  header h1 span {{ color: var(--red); }}
  .palette-bar {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    align-items: center;
  }}
  .swatch {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 9px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 12px;
    cursor: pointer;
    transition: border-color .15s;
  }}
  .swatch:hover {{ border-color: var(--cream); }}
  .swatch-dot {{
    width: 14px;
    height: 14px;
    border-radius: 3px;
    border: 1px solid rgba(255,255,255,0.25);
  }}
  .tabs {{
    display: flex;
    gap: 6px;
    padding: 12px 24px 0;
    border-bottom: 1px solid var(--border);
    background: #1b1a19;
  }}
  .tab {{
    padding: 9px 16px;
    background: transparent;
    border: 1px solid transparent;
    border-bottom: none;
    border-radius: 8px 8px 0 0;
    color: var(--muted);
    font: inherit;
    font-size: 13px;
    cursor: pointer;
  }}
  .tab.active {{
    background: var(--bg);
    color: var(--text);
    border-color: var(--border);
    margin-bottom: -1px;
    padding-bottom: 10px;
  }}
  main {{
    padding: 20px 24px 40px;
    max-width: 1320px;
    margin: 0 auto;
  }}
  .section {{ display: none; }}
  .section.active {{ display: block; }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 380px 1fr;
    gap: 20px;
    align-items: start;
  }}
  @media (max-width: 900px) {{
    .grid-2 {{ grid-template-columns: 1fr; }}
  }}
  .card {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
  }}
  .card h2 {{
    margin: 0 0 12px;
    font-size: 14px;
    color: var(--cream);
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }}
  .controls {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 12px;
    align-items: center;
  }}
  button, select {{
    font: inherit;
    font-size: 12px;
    padding: 6px 11px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: #2b2928;
    color: var(--text);
    cursor: pointer;
  }}
  button:hover {{ border-color: var(--teal); }}
  button.primary {{ background: var(--red); border-color: var(--red); color: #fff; font-weight: bold; }}
  button.active-btn {{ background: var(--teal); border-color: var(--teal); color: #fff; }}
  label {{ font-size: 12px; color: var(--muted); display: inline-flex; align-items: center; gap: 6px; }}
  canvas {{
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    display: block;
  }}
  .stage-box {{
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 264px;
    border-radius: 8px;
    border: 1px solid var(--border);
    margin-bottom: 12px;
    position: relative;
    overflow: hidden;
  }}
  .bg-charcoal {{ background: #242322; }}
  .bg-checker {{
    background-image:
      linear-gradient(45deg, #32302e 25%, transparent 25%),
      linear-gradient(-45deg, #32302e 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #32302e 75%),
      linear-gradient(-45deg, transparent 75%, #32302e 75%);
    background-size: 16px 16px;
    background-position: 0 0, 0 8px, 8px -8px, -8px 0;
    background-color: #242322;
  }}
  .bg-teal {{ background: #143940; }}
  .bg-white {{ background: #eceae3; }}
  .anim-list {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 6px;
    margin-bottom: 12px;
  }}
  .strip-row {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 10px;
  }}
  .frame-thumb {{
    border: 2px solid var(--border);
    border-radius: 6px;
    padding: 4px;
    background: #242322;
    cursor: pointer;
    text-align: center;
    font-size: 11px;
    color: var(--muted);
  }}
  .frame-thumb.active {{ border-color: var(--red); color: var(--text); }}
  .sheet-wrap {{
    overflow: auto;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px;
    background: #242322;
  }}
  .tile-meta {{
    font-size: 12px;
    color: var(--muted);
    margin-top: 8px;
  }}
  .tile-meta strong {{ color: var(--text); }}
  .sandbox-layout {{
    display: grid;
    grid-template-columns: 310px 1fr;
    gap: 16px;
    align-items: start;
  }}
  @media (max-width: 960px) {{
    .sandbox-layout {{ grid-template-columns: 1fr; }}
  }}
  .toast {{
    position: fixed;
    bottom: 18px;
    right: 18px;
    background: var(--teal);
    color: #fff;
    padding: 8px 14px;
    border-radius: 6px;
    font-size: 12px;
    opacity: 0;
    pointer-events: none;
    transition: opacity .2s;
  }}
  .toast.show {{ opacity: 1; }}
</style>
</head>
<body>
<header>
  <h1>SWEATER <span>16×20 / 16×16</span> PIXEL ART PACK</h1>
  <div class="palette-bar" id="paletteBar"></div>
</header>

<div class="tabs">
  <button class="tab active" data-tab="characters">Characters (Santa &amp; Elf · 16×20)</button>
  <button class="tab" data-tab="tileset">Tileset &amp; Blocks (72 Tiles · 16×16)</button>
  <button class="tab" data-tab="sandbox">Interactive Level &amp; Block Sandbox</button>
</div>

<main>
  <!-- CHARACTERS TAB -->
  <section class="section active" id="tab-characters">
    <div class="grid-2">
      <div class="card">
        <h2>Live Sprite Animator (16×20)</h2>
        <div class="controls">
          <button id="btnSanta" class="active-btn">Santa (32f)</button>
          <button id="btnElf">Elf (32f)</button>
          <button id="btnFlip">Flip X</button>
          <button id="btnPlayPause" class="primary">Pause</button>
        </div>
        <div class="stage-box bg-charcoal" id="charStageBox">
          <canvas id="charCanvas" width="192" height="240"></canvas>
        </div>
        <div class="controls">
          <label>FPS <input type="range" id="fpsSlider" min="1" max="16" value="6" /> <span id="fpsVal">6</span></label>
          <label>BG
            <select id="bgSelect">
              <option value="bg-charcoal">Sweater Charcoal</option>
              <option value="bg-checker">Transparent Checker</option>
              <option value="bg-teal">Winter Night Teal</option>
              <option value="bg-white">Light Paper</option>
            </select>
          </label>
          <label><input type="checkbox" id="pixelGridToggle" checked /> Pixel Grid</label>
        </div>
        <div class="anim-list" id="animButtons"></div>
        <div class="strip-row" id="frameStrip"></div>
      </div>

      <div class="card">
        <h2 id="sheetTitle">Full Sprite Sheet (64×160 native @ 4×)</h2>
        <p style="margin:0 0 10px;font-size:12px;color:var(--muted);">Click any cell to jump straight to that animation &amp; frame. Every row is one 4-frame animation on a 16×20 character grid.</p>
        <div class="sheet-wrap">
          <canvas id="fullCharSheet" width="256" height="640" style="cursor:pointer;"></canvas>
        </div>
      </div>
    </div>
  </section>

  <!-- TILESET TAB -->
  <section class="section" id="tab-tileset">
    <div class="grid-2">
      <div class="card">
        <h2>Tile Inspector &amp; 3×3 Seamless Test</h2>
        <div class="stage-box bg-charcoal" style="min-height:190px;gap:16px;padding:12px;">
          <canvas id="tileZoom" width="160" height="160"></canvas>
          <canvas id="tileRepeat" width="144" height="144" title="3x3 seamless repeat test"></canvas>
        </div>
        <div class="tile-meta" id="tileMeta"></div>
        <p style="font-size:11px;color:var(--muted);margin-top:10px;">
          Left: 10× pixel view. Right: 3×3 tiled repeat preview to verify horizontal &amp; vertical seams.
        </p>
      </div>
      <div class="card">
        <h2>Full Platformer Tileset (128×144 native, 8×9 = 72 tiles @ 4×)</h2>
        <p style="margin:0 0 10px;font-size:12px;color:var(--muted);">Click any tile to inspect its name, grid position, and tiling seams.</p>
        <div class="sheet-wrap">
          <canvas id="fullTileset" width="512" height="576" style="cursor:pointer;"></canvas>
        </div>
      </div>
    </div>
  </section>

  <!-- SANDBOX TAB -->
  <section class="section" id="tab-sandbox">
    <div class="sandbox-layout">
      <div class="card">
        <h2>Tile Palette (Click to Paint)</h2>
        <div class="controls">
          <button id="btnPresetScene" class="active-btn">Load Demo Level</button>
          <button id="btnClearMap">Clear</button>
          <button id="btnErase">Eraser</button>
        </div>
        <div class="sheet-wrap" style="padding:6px;">
          <canvas id="sandboxPalette" width="256" height="288" style="cursor:pointer;"></canvas>
        </div>
        <div class="tile-meta" id="brushInfo" style="margin-top:8px;"></div>
      </div>
      <div class="card">
        <h2>Live Platformer Block Tester (20×12 tiles @ 3×)</h2>
        <div class="controls">
          <span style="font-size:12px;color:var(--muted);">Left-click/drag to paint blocks · Right-click to erase · Animated Santa &amp; Elf patrol live!</span>
        </div>
        <div class="sheet-wrap" style="padding:8px;">
          <canvas id="sandboxCanvas" width="960" height="576" style="cursor:crosshair;"></canvas>
        </div>
      </div>
    </div>
  </section>
</main>

<div class="toast" id="toast">Copied!</div>

<script>
const PACK = {embedded_data};
const CHAR_W = {CHAR_W}, CHAR_H = {CHAR_H};
const IMG_SRC = {{
  santa: "data:image/png;base64,{b64_santa}",
  elf: "data:image/png;base64,{b64_elf}",
  tileset: "data:image/png;base64,{b64_tiles}",
}};

const images = {{}};
let loadedCount = 0;
for (const [k, src] of Object.entries(IMG_SRC)) {{
  const img = new Image();
  img.onload = () => {{
    images[k] = img;
    loadedCount++;
    if (loadedCount === 3) initApp();
  }};
  img.src = src;
}}

function showToast(msg) {{
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(t._timer);
  t._timer = setTimeout(() => t.classList.remove("show"), 1400);
}}

const pBar = document.getElementById("paletteBar");
for (const c of PACK.palette) {{
  const el = document.createElement("div");
  el.className = "swatch";
  el.title = `Click to copy ${{c.hex}}`;
  el.innerHTML = `<span class="swatch-dot" style="background:${{c.hex}}"></span><strong>${{c.key}}</strong> ${{c.hex}}`;
  el.onclick = () => {{
    navigator.clipboard?.writeText(c.hex);
    showToast(`Copied ${{c.name}} (${{c.hex}})`);
  }};
  pBar.appendChild(el);
}}

document.querySelectorAll(".tab").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
  }};
}});

function initApp() {{
  let activeChar = "santa";
  let activeAnimIdx = 0;
  let activeFrame = 0;
  let playing = true;
  let flipX = false;
  let fps = 6;
  let lastTick = 0;

  const charCanvas = document.getElementById("charCanvas");
  const charCtx = charCanvas.getContext("2d");
  const fullCharCanvas = document.getElementById("fullCharSheet");
  const fullCharCtx = fullCharCanvas.getContext("2d");

  function currentMeta() {{ return PACK[activeChar]; }}

  function rebuildAnimButtons() {{
    const wrap = document.getElementById("animButtons");
    wrap.innerHTML = "";
    currentMeta().animations.forEach((a, idx) => {{
      const b = document.createElement("button");
      b.textContent = `${{idx}}: ${{a.name}}`;
      if (idx === activeAnimIdx) b.classList.add("active-btn");
      b.onclick = () => {{
        activeAnimIdx = idx;
        activeFrame = 0;
        fps = a.fps;
        document.getElementById("fpsSlider").value = fps;
        document.getElementById("fpsVal").textContent = fps;
        rebuildAnimButtons();
        rebuildFrameStrip();
        drawChar();
        drawFullCharSheet();
      }};
      wrap.appendChild(b);
    }});
  }}

  function rebuildFrameStrip() {{
    const strip = document.getElementById("frameStrip");
    strip.innerHTML = "";
    const anim = currentMeta().animations[activeAnimIdx];
    for (let f = 0; f < anim.frame_count; f++) {{
      const box = document.createElement("div");
      box.className = "frame-thumb" + (f === activeFrame ? " active" : "");
      const c = document.createElement("canvas");
      c.width = CHAR_W * 3; c.height = CHAR_H * 3;
      const ctx = c.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(images[activeChar], f * CHAR_W, anim.row * CHAR_H, CHAR_W, CHAR_H, 0, 0, CHAR_W * 3, CHAR_H * 3);
      box.appendChild(c);
      const lbl = document.createElement("div");
      lbl.textContent = `f${{f}}`;
      box.appendChild(lbl);
      box.onclick = () => {{
        playing = false;
        document.getElementById("btnPlayPause").textContent = "Play";
        activeFrame = f;
        rebuildFrameStrip();
        drawChar();
        drawFullCharSheet();
      }};
      strip.appendChild(box);
    }}
  }}

  function drawChar() {{
    const anim = currentMeta().animations[activeAnimIdx];
    charCtx.clearRect(0, 0, charCanvas.width, charCanvas.height);
    charCtx.imageSmoothingEnabled = false;
    charCtx.save();
    if (flipX) {{
      charCtx.translate(charCanvas.width, 0);
      charCtx.scale(-1, 1);
    }}
    charCtx.drawImage(images[activeChar], activeFrame * CHAR_W, anim.row * CHAR_H, CHAR_W, CHAR_H, 0, 0, 192, 240);
    charCtx.restore();

    if (document.getElementById("pixelGridToggle").checked) {{
      charCtx.strokeStyle = "rgba(255,255,255,0.09)";
      charCtx.lineWidth = 1;
      for (let i = 1; i < CHAR_W; i++) {{
        const p = i * 12 + 0.5;
        charCtx.beginPath(); charCtx.moveTo(p, 0); charCtx.lineTo(p, 240); charCtx.stroke();
      }}
      for (let j = 1; j < CHAR_H; j++) {{
        const p = j * 12 + 0.5;
        charCtx.beginPath(); charCtx.moveTo(0, p); charCtx.lineTo(192, p); charCtx.stroke();
      }}
    }}
  }}

  function drawFullCharSheet() {{
    const s = 4;
    const sw = 4 * CHAR_W, sh = 8 * CHAR_H;
    fullCharCtx.clearRect(0, 0, fullCharCanvas.width, fullCharCanvas.height);
    fullCharCtx.imageSmoothingEnabled = false;
    fullCharCtx.drawImage(images[activeChar], 0, 0, sw, sh, 0, 0, sw * s, sh * s);
    fullCharCtx.strokeStyle = "rgba(255,255,255,0.12)";
    for (let x = 0; x <= 4; x++) {{
      fullCharCtx.beginPath(); fullCharCtx.moveTo(x * CHAR_W * s, 0); fullCharCtx.lineTo(x * CHAR_W * s, sh * s); fullCharCtx.stroke();
    }}
    for (let y = 0; y <= 8; y++) {{
      fullCharCtx.beginPath(); fullCharCtx.moveTo(0, y * CHAR_H * s); fullCharCtx.lineTo(sw * s, y * CHAR_H * s); fullCharCtx.stroke();
    }}
    fullCharCtx.strokeStyle = "#ee1e34";
    fullCharCtx.lineWidth = 2;
    fullCharCtx.strokeRect(activeFrame * CHAR_W * s + 1, activeAnimIdx * CHAR_H * s + 1, CHAR_W * s - 2, CHAR_H * s - 2);
    document.getElementById("sheetTitle").textContent = `${{activeChar.toUpperCase()}} Sprite Sheet (64×160 native @ 4×)`;
  }}

  fullCharCanvas.onclick = (e) => {{
    const r = fullCharCanvas.getBoundingClientRect();
    const col = Math.floor((e.clientX - r.left) / (CHAR_W * 4));
    const row = Math.floor((e.clientY - r.top) / (CHAR_H * 4));
    if (col >= 0 && col < 4 && row >= 0 && row < 8) {{
      activeAnimIdx = row;
      activeFrame = col;
      rebuildAnimButtons();
      rebuildFrameStrip();
      drawChar();
      drawFullCharSheet();
    }}
  }};

  document.getElementById("btnSanta").onclick = () => {{
    activeChar = "santa";
    document.getElementById("btnSanta").classList.add("active-btn");
    document.getElementById("btnElf").classList.remove("active-btn");
    rebuildAnimButtons(); rebuildFrameStrip(); drawChar(); drawFullCharSheet();
  }};
  document.getElementById("btnElf").onclick = () => {{
    activeChar = "elf";
    document.getElementById("btnElf").classList.add("active-btn");
    document.getElementById("btnSanta").classList.remove("active-btn");
    rebuildAnimButtons(); rebuildFrameStrip(); drawChar(); drawFullCharSheet();
  }};
  document.getElementById("btnFlip").onclick = (e) => {{
    flipX = !flipX;
    e.target.classList.toggle("active-btn", flipX);
    drawChar();
  }};
  document.getElementById("btnPlayPause").onclick = (e) => {{
    playing = !playing;
    e.target.textContent = playing ? "Pause" : "Play";
  }};
  document.getElementById("fpsSlider").oninput = (e) => {{
    fps = Number(e.target.value);
    document.getElementById("fpsVal").textContent = fps;
  }};
  document.getElementById("bgSelect").onchange = (e) => {{
    document.getElementById("charStageBox").className = "stage-box " + e.target.value;
  }};
  document.getElementById("pixelGridToggle").onchange = drawChar;

  // ---------------- TILESET INSPECTOR ----------------
  let selectedTileId = 0;
  const fullTileCanvas = document.getElementById("fullTileset");
  const fullTileCtx = fullTileCanvas.getContext("2d");
  const tileZoomCanvas = document.getElementById("tileZoom");
  const tileZoomCtx = tileZoomCanvas.getContext("2d");
  const tileRepeatCanvas = document.getElementById("tileRepeat");
  const tileRepeatCtx = tileRepeatCanvas.getContext("2d");

  function drawTilesetInspector() {{
    const tile = PACK.tileset.tiles[selectedTileId];
    fullTileCtx.clearRect(0, 0, fullTileCanvas.width, fullTileCanvas.height);
    fullTileCtx.imageSmoothingEnabled = false;
    fullTileCtx.drawImage(images.tileset, 0, 0, 128, 144, 0, 0, 512, 576);
    fullTileCtx.strokeStyle = "rgba(255,255,255,0.12)";
    fullTileCtx.lineWidth = 1;
    for (let x = 0; x <= 8; x++) {{
      fullTileCtx.beginPath(); fullTileCtx.moveTo(x * 64, 0); fullTileCtx.lineTo(x * 64, 576); fullTileCtx.stroke();
    }}
    for (let y = 0; y <= 9; y++) {{
      fullTileCtx.beginPath(); fullTileCtx.moveTo(0, y * 64); fullTileCtx.lineTo(512, y * 64); fullTileCtx.stroke();
    }}
    fullTileCtx.strokeStyle = "#ee1e34";
    fullTileCtx.lineWidth = 3;
    fullTileCtx.strokeRect(tile.col * 64 + 1.5, tile.row * 64 + 1.5, 61, 61);

    tileZoomCtx.clearRect(0, 0, 160, 160);
    tileZoomCtx.imageSmoothingEnabled = false;
    tileZoomCtx.drawImage(images.tileset, tile.x, tile.y, 16, 16, 0, 0, 160, 160);

    tileRepeatCtx.clearRect(0, 0, 144, 144);
    tileRepeatCtx.imageSmoothingEnabled = false;
    for (let ry = 0; ry < 3; ry++) {{
      for (let rx = 0; rx < 3; rx++) {{
        tileRepeatCtx.drawImage(images.tileset, tile.x, tile.y, 16, 16, rx * 48, ry * 48, 48, 48);
      }}
    }}

    document.getElementById("tileMeta").innerHTML =
      `<strong>${{tile.name}}</strong> (#${{tile.id}})<br>` +
      `${{tile.description}}<br>` +
      `Category: <strong>${{tile.category}}</strong> · Grid: (${{tile.col}}, ${{tile.row}}) · Pixel Rect: (${{tile.x}}, ${{tile.y}}, 16, 16)`;
  }}

  fullTileCanvas.onclick = (e) => {{
    const r = fullTileCanvas.getBoundingClientRect();
    const col = Math.floor((e.clientX - r.left) / 64);
    const row = Math.floor((e.clientY - r.top) / 64);
    const id = row * 8 + col;
    if (id >= 0 && id < PACK.tileset.tiles.length) {{
      selectedTileId = id;
      drawTilesetInspector();
    }}
  }};

  // ---------------- INTERACTIVE SANDBOX ----------------
  const MAP_W = 20, MAP_H = 12;
  let mapGrid = Array.from({{ length: MAP_H }}, () => Array(MAP_W).fill(-1));
  let brushTile = 1;
  const palCanvas = document.getElementById("sandboxPalette");
  const palCtx = palCanvas.getContext("2d");
  const sbCanvas = document.getElementById("sandboxCanvas");
  const sbCtx = sbCanvas.getContext("2d");

  const byName = Object.fromEntries(PACK.tileset.tiles.map(t => [t.name, t.id]));

  function loadDemoLevel() {{
    mapGrid = Array.from({{ length: MAP_H }}, () => Array(MAP_W).fill(-1));
    const set = (name, x, y) => {{ if (byName[name] !== undefined) mapGrid[y][x] = byName[name]; }};
    set("terrain_tl", 0, 10); for (let x = 1; x <= 5; x++) set("terrain_top", x, 10); set("terrain_tr", 6, 10);
    set("terrain_left", 0, 11); for (let x = 1; x <= 5; x++) set("terrain_center", x, 11); set("terrain_right", 6, 11);
    set("terrain_tl", 11, 10); for (let x = 12; x <= 18; x++) set("terrain_top", x, 10); set("terrain_tr", 19, 10);
    set("terrain_left", 11, 11); for (let x = 12; x <= 18; x++) set("terrain_center", x, 11); set("terrain_right", 19, 11);
    for (let x = 7; x <= 10; x++) set("spikes_up", x, 11);
    set("moving_sleigh_left", 7, 9); set("moving_sleigh_mid", 8, 9); set("moving_sleigh_right", 9, 9);
    set("v_teal_top", 1, 5); set("v_teal_mid", 1, 6); set("v_teal_mid", 1, 7); set("v_teal_mid", 1, 8); set("v_teal_base", 1, 9);
    set("v_chimney_top", 18, 6); set("v_chimney_mid", 18, 7); set("v_chimney_mid", 18, 8); set("v_chimney_base", 18, 9);
    set("plat_snow_left", 2, 6); set("plat_snow_mid_a", 3, 6); set("plat_snow_mid_b", 4, 6); set("plat_snow_right", 5, 6);
    set("ladder_top", 6, 6); set("ladder_mid", 6, 7); set("ladder_mid", 6, 8); set("ladder_mid", 6, 9);
    set("h_candycane_left", 8, 5); set("h_candycane_mid", 9, 5); set("h_candycane_mid", 10, 5); set("h_candycane_right", 11, 5);
    set("oneway_left", 13, 4); set("oneway_mid", 14, 4); set("oneway_mid", 15, 4); set("oneway_right", 16, 4);
    set("block_breakable", 12, 7); set("block_gift_red", 13, 7); set("block_mystery", 14, 7); set("block_gift_teal", 15, 7); set("block_cracked_ice", 16, 7);
    set("v_candycane_pole", 11, 6); set("v_candycane_pole", 11, 7); set("v_candycane_pole", 11, 8); set("block_spring_idle", 12, 9);
    set("prop_tree_small", 2, 9); set("prop_signpost", 4, 9);
    set("prop_tree_tall_top", 14, 8); set("prop_tree_tall_bot", 14, 9);
    set("prop_lamp_top", 16, 8); set("prop_lamp_base", 16, 9);
    set("checkpoint_flag", 3, 5); set("goal_door", 15, 3);
    set("item_candycane", 7, 4); set("item_ring_0", 9, 3); set("item_snowflake_0", 6, 3); set("item_mini_gift", 14, 6);
  }}

  function drawSandboxPalette() {{
    palCtx.clearRect(0, 0, 256, 288);
    palCtx.imageSmoothingEnabled = false;
    palCtx.drawImage(images.tileset, 0, 0, 128, 144, 0, 0, 256, 288);
    if (brushTile >= 0) {{
      const t = PACK.tileset.tiles[brushTile];
      palCtx.strokeStyle = "#ee1e34";
      palCtx.lineWidth = 2;
      palCtx.strokeRect(t.col * 32 + 1, t.row * 32 + 1, 30, 30);
      document.getElementById("brushInfo").innerHTML = `Brush: <strong>${{t.name}}</strong>`;
    }} else {{
      document.getElementById("brushInfo").innerHTML = `Brush: <strong>Eraser</strong>`;
    }}
  }}

  palCanvas.onclick = (e) => {{
    const r = palCanvas.getBoundingClientRect();
    const col = Math.floor((e.clientX - r.left) / 32);
    const row = Math.floor((e.clientY - r.top) / 32);
    const id = row * 8 + col;
    if (id >= 0 && id < PACK.tileset.tiles.length) {{
      brushTile = id;
      drawSandboxPalette();
    }}
  }};

  let painting = false;
  let eraseDrag = false;
  function paintAt(e) {{
    const r = sbCanvas.getBoundingClientRect();
    const x = Math.floor((e.clientX - r.left) / 48);
    const y = Math.floor((e.clientY - r.top) / 48);
    if (x >= 0 && x < MAP_W && y >= 0 && y < MAP_H) {{
      mapGrid[y][x] = eraseDrag ? -1 : brushTile;
    }}
  }}
  sbCanvas.oncontextmenu = e => e.preventDefault();
  sbCanvas.onmousedown = e => {{ painting = true; eraseDrag = (e.button === 2); paintAt(e); }};
  sbCanvas.onmousemove = e => {{ if (painting) paintAt(e); }};
  window.addEventListener("mouseup", () => {{ painting = false; }});

  document.getElementById("btnPresetScene").onclick = loadDemoLevel;
  document.getElementById("btnClearMap").onclick = () => {{
    mapGrid = Array.from({{ length: MAP_H }}, () => Array(MAP_W).fill(-1));
  }};
  document.getElementById("btnErase").onclick = () => {{ brushTile = -1; drawSandboxPalette(); }};

  function drawSandbox(now) {{
    sbCtx.fillStyle = "#242322";
    sbCtx.fillRect(0, 0, sbCanvas.width, sbCanvas.height);
    sbCtx.imageSmoothingEnabled = false;
    const bgA = PACK.tileset.tiles[byName["bg_snowfall_a"]];
    const bgB = PACK.tileset.tiles[byName["bg_snowfall_b"]];
    for (let y = 0; y < MAP_H; y++) {{
      for (let x = 0; x < MAP_W; x++) {{
        if ((x * 7 + y * 13) % 5 === 0) sbCtx.drawImage(images.tileset, bgB.x, bgB.y, 16, 16, x * 48, y * 48, 48, 48);
        else if ((x + y) % 2 === 0) sbCtx.drawImage(images.tileset, bgA.x, bgA.y, 16, 16, x * 48, y * 48, 48, 48);
      }}
    }}
    sbCtx.strokeStyle = "rgba(255,255,255,0.05)";
    for (let x = 0; x <= MAP_W; x++) {{ sbCtx.beginPath(); sbCtx.moveTo(x * 48, 0); sbCtx.lineTo(x * 48, 576); sbCtx.stroke(); }}
    for (let y = 0; y <= MAP_H; y++) {{ sbCtx.beginPath(); sbCtx.moveTo(0, y * 48); sbCtx.lineTo(960, y * 48); sbCtx.stroke(); }}

    for (let y = 0; y < MAP_H; y++) {{
      for (let x = 0; x < MAP_W; x++) {{
        const id = mapGrid[y][x];
        if (id >= 0) {{
          const t = PACK.tileset.tiles[id];
          sbCtx.drawImage(images.tileset, t.x, t.y, 16, 16, x * 48, y * 48, 48, 48);
        }}
      }}
    }}

    // Live animated 16x20 actors (48x60 at 3x, feet planted squarely on tiles!)
    const tSec = now / 1000;
    const runFrame = Math.floor(tSec * 8) % 4;
    const idleFrame = Math.floor(tSec * 4) % 4;
    const patrolX = 2.2 + ((Math.sin(tSec * 1.4) + 1) / 2) * 2.2;
    const dir = Math.cos(tSec * 1.4) >= 0 ? 1 : -1;

    sbCtx.save();
    if (dir < 0) {{
      sbCtx.translate(patrolX * 48 + 48, 6 * 48 - 60);
      sbCtx.scale(-1, 1);
      sbCtx.drawImage(images.santa, runFrame * CHAR_W, CHAR_H, CHAR_W, CHAR_H, 0, 0, 48, 60);
    }} else {{
      sbCtx.drawImage(images.santa, runFrame * CHAR_W, CHAR_H, CHAR_W, CHAR_H, patrolX * 48, 6 * 48 - 60, 48, 60);
    }}
    sbCtx.restore();

    sbCtx.drawImage(images.santa, idleFrame * CHAR_W, 0, CHAR_W, CHAR_H, 3 * 48, 10 * 48 - 60, 48, 60);

    const bouncePhase = (tSec * 1.2) % 1;
    const jumpArc = Math.sin(bouncePhase * Math.PI);
    const elfY = (5 - jumpArc * 1.6) * 48 - 60;
    const elfJumpFrame = bouncePhase < 0.15 ? 0 : bouncePhase < 0.45 ? 1 : bouncePhase < 0.72 ? 2 : 3;
    sbCtx.drawImage(images.elf, elfJumpFrame * CHAR_W, 2 * CHAR_H, CHAR_W, CHAR_H, 9.5 * 48, elfY, 48, 60);
  }}

  function loop(now) {{
    if (playing && now - lastTick >= 1000 / fps) {{
      lastTick = now;
      activeFrame = (activeFrame + 1) % 4;
      drawChar();
      drawFullCharSheet();
      document.querySelectorAll(".frame-thumb").forEach((el, i) => el.classList.toggle("active", i === activeFrame));
    }}
    drawSandbox(now);
    requestAnimationFrame(loop);
  }}

  rebuildAnimButtons();
  rebuildFrameStrip();
  drawChar();
  drawFullCharSheet();
  drawTilesetInspector();
  loadDemoLevel();
  drawSandboxPalette();
  requestAnimationFrame(loop);
}}
</script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "preview.html"), "w") as f:
        f.write(html)


def main():
    santa_png, santa_meta, _ = build_character("santa", SANTA_ANIMS)
    elf_png, elf_meta, _ = build_character("elf", ELF_ANIMS)
    tileset_png, tileset_meta, tile_lookup = build_tileset()
    build_mockup(tile_lookup)
    build_palette_files()

    pack_meta = {
        "name": "Sweater Pixel Art Pack",
        "character_frame_size": [CHAR_W, CHAR_H],
        "tile_size": [16, 16],
        "palette": PALETTE_INFO,
        "sheets": {
            "santa": "sprites/santa_sheet.png",
            "elf": "sprites/elf_sheet.png",
            "tileset": "tileset/tileset.png",
        },
        "counts": {
            "santa_frames": 32,
            "elf_frames": 32,
            "tiles": len(tileset_meta["tiles"]),
        },
    }
    with open(os.path.join(OUT_DIR, "pack_metadata.json"), "w") as f:
        json.dump(pack_meta, f, indent=2)

    build_html_previewer(santa_png, elf_png, tileset_png, santa_meta, elf_meta, tileset_meta)
    print("Successfully built Sweater Pixel Art Pack!")
    print(f"  - Santa frames: {pack_meta['counts']['santa_frames']} (16x20 -> sprites/santa_sheet.png)")
    print(f"  - Elf frames:   {pack_meta['counts']['elf_frames']} (16x20 -> sprites/elf_sheet.png)")
    print(f"  - Tiles:        {pack_meta['counts']['tiles']} (16x16 -> tileset/tileset.png)")
    print("  - Interactive HTML previewer: preview.html")


if __name__ == "__main__":
    main()
