#!/usr/bin/env python3
"""
Builds the complete, self-contained sweater holiday platformer game:
  - sprites/enemies_sheet.png (64x32 native: 2 enemies x 4 frames in strict 5-color knit palette)
  - game.html & index.html (zero-dependency playable 4-World x 5-Level curated campaign baked
               from the best of 40,000 verified seeds, crisp 5x5 pixel bitmap font, exact
               integer canvas scaling, OG Mario physics, full HTML5 Gamepad API support,
               and Web Audio chiptune SFX)
"""

import base64
import json
import os

from build_pack import blit_grid, make_canvas, save_png, validate_grid
from sprites_data import CHAR_H, CHAR_W, PALETTE_INFO

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

ENEMY_ANIMS = [
    # Row 0: Frost Golem (teal/white knit yeti with crimson scarf)
    [
        [
            "................",
            ".....WWWWWW.....",
            "....WWWWWWWW....",
            "...WWTTTTTTWW...",
            "...WKWWTTWWKW...",
            "...WWTTTTTTWW...",
            "...WWWWWWWWWW...",
            "..RRRRRRRRRRRR..",
            "...WWTTTTTTWW...",
            "..WWWTTTTTTWWW..",
            "..WWTTTTTTTTWW..",
            "...WTTTTTTTTW...",
            "....TTT..TTT....",
            "...TTT....TTT...",
            "..WWWW....WWWW..",
            "................",
        ],
        [
            "................",
            "................",
            ".....WWWWWW.....",
            "....WWWWWWWW....",
            "...WWTTTTTTWW...",
            "...WKWWTTWWKW...",
            "...WWTTTTTTWW...",
            "...WWWWWWWWWW...",
            "..RRRRRRRRRRRR..",
            "..WWWTTTTTTWWW..",
            "..WWTTTTTTTTWW..",
            "...WTTTTTTTTW...",
            ".....TTTTTT.....",
            "....TTT..TTT....",
            "...WWWW..WWWW...",
            "................",
        ],
        [
            ".....WWWWWW.....",
            "....WWWWWWWW....",
            "...WWTTTTTTWW...",
            "...WKWWKKWWKW...",
            "...WWTTTTTTWW...",
            "...WWWWWWWWWW...",
            "..RRRRRRRRRRRR..",
            ".WWWWTTTTTTWWWW.",
            ".WW.TTTTTTTT.WW.",
            "....TTTTTTTT....",
            "....TTT..TTT....",
            "...WWWW..WWWW...",
            "................",
            "................",
            "................",
            "................",
        ],
        [
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "...WWWWWWWWWW...",
            "..WKWTTTTTTWKW..",
            ".RRRRRRRRRRRRRR.",
            ".WWTTTTTTTTTTWW.",
            "..WWWWWWWWWWWW..",
            "................",
            "................",
        ],
    ],
    # Row 1: Bauble Hopper (bouncing festive crimson ornament with teal cap & eyes)
    [
        [
            "................",
            "......TTTT......",
            ".....TTTTTT.....",
            "....RRRRRRRR....",
            "...RRRRRRRRRR...",
            "..RRWWRRRRRRRR..",
            "..RRWKRRRRWKRR..",
            "..RRRRRRRRRRRR..",
            "..RRRRRRRRRRRR..",
            "..RRWWWWWWWWRR..",
            "...RRRRRRRRRR...",
            "....RRRRRRRR....",
            ".....RR..RR.....",
            "....WWW..WWW....",
            "................",
            "................",
        ],
        [
            "................",
            "................",
            "................",
            "................",
            "......TTTT......",
            "....TTTTTTTT....",
            "...RRRRRRRRRR...",
            "..RRWWRRRRRRRR..",
            ".RRRWKRRRRWKRRR.",
            ".RRRRRRRRRRRRRR.",
            ".RRRWWWWWWWWRRR.",
            "..RRRRRRRRRRRR..",
            "...RRR....RRR...",
            "..WWWW....WWWW..",
            "................",
            "................",
        ],
        [
            "......TTTT......",
            ".....TTTTTT.....",
            "....RRRRRRRR....",
            "...RRWWRRRRRR...",
            "...RRWKRRWKRR...",
            "...RRRRRRRRRR...",
            "...RRRRRRRRRR...",
            "...RRWWWWWWRR...",
            "....RRRRRRRR....",
            ".....RRRRRR.....",
            ".....RR..RR.....",
            "....WWW..WWW....",
            "................",
            "................",
            "................",
            "................",
        ],
        [
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "....TTTTTTTT....",
            "..RRWWRRRRRRRR..",
            ".RRRWKRRRRWKRRR.",
            ".RRRWWWWWWWWRRR.",
            "..WWWWWWWWWWWW..",
            "................",
            "................",
        ],
    ],
]


def build_enemies_sheet() -> bytes:
    w, h = 64, 32
    canvas = make_canvas(w, h)
    for r_idx, frames in enumerate(ENEMY_ANIMS):
        for c_idx, grid in enumerate(frames):
            validate_grid(grid, f"enemy[{r_idx}][{c_idx}]", 16, 16)
            blit_grid(canvas, grid, c_idx * 16, r_idx * 16)
    return save_png(os.path.join(OUT_DIR, "sprites", "enemies_sheet.png"), w, h, canvas)


def read_b64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def build_game():
    enemies_png = build_enemies_sheet()

    b64_santa = read_b64(os.path.join(OUT_DIR, "sprites", "santa_sheet.png"))
    b64_elf = read_b64(os.path.join(OUT_DIR, "sprites", "elf_sheet.png"))
    b64_tiles = read_b64(os.path.join(OUT_DIR, "tileset", "tileset.png"))
    b64_enemies = base64.b64encode(enemies_png).decode("ascii")

    with open(os.path.join(OUT_DIR, "tileset", "tileset.json")) as f:
        tileset_meta = json.load(f)
    tile_index = {t["name"]: [t["x"], t["y"]] for t in tileset_meta["tiles"]}

    with open(os.path.join(OUT_DIR, "curated_campaign.json")) as f:
        curated_data = json.load(f)
    # Strip verbose metadata to keep game.html lean and deterministic
    curated_worlds = []
    for w in curated_data["worlds"]:
        curated_worlds.append({
            "id": w["id"],
            "name": w["name"],
            "short": w["short"],
            "theme": w["theme"],
            "subtitle": w["subtitle"],
            "levels": [
                {
                    "id": lv["id"],
                    "worldId": lv["worldId"],
                    "levelNum": lv["levelNum"],
                    "worldName": lv["worldName"],
                    "name": lv["name"],
                    "subtitle": lv["subtitle"],
                    "difficulty": lv["difficulty"],
                    "seed": lv["seed"],
                    "rows": lv["rows"],
                }
                for lv in w["levels"]
            ],
        })

    curated_campaign_json = json.dumps(curated_worlds, separators=(",", ":"))
    tiles_json = json.dumps(tile_index)
    palette_json = json.dumps({p["key"]: p["hex"] for p in PALETTE_INFO})

    # Note: use regular string template with explicit replacements to keep JS braces clean!
    template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="mobile-web-app-capable" content="yes" />
<title>KNIT QUEST — Sweater Holiday Platformer</title>
<style>
  :root {
    --K: #242322;
    --R: #EE1E34;
    --T: #2C7E8C;
    --S: #F0CAA2;
    --W: #F0F0EC;
  }
  * { box-sizing: border-box; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
  html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    height: 100dvh;
    background: #141312;
    color: var(--W);
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    touch-action: none;
  }
  canvas#game {
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    display: block;
    background: var(--K);
    outline: none;
  }
  /* Desktop default: Game Boy shell wrappers are transparent so canvas stays 100% pure full-viewport */
  .gb-shell, .gb-screen-bezel, .gb-screen-row, .gb-screen-well { display: contents; }
  .gb-bezel-top, .gb-battery, .gb-brand-bar, .gb-controls { display: none; }

  /* =========================================================================
     MOBILE GAME BOY SHELL (Auto-activates on phones / narrow viewports,
     or manually via body.gb-mode toggle in Menu!)
     ========================================================================= */
  body.gb-active {
    background: #0e0d0c;
    padding: env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left);
  }
  body.gb-active .gb-shell {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    justify-content: space-between;
    width: 100%;
    max-width: 440px;
    height: 100%;
    max-height: 920px;
    background: linear-gradient(165deg, #32302d 0%, #262422 55%, #1f1e1c 100%);
    border: 2px solid #44413d;
    border-radius: 16px 16px 46px 16px;
    padding: 10px 12px 12px;
    box-shadow:
      inset 0 2px 0 rgba(240, 240, 236, 0.08),
      inset 0 -4px 10px rgba(0, 0, 0, 0.45),
      0 20px 50px rgba(0, 0, 0, 0.7);
    position: relative;
    overflow: hidden;
  }
  body.gb-active .gb-screen-bezel {
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: #171615;
    border: 2px solid #3c3a37;
    border-radius: 10px 10px 28px 10px;
    padding: 8px 10px 12px;
    box-shadow: inset 0 3px 10px rgba(0, 0, 0, 0.75);
    flex-shrink: 0;
  }
  body.gb-active .gb-bezel-top {
    display: flex;
    align-items: center;
    gap: 8px;
    padding-right: 30px;
  }
  body.gb-active .gb-stripes {
    flex: 1;
    height: 5px;
    border-top: 2px solid var(--R);
    border-bottom: 2px solid var(--T);
    opacity: 0.9;
  }
  body.gb-active .gb-bezel-title {
    font-size: 8px;
    letter-spacing: 0.12em;
    color: #b5b0a8;
    white-space: nowrap;
  }
  body.gb-active .gb-screen-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  body.gb-active .gb-battery {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    font-size: 7px;
    letter-spacing: 0.08em;
    color: #8f8a82;
    flex-shrink: 0;
  }
  body.gb-active .gb-led {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--R);
    box-shadow: 0 0 8px var(--R), 0 0 2px #fff inset;
  }
  body.gb-active .gb-screen-well {
    display: flex;
    align-items: center;
    justify-content: center;
    flex: 1;
    background: var(--K);
    border: 2px solid #0e0d0c;
    border-radius: 3px;
    overflow: hidden;
    aspect-ratio: 320 / 224;
  }
  body.gb-active .gb-brand-bar {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    padding: 6px 6px 2px;
    flex-shrink: 0;
  }
  body.gb-active .gb-brand-main {
    font-size: 13px;
    font-weight: bold;
    letter-spacing: 0.14em;
    color: var(--T);
    font-style: italic;
  }
  body.gb-active .gb-brand-main em {
    color: var(--R);
    font-style: italic;
  }
  body.gb-active .gb-brand-sub {
    font-size: 8px;
    letter-spacing: 0.14em;
    color: #8f8a82;
  }
  body.gb-active .gb-controls {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    flex: 1;
    min-height: 176px;
    padding: 4px 4px 2px;
    position: relative;
  }
  body.gb-active .gb-primary-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin: auto 0;
  }

  /* Tactile Game Boy Cross D-Pad */
  body.gb-active .gb-dpad {
    position: relative;
    width: 132px;
    height: 132px;
    flex-shrink: 0;
    touch-action: none;
  }
  body.gb-active .gb-dpad-arm {
    position: absolute;
    background: linear-gradient(180deg, #1e1d1c 0%, #121110 100%);
    border: 2px solid #3c3a37;
    border-radius: 7px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    pointer-events: none;
  }
  body.gb-active .gb-dpad-h {
    left: 4px;
    right: 4px;
    top: 44px;
    height: 44px;
  }
  body.gb-active .gb-dpad-v {
    top: 4px;
    bottom: 4px;
    left: 44px;
    width: 44px;
  }
  body.gb-active .gb-dpad-pivot {
    position: absolute;
    left: 49px;
    top: 49px;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #121110, #232120);
    border: 1px solid #2f2d2a;
    pointer-events: none;
  }
  body.gb-active .gb-dpad-dir {
    position: absolute;
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    color: #5c5954;
    pointer-events: none;
    transition: color 0.05s ease, transform 0.05s ease;
  }
  body.gb-active .gb-up    { left: 46px; top: 6px; }
  body.gb-active .gb-down  { left: 46px; bottom: 6px; }
  body.gb-active .gb-left  { left: 6px; top: 46px; }
  body.gb-active .gb-right { right: 6px; top: 46px; }
  body.gb-active .gb-dpad-dir.pressed {
    color: var(--S);
    transform: scale(0.92);
  }

  /* Classic 25-deg Slanted Cherry-Crimson B & A Pill Cluster */
  body.gb-active .gb-ab-cluster {
    position: relative;
    padding: 8px 4px;
    flex-shrink: 0;
    touch-action: none;
  }
  body.gb-active .gb-ab-pill {
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 12px 14px 20px;
    background: rgba(15, 14, 13, 0.45);
    border: 1px solid #3c3a37;
    border-radius: 44px;
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.55);
    transform: rotate(-24deg);
  }
  body.gb-active .gb-btn-slot {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }
  body.gb-active .gb-round-btn {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    background: radial-gradient(circle at 32% 28%, #ff475c 0%, var(--R) 52%, #a81022 100%);
    border: 2px solid #590a14;
    box-shadow:
      0 5px 0 #590a14,
      0 7px 12px rgba(0, 0, 0, 0.55),
      inset 0 2px 3px rgba(255, 255, 255, 0.35);
    transition: transform 0.04s ease, box-shadow 0.04s ease, filter 0.04s ease;
  }
  body.gb-active .gb-round-btn.pressed {
    transform: translateY(3px);
    box-shadow:
      0 2px 0 #590a14,
      0 3px 6px rgba(0, 0, 0, 0.5),
      inset 0 2px 4px rgba(0, 0, 0, 0.25);
    filter: brightness(1.12);
  }
  body.gb-active .gb-btn-cap {
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 0.08em;
    color: var(--S);
    display: flex;
    flex-direction: column;
    align-items: center;
    line-height: 1.05;
  }
  body.gb-active .gb-btn-cap em {
    font-style: normal;
    font-size: 7px;
    color: #9e9990;
    letter-spacing: 0.1em;
  }

  /* Classic Angled Rubber SWAP & START Pills */
  body.gb-active .gb-meta-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 26px;
    padding: 2px 0 6px;
  }
  body.gb-active .gb-pill-slot {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
    transform: rotate(-22deg);
  }
  body.gb-active .gb-rubber-btn {
    width: 48px;
    height: 15px;
    padding: 0;
    border-radius: 10px;
    border: 1px solid #484542;
    background: linear-gradient(180deg, #4b4844 0%, #2c2a28 100%);
    box-shadow: 0 3px 0 #141312, 0 4px 6px rgba(0, 0, 0, 0.45);
    touch-action: none;
  }
  body.gb-active .gb-rubber-btn.pressed {
    transform: translateY(2px);
    box-shadow: 0 1px 0 #141312;
    background: var(--T);
    border-color: var(--T);
  }
  body.gb-active .gb-pill-label {
    font-size: 8px;
    font-weight: bold;
    letter-spacing: 0.12em;
    color: #9e9990;
  }

  /* Iconic Game Boy Diagonal Speaker Grille */
  body.gb-active .gb-speaker {
    position: absolute;
    right: 12px;
    bottom: 2px;
    display: flex;
    gap: 6px;
    transform: rotate(-28deg);
    opacity: 0.65;
    pointer-events: none;
  }
  body.gb-active .gb-speaker span {
    width: 4px;
    height: 30px;
    border-radius: 3px;
    background: #141312;
    box-shadow: inset 1px 1px 2px rgba(0, 0, 0, 0.9), 1px 0 0 rgba(255, 255, 255, 0.05);
  }

  /* Menu button tucked inside Game Boy bezel top-right */
  body.gb-active .menu-toggle {
    position: absolute;
    top: 18px;
    right: 20px;
    width: 26px;
    height: 24px;
    font-size: 13px;
    opacity: 0.78;
    background: #242322;
  }

  /* Landscape Phone Mode -> GBA-style Horizontal Handheld! */
  @media (max-height: 520px) and (orientation: landscape) {
    body.gb-active .gb-shell {
      flex-direction: row;
      align-items: center;
      max-width: 100%;
      max-height: 100%;
      border-radius: 26px;
      padding: 8px 14px;
      gap: 10px;
    }
    body.gb-active .gb-bezel-top,
    body.gb-active .gb-battery,
    body.gb-active .gb-brand-bar,
    body.gb-active .gb-speaker { display: none; }
    body.gb-active .gb-screen-bezel {
      order: 2;
      flex: 1;
      height: 100%;
      padding: 4px;
      border-radius: 8px;
      justify-content: center;
    }
    body.gb-active .gb-screen-row {
      height: 100%;
      justify-content: center;
    }
    body.gb-active .gb-screen-well {
      height: 100%;
      max-width: 100%;
      flex: initial;
    }
    body.gb-active .gb-controls {
      display: contents;
    }
    body.gb-active .gb-primary-row {
      display: contents;
    }
    body.gb-active .gb-dpad {
      order: 1;
      width: 118px;
      height: 118px;
    }
    body.gb-active .gb-dpad-h { top: 39px; height: 40px; }
    body.gb-active .gb-dpad-v { left: 39px; width: 40px; }
    body.gb-active .gb-dpad-pivot { left: 43px; top: 43px; width: 32px; height: 32px; }
    body.gb-active .gb-up    { left: 39px; top: 4px; }
    body.gb-active .gb-down  { left: 39px; bottom: 4px; }
    body.gb-active .gb-left  { left: 4px; top: 39px; }
    body.gb-active .gb-right { right: 4px; top: 39px; }
    body.gb-active .gb-ab-cluster {
      order: 3;
      padding: 0;
    }
    body.gb-active .gb-ab-pill {
      padding: 8px 10px 16px;
      gap: 12px;
    }
    body.gb-active .gb-round-btn {
      width: 48px;
      height: 48px;
    }
    body.gb-active .gb-meta-row {
      position: absolute;
      left: 14px;
      bottom: 8px;
      gap: 12px;
      padding: 0;
    }
    body.gb-active .gb-rubber-btn {
      width: 36px;
      height: 12px;
    }
    body.gb-active .menu-toggle {
      top: 8px;
      right: 12px;
    }
  }
  .menu-toggle {
    position: fixed;
    top: 10px;
    right: 10px;
    z-index: 20;
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 6px;
    border: 1px solid #3c3a37;
    background: rgba(36, 35, 34, 0.72);
    color: var(--W);
    font-size: 15px;
    line-height: 1;
    cursor: pointer;
    opacity: 0.35;
    transition: opacity 0.15s ease, border-color 0.15s ease;
  }
  .menu-toggle:hover,
  .menu-toggle.open {
    opacity: 1;
    border-color: var(--S);
  }
  .menu-backdrop {
    position: fixed;
    inset: 0;
    z-index: 15;
    background: rgba(14, 13, 12, 0.78);
    display: none;
    align-items: center;
    justify-content: center;
    padding: 16px;
  }
  .menu-backdrop.open {
    display: flex;
  }
  .menu-panel {
    width: 100%;
    max-width: 440px;
    background: #1d1c1b;
    border: 2px solid #3c3a37;
    border-radius: 8px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.7);
  }
  .menu-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-weight: bold;
    letter-spacing: 0.08em;
    font-size: 13px;
  }
  .menu-header span { color: var(--R); }
  .menu-section {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .menu-label {
    font-size: 10px;
    letter-spacing: 0.08em;
    color: #9e9990;
    text-transform: uppercase;
  }
  .pill-row {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    align-items: center;
  }
  button {
    font: inherit;
    font-size: 11px;
    padding: 5px 9px;
    border-radius: 5px;
    border: 1px solid #3c3a37;
    background: #242322;
    color: var(--W);
    cursor: pointer;
  }
  button:hover { border-color: var(--S); }
  button.active { background: var(--T); border-color: var(--T); color: #fff; }
  button.red-active { background: var(--R); border-color: var(--R); color: #fff; }
  .pad-badge {
    font-size: 11px;
    padding: 5px 9px;
    border-radius: 5px;
    border: 1px solid #3c3a37;
    background: #181716;
    color: #8f8a82;
  }
  .pad-badge.connected {
    background: var(--T);
    border-color: var(--T);
    color: #fff;
  }
  .controls-list {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 4px 10px;
    font-size: 11px;
    color: #b5b0a8;
    line-height: 1.5;
  }
  .controls-list strong {
    color: var(--S);
    font-weight: normal;
  }
</style>
</head>
<body>
<div id="gbShell" class="gb-shell">
  <div class="gb-screen-bezel">
    <div class="gb-bezel-top">
      <span class="gb-stripes"></span>
      <span class="gb-bezel-title">KNIT BOY · SWEATER EDITION</span>
      <span class="gb-stripes"></span>
    </div>
    <div class="gb-screen-row">
      <div class="gb-battery">
        <span class="gb-led"></span>
        <span>BAT</span>
      </div>
      <div id="screenWell" class="gb-screen-well">
        <canvas id="game" width="320" height="224" tabindex="0"></canvas>
      </div>
    </div>
  </div>

  <div class="gb-brand-bar">
    <span class="gb-brand-main">KNIT <em>QUEST</em></span>
    <span class="gb-brand-sub">5-COLOR KNIT SYSTEM</span>
  </div>

  <div class="gb-controls">
    <div class="gb-primary-row">
      <div id="gbDpad" class="gb-dpad" aria-label="D-Pad">
        <div class="gb-dpad-arm gb-dpad-h"></div>
        <div class="gb-dpad-arm gb-dpad-v"></div>
        <div id="gbDirUp" class="gb-dpad-dir gb-up">▲</div>
        <div id="gbDirDown" class="gb-dpad-dir gb-down">▼</div>
        <div id="gbDirLeft" class="gb-dpad-dir gb-left">◀</div>
        <div id="gbDirRight" class="gb-dpad-dir gb-right">▶</div>
        <div class="gb-dpad-pivot"></div>
      </div>

      <div id="gbABCluster" class="gb-ab-cluster" aria-label="B and A buttons">
        <div class="gb-ab-pill">
          <div class="gb-btn-slot">
            <div id="gbBtnB" class="gb-round-btn" role="button" aria-label="B Run and Throw"></div>
            <span class="gb-btn-cap">B<em>RUN</em></span>
          </div>
          <div class="gb-btn-slot">
            <div id="gbBtnA" class="gb-round-btn" role="button" aria-label="A Jump"></div>
            <span class="gb-btn-cap">A<em>JUMP</em></span>
          </div>
        </div>
      </div>
    </div>

    <div class="gb-meta-row">
      <div class="gb-pill-slot">
        <button id="gbBtnSelect" class="gb-rubber-btn" type="button" aria-label="Swap Hero"></button>
        <span class="gb-pill-label">SWAP</span>
      </div>
      <div class="gb-pill-slot">
        <button id="gbBtnStart" class="gb-rubber-btn" type="button" aria-label="Start or Pause"></button>
        <span class="gb-pill-label">START</span>
      </div>
    </div>

    <div class="gb-speaker" aria-hidden="true">
      <span></span><span></span><span></span><span></span><span></span><span></span>
    </div>
  </div>

  <button id="btnMenu" class="menu-toggle" title="Menu &amp; Level Select (Esc)" aria-label="Menu">☰</button>
</div>

<div id="menuBackdrop" class="menu-backdrop">
  <div class="menu-panel" role="dialog" aria-label="Game Menu">
    <div class="menu-header">
      <div>KNIT <span>QUEST</span> · MENU</div>
      <button id="btnResume" class="active">Resume</button>
    </div>

    <div class="menu-section">
      <div class="menu-label">World &amp; Level</div>
      <div class="pill-row">
        <button id="btnW0" class="world-btn">W1 Village</button>
        <button id="btnW1" class="world-btn">W2 Rooftops</button>
        <button id="btnW2" class="world-btn">W3 Cavern</button>
        <button id="btnW3" class="world-btn">W4 Spire</button>
      </div>
      <div class="pill-row">
        <button id="btnL0" class="lvl-btn">1</button>
        <button id="btnL1" class="lvl-btn">2</button>
        <button id="btnL2" class="lvl-btn">3</button>
        <button id="btnL3" class="lvl-btn">4</button>
        <button id="btnL4" class="lvl-btn">5</button>
      </div>
    </div>

    <div class="menu-section">
      <div class="menu-label">Options</div>
      <div class="pill-row">
        <button id="btnCharSwap" title="Swap Santa / Elf (Tab or C)">Hero: SANTA</button>
        <button id="btnMusic" class="active">Music: ON</button>
        <button id="btnRestart">Restart (R)</button>
        <button id="btnFullscreen">Fullscreen (F)</button>
        <button id="btnGameBoy" title="Toggle Game Boy mobile handheld shell">Game Boy: AUTO</button>
        <span id="padBadge" class="pad-badge" title="Connect any Xbox, PlayStation, Switch, or USB/Bluetooth gamepad">Pad: OFF</span>
      </div>
    </div>

    <div class="menu-section">
      <div class="menu-label">Controls</div>
      <div class="controls-list">
        <strong>Move / Climb</strong><span>Arrows / WASD · D-Pad / Stick</span>
        <strong>Jump</strong><span>Space / Z / Up · Gamepad A (Hold = Higher)</span>
        <strong>Sprint / Throw</strong><span>Shift / X · Gamepad X / B (Hold = Sprint, Tap = Throw)</span>
        <strong>Swap Hero</strong><span>Tab / C · Gamepad Y / LB / RB</span>
        <strong>Pause / Menu</strong><span>P / Esc · Gamepad Start</span>
      </div>
    </div>
  </div>
</div>

<script>
const PAL = __PALETTE_JSON__;
const TILES = __TILES_JSON__;
const CHAR_W = __CHAR_W__, CHAR_H = __CHAR_H__;
const TILE = 16;
const VIEW_W = 320, VIEW_H = 224;

const IMG_DATA = {
  santa: "data:image/png;base64,__B64_SANTA__",
  elf: "data:image/png;base64,__B64_ELF__",
  tileset: "data:image/png;base64,__B64_TILES__",
  enemies: "data:image/png;base64,__B64_ENEMIES__",
};

// Curated Best-of-40,000-Seeds 4 Worlds x 5 Levels Fixed Campaign
const CURATED_CAMPAIGN = __CURATED_CAMPAIGN_JSON__;

const IMG = {};
let loadedImages = 0;
for (const [key, src] of Object.entries(IMG_DATA)) {
  const im = new Image();
  im.onload = () => {
    IMG[key] = im;
    loadedImages++;
    if (loadedImages === 4) bootGame();
  };
  im.src = src;
}

// ============================================================================
// CRISP 1-BIT PIXEL BITMAP FONT (ZERO anti-aliasing blur!)
// ============================================================================
const PIXEL_FONT = {
  "A": ["01110","10001","11111","10001","10001"],
  "B": ["11110","10001","11110","10001","11110"],
  "C": ["01111","10000","10000","10000","01111"],
  "D": ["11110","10001","10001","10001","11110"],
  "E": ["11111","10000","11110","10000","11111"],
  "F": ["11111","10000","11110","10000","10000"],
  "G": ["01111","10000","10011","10001","01111"],
  "H": ["10001","10001","11111","10001","10001"],
  "I": ["111","010","010","010","111"],
  "J": ["00111","00010","00010","10010","01100"],
  "K": ["10001","10010","11100","10010","10001"],
  "L": ["10000","10000","10000","10000","11111"],
  "M": ["10001","11011","10101","10001","10001"],
  "N": ["10001","11001","10101","10011","10001"],
  "O": ["01110","10001","10001","10001","01110"],
  "P": ["11110","10001","11110","10000","10000"],
  "Q": ["01110","10001","10101","10010","01101"],
  "R": ["11110","10001","11110","10010","10001"],
  "S": ["01111","10000","01110","00001","11110"],
  "T": ["11111","00100","00100","00100","00100"],
  "U": ["10001","10001","10001","10001","01110"],
  "V": ["10001","10001","10001","01010","00100"],
  "W": ["10001","10001","10101","11011","10001"],
  "X": ["10001","01010","00100","01010","10001"],
  "Y": ["10001","01010","00100","00100","00100"],
  "Z": ["11111","00010","00100","01000","11111"],
  "0": ["01110","10011","10101","11001","01110"],
  "1": ["010","110","010","010","111"],
  "2": ["11110","00001","01110","10000","11111"],
  "3": ["11110","00001","01110","00001","11110"],
  "4": ["10010","10010","11111","00010","00010"],
  "5": ["11111","10000","11110","00001","11110"],
  "6": ["01110","10000","11110","10001","01110"],
  "7": ["11111","00010","00100","01000","01000"],
  "8": ["01110","10001","01110","10001","01110"],
  "9": ["01110","10001","01111","00001","01110"],
  " ": ["000","000","000","000","000"],
  ":": ["0","1","0","1","0"],
  ".": ["0","0","0","0","1"],
  ",": ["0","0","0","1","1"],
  "!": ["1","1","1","0","1"],
  "?": ["1110","0001","0110","0000","0100"],
  "/": ["001","001","010","100","100"],
  "-": ["000","000","111","000","000"],
  "=": ["000","111","000","111","000"],
  "+": ["000","010","111","010","000"],
  "&": ["0110","1010","0101","1010","0101"],
  "(": ["01","10","10","10","01"],
  ")": ["10","01","01","01","10"],
  "#": ["01010","11111","01010","11111","01010"],
};

function measurePixelText(text, scale = 1) {
  const s = String(text).toUpperCase();
  let w = 0;
  for (let i = 0; i < s.length; i++) {
    const g = PIXEL_FONT[s[i]] || PIXEL_FONT[" "];
    w += (g[0].length + 1) * scale;
  }
  return Math.max(0, w - scale);
}

function drawPixelText(ctx, text, x, y, color = PAL.W, scale = 1, align = "left", shadow = true) {
  const s = String(text).toUpperCase();
  const totalW = measurePixelText(s, scale);
  let cx = Math.round(x);
  const cy = Math.round(y);
  if (align === "center") cx = Math.round(x - totalW / 2);
  else if (align === "right") cx = Math.round(x - totalW);

  const renderPass = (ox, oy, col) => {
    ctx.fillStyle = col;
    let px = cx + ox;
    for (let i = 0; i < s.length; i++) {
      const g = PIXEL_FONT[s[i]] || PIXEL_FONT[" "];
      for (let r = 0; r < g.length; r++) {
        const row = g[r];
        for (let c = 0; c < row.length; c++) {
          if (row[c] === "1") ctx.fillRect(px + c * scale, cy + oy + r * scale, scale, scale);
        }
      }
      px += (g[0].length + 1) * scale;
    }
  };
  if (shadow) renderPass(scale, scale, PAL.K);
  renderPass(0, 0, color);
}

// ============================================================================
// 8-BIT NES CHIPTUNE AUDIO ENGINE
// ============================================================================
class ChiptuneAudio {
  constructor() {
    this.ctx = null;
    this.musicOn = true;
    this.sfxOn = true;
    this.step = 0;
    this.bgmTimer = 0;
    this.melody = [
      523.25, 0, 659.25, 783.99, 659.25, 0, 587.33, 523.25,
      440.00, 0, 523.25, 659.25, 587.33, 0, 0, 0,
      523.25, 0, 659.25, 783.99, 880.00, 0, 783.99, 659.25,
      587.33, 659.25, 523.25, 0, 523.25, 0, 0, 0,
    ];
    this.bass = [
      130.81, 0, 196.00, 0, 130.81, 0, 196.00, 0,
      174.61, 0, 220.00, 0, 196.00, 0, 146.83, 0,
      130.81, 0, 196.00, 0, 174.61, 0, 130.81, 0,
      196.00, 0, 146.83, 0, 130.81, 0, 196.00, 0,
    ];
  }
  unlock() {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC) this.ctx = new AC();
    }
    if (this.ctx && this.ctx.state === "suspended") this.ctx.resume();
  }
  tone(freq, dur, type = "square", vol = 0.08, slideTo = null, delay = 0) {
    if (!this.ctx || !this.sfxOn || freq <= 0) return;
    const now = this.ctx.currentTime + delay;
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    if (slideTo) osc.frequency.exponentialRampToValueAtTime(Math.max(30, slideTo), now + dur);
    g.gain.setValueAtTime(vol, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + dur);
    osc.connect(g);
    g.connect(this.ctx.destination);
    osc.start(now);
    osc.stop(now + dur + 0.01);
  }
  noise(dur, vol = 0.07) {
    if (!this.ctx || !this.sfxOn) return;
    const n = Math.floor(this.ctx.sampleRate * dur);
    const buf = this.ctx.createBuffer(1, n, this.ctx.sampleRate);
    const ch = buf.getChannelData(0);
    for (let i = 0; i < n; i++) ch[i] = (Math.random() * 2 - 1) * (1 - i / n);
    const src = this.ctx.createBufferSource();
    src.buffer = buf;
    const g = this.ctx.createGain();
    g.gain.value = vol;
    src.connect(g);
    g.connect(this.ctx.destination);
    src.start();
  }
  sfxJump() { this.tone(240, 0.12, "square", 0.065, 560); }
  sfxSpring() { this.tone(200, 0.20, "square", 0.075, 860); }
  sfxCoin() { this.tone(987.77, 0.06, "square", 0.065); this.tone(1318.51, 0.13, "square", 0.065, null, 0.055); }
  sfxCandy() { this.tone(523.25, 0.06, "square", 0.065); this.tone(659.25, 0.06, "square", 0.065, null, 0.055); this.tone(783.99, 0.13, "square", 0.065, null, 0.11); }
  sfxStar() { [523.25, 659.25, 783.99, 1046.5].forEach((f, i) => this.tone(f, 0.11, "square", 0.075, null, i * 0.065)); }
  sfxBump() { this.tone(160, 0.07, "triangle", 0.09, 90); }
  sfxBreak() { this.noise(0.13, 0.09); this.tone(180, 0.09, "square", 0.055, 70); }
  sfxThrow() { this.tone(520, 0.07, "triangle", 0.055, 260); }
  sfxStomp() { this.tone(320, 0.06, "square", 0.075, 120); this.tone(480, 0.08, "square", 0.065, 680, 0.045); }
  sfxHurt() { this.noise(0.16, 0.08); this.tone(260, 0.20, "sawtooth", 0.065, 85); }
  sfxSwap() { this.tone(440, 0.06, "triangle", 0.065, 660); }
  sfxCheckpoint() { [440, 554.37, 659.25, 880].forEach((f, i) => this.tone(f, 0.09, "triangle", 0.085, null, i * 0.055)); }
  sfxWin() { [523.25, 659.25, 783.99, 1046.5, 783.99, 1046.5].forEach((f, i) => this.tone(f, i === 5 ? 0.32 : 0.10, "square", 0.075, null, i * 0.095)); }

  updateMusic(dt, active) {
    if (!this.ctx || !this.musicOn || !active) return;
    this.bgmTimer -= dt;
    if (this.bgmTimer <= 0) {
      this.bgmTimer = 0.22;
      const m = this.melody[this.step % this.melody.length];
      const b = this.bass[this.step % this.bass.length];
      if (m > 0) this.tone(m, 0.15, "square", 0.024);
      if (b > 0) this.tone(b, 0.18, "triangle", 0.038);
      this.step++;
    }
  }
}

// ============================================================================
// MAIN GAME ENGINE — 4 Worlds x 5 Procedural Levels + Crisp 60Hz Physics
// ============================================================================
function bootGame() {
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  const audio = new ChiptuneAudio();

  const screenWell = document.getElementById("screenWell");
  let gbModePref = "auto"; // "auto" | "on" | "off"

  function isMobileAuto() {
    const coarse = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    const hasTouch = ("ontouchstart" in window) || (navigator.maxTouchPoints > 0);
    const narrow = window.innerWidth <= 600;
    const phoneTouch = (coarse || hasTouch) && Math.min(window.innerWidth, window.innerHeight) <= 820;
    return narrow || phoneTouch;
  }

  function applyShellMode() {
    const active = (gbModePref === "on") || (gbModePref === "auto" && isMobileAuto());
    document.body.classList.toggle("gb-active", active);
    const b = document.getElementById("btnGameBoy");
    if (b) {
      b.textContent = gbModePref === "auto" ? (active ? "Game Boy: AUTO (ON)" : "Game Boy: AUTO") : (active ? "Game Boy: ON" : "Game Boy: OFF");
      b.classList.toggle("active", active);
    }
    return active;
  }

  function resizeCanvas() {
    const gbOn = applyShellMode();
    if (gbOn) {
      canvas.style.width = "100%";
      canvas.style.height = "100%";
    } else {
      const scale = Math.min(window.innerWidth / VIEW_W, window.innerHeight / VIEW_H);
      canvas.style.width = Math.floor(VIEW_W * scale) + "px";
      canvas.style.height = Math.floor(VIEW_H * scale) + "px";
    }
  }
  window.addEventListener("resize", resizeCanvas);
  window.addEventListener("orientationchange", () => setTimeout(resizeCanvas, 80));
  resizeCanvas();

  // Input Manager — Keyboard + Full W3C HTML5 Gamepad API (OG Mario Mapping)
  // Strictly ignores OS key repeat & edge-triggers Gamepad buttons so holding Jump NEVER multijumps!
  const keys = {};
  const justPressed = {};
  window.addEventListener("keydown", (e) => {
    audio.unlock();
    const k = e.code;
    if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Space", "Tab"].includes(k)) {
      e.preventDefault();
    }
    if (e.repeat) return;
    if (!keys[k]) justPressed[k] = true;
    keys[k] = true;
  });
  window.addEventListener("keyup", (e) => { keys[e.code] = false; });
  window.addEventListener("blur", () => {
    for (const k in keys) keys[k] = false;
    for (const k in justPressed) delete justPressed[k];
  });

  // HTML5 Gamepad State (Standard Mapping: Xbox / PlayStation / Switch Pro / 8BitDo / USB)
  const PAD_DEADZONE = 0.35;
  const padHeld = { left: false, right: false, up: false, down: false, jump: false, sprint: false, throwBtn: false, swap: false, pause: false, restart: false };
  const padPrev = { ...padHeld };
  const padJust = { ...padHeld };
  let padConnected = false;
  let padName = "";

  function updatePadBadge() {
    const el = document.getElementById("padBadge");
    if (!el) return;
    el.textContent = padConnected ? "Pad: ON" : "Pad: OFF";
    el.classList.toggle("connected", padConnected);
    el.title = padConnected
      ? `Connected: ${padName || "Gamepad"} (D-Pad/Stick Move, A Jump, X/B Sprint & Throw, Y/LB Swap, Start Pause)`
      : "Connect any Xbox, PlayStation, Switch, or USB/Bluetooth gamepad";
  }

  window.addEventListener("gamepadconnected", (e) => {
    padConnected = true;
    padName = (e.gamepad && e.gamepad.id) ? e.gamepad.id : "Gamepad";
    updatePadBadge();
  });
  window.addEventListener("gamepaddisconnected", () => {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    const active = Array.from(pads).find(p => p && p.connected);
    padConnected = !!active;
    padName = active ? active.id : "";
    updatePadBadge();
  });

  function pollGamepad() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    let gp = null;
    for (let i = 0; i < pads.length; i++) {
      const p = pads[i];
      if (!p || !p.connected) continue;
      if (!gp) gp = p;
      // Prefer a pad with active input if multiple controllers are connected
      if (p.buttons && p.buttons.some(b => b && b.pressed)) { gp = p; break; }
    }

    const wasConnected = padConnected;
    padConnected = !!gp;
    if (gp && gp.id !== padName) padName = gp.id;
    if (padConnected !== wasConnected) updatePadBadge();

    const btn = (idx) => !!(gp && gp.buttons && gp.buttons[idx] && (gp.buttons[idx].pressed || gp.buttons[idx].value > 0.5));
    const ax = (idx) => (gp && gp.axes && typeof gp.axes[idx] === "number") ? gp.axes[idx] : 0;

    // Classic Mario controller layout:
    //   D-Pad / Left Stick = Move & Climb
    //   A / Cross (0) = Jump
    //   X / Square (2), B / Circle (1), LT/RT (6/7) = Hold Sprint, Tap X/B Throw
    //   Y / Triangle (3), LB (4), RB (5) = Swap Hero
    //   Start (9) = Start / Pause / Confirm | Select / Back (8) = Restart
    const next = {
      left: btn(14) || ax(0) < -PAD_DEADZONE,
      right: btn(15) || ax(0) > PAD_DEADZONE,
      up: btn(12) || ax(1) < -PAD_DEADZONE,
      down: btn(13) || ax(1) > PAD_DEADZONE,
      jump: btn(0),
      sprint: btn(2) || btn(1) || btn(6) || btn(7),
      throwBtn: btn(2) || btn(1),
      swap: btn(3) || btn(4) || btn(5),
      pause: btn(9),
      restart: btn(8),
    };

    let anyJust = false;
    for (const k in padHeld) {
      padJust[k] = next[k] && !padPrev[k];
      if (padJust[k]) anyJust = true;
      padHeld[k] = next[k];
      padPrev[k] = next[k];
    }
    if (anyJust) audio.unlock();
  }

  // Mobile Game Boy Virtual Multi-Touch Controls (with thumb-roll support & zero dropped taps!)
  const touchRaw = { left: false, right: false, up: false, down: false, jump: false, sprint: false, throwBtn: false, swap: false, pause: false };
  const touchHeld = { ...touchRaw };
  const touchPrev = { ...touchRaw };
  const touchJust = { ...touchRaw };
  const touchPendingJust = { ...touchRaw };

  function buzz(ms = 8) {
    if (navigator.vibrate) {
      try { navigator.vibrate(ms); } catch (_) {}
    }
  }

  function setTouchKey(k, val) {
    if (val && !touchRaw[k]) {
      touchPendingJust[k] = true;
      audio.unlock();
      if (k === "jump" || k === "throwBtn" || k === "swap" || k === "pause") buzz(8);
    }
    touchRaw[k] = val;
  }

  function syncTouchButtons() {
    for (const k in touchHeld) {
      touchJust[k] = touchPendingJust[k] || (touchRaw[k] && !touchPrev[k]);
      touchPendingJust[k] = false;
      touchHeld[k] = touchRaw[k];
      touchPrev[k] = touchRaw[k];
    }
  }

  // Wire Continuous Multi-Touch D-Pad (supports smooth left/right/up/down thumb sliding!)
  (function wireGameBoyControls() {
    const dpad = document.getElementById("gbDpad");
    const elUp = document.getElementById("gbDirUp");
    const elDown = document.getElementById("gbDirDown");
    const elLeft = document.getElementById("gbDirLeft");
    const elRight = document.getElementById("gbDirRight");
    const abCluster = document.getElementById("gbABCluster");
    const btnB = document.getElementById("gbBtnB");
    const btnA = document.getElementById("gbBtnA");
    const btnSel = document.getElementById("gbBtnSelect");
    const btnStart = document.getElementById("gbBtnStart");

    const setDpadDirs = (l, r, u, d) => {
      setTouchKey("left", l);
      setTouchKey("right", r);
      setTouchKey("up", u);
      setTouchKey("down", d);
      if (elLeft) elLeft.classList.toggle("pressed", l);
      if (elRight) elRight.classList.toggle("pressed", r);
      if (elUp) elUp.classList.toggle("pressed", u);
      if (elDown) elDown.classList.toggle("pressed", d);
    };

    const evalDpadPoint = (clientX, clientY) => {
      if (!dpad) return;
      const rect = dpad.getBoundingClientRect();
      const cx = rect.left + rect.width / 2;
      const cy = rect.top + rect.height / 2;
      const rad = Math.max(1, rect.width / 2);
      const dx = (clientX - cx) / rad;
      const dy = (clientY - cy) / rad;
      const dist = Math.hypot(dx, dy);
      if (dist < 0.22) { setDpadDirs(false, false, false, false); return; }
      setDpadDirs(dx < -0.26, dx > 0.26, dy < -0.34, dy > 0.34);
    };

    if (dpad) {
      let activeTouchId = null;
      let mouseDown = false;
      dpad.addEventListener("touchstart", (e) => {
        e.preventDefault();
        audio.unlock();
        if (activeTouchId === null && e.changedTouches.length > 0) {
          const t = e.changedTouches[0];
          activeTouchId = t.identifier;
          evalDpadPoint(t.clientX, t.clientY);
        }
      }, { passive: false });
      dpad.addEventListener("touchmove", (e) => {
        e.preventDefault();
        for (let i = 0; i < e.touches.length; i++) {
          if (e.touches[i].identifier === activeTouchId) {
            evalDpadPoint(e.touches[i].clientX, e.touches[i].clientY);
            break;
          }
        }
      }, { passive: false });
      const endDpadTouch = (e) => {
        e.preventDefault();
        let stillActive = false;
        for (let i = 0; i < e.touches.length; i++) {
          if (e.touches[i].identifier === activeTouchId) { stillActive = true; break; }
        }
        if (!stillActive) {
          activeTouchId = null;
          setDpadDirs(false, false, false, false);
        }
      };
      dpad.addEventListener("touchend", endDpadTouch, { passive: false });
      dpad.addEventListener("touchcancel", endDpadTouch, { passive: false });
      // Mouse fallback for desktop Game Boy preview!
      dpad.addEventListener("mousedown", (e) => { mouseDown = true; audio.unlock(); evalDpadPoint(e.clientX, e.clientY); });
      window.addEventListener("mousemove", (e) => { if (mouseDown) evalDpadPoint(e.clientX, e.clientY); });
      window.addEventListener("mouseup", () => { if (mouseDown) { mouseDown = false; setDpadDirs(false, false, false, false); } });
    }

    // Wire B & A Crimson Buttons with Authentic Nintendo Thumb-Roll Multi-Touch!
    const setABState = (bDown, aDown) => {
      setTouchKey("sprint", bDown);
      setTouchKey("throwBtn", bDown);
      setTouchKey("jump", aDown);
      if (btnB) btnB.classList.toggle("pressed", bDown);
      if (btnA) btnA.classList.toggle("pressed", aDown);
    };

    const evalABTouches = (touchList) => {
      if (!btnB || !btnA) return;
      const rB = btnB.getBoundingClientRect();
      const rA = btnA.getBoundingClientRect();
      const cxB = rB.left + rB.width / 2, cyB = rB.top + rB.height / 2, radB = rB.width * 0.72;
      const cxA = rA.left + rA.width / 2, cyA = rA.top + rA.height / 2, radA = rA.width * 0.72;
      let bDown = false, aDown = false;
      for (let i = 0; i < touchList.length; i++) {
        const t = touchList[i];
        if (Math.hypot(t.clientX - cxB, t.clientY - cyB) <= radB) bDown = true;
        if (Math.hypot(t.clientX - cxA, t.clientY - cyA) <= radA) aDown = true;
      }
      setABState(bDown, aDown);
    };

    if (abCluster) {
      const handleABTouch = (e) => {
        e.preventDefault();
        audio.unlock();
        evalABTouches(e.touches);
      };
      abCluster.addEventListener("touchstart", handleABTouch, { passive: false });
      abCluster.addEventListener("touchmove", handleABTouch, { passive: false });
      abCluster.addEventListener("touchend", handleABTouch, { passive: false });
      abCluster.addEventListener("touchcancel", handleABTouch, { passive: false });
      // Mouse fallback for desktop Game Boy preview!
      if (btnB) {
        btnB.addEventListener("mousedown", (e) => { e.preventDefault(); setABState(true, touchRaw.jump); });
        window.addEventListener("mouseup", () => { if (touchRaw.sprint) setABState(false, touchRaw.jump); });
      }
      if (btnA) {
        btnA.addEventListener("mousedown", (e) => { e.preventDefault(); setABState(touchRaw.sprint, true); });
        window.addEventListener("mouseup", () => { if (touchRaw.jump) setABState(touchRaw.sprint, false); });
      }
    }

    // Wire SWAP (Select) & START Rubber Pill Buttons
    const wirePill = (el, keyName) => {
      if (!el) return;
      const down = (e) => { e.preventDefault(); setTouchKey(keyName, true); el.classList.add("pressed"); };
      const up = (e) => { e.preventDefault(); setTouchKey(keyName, false); el.classList.remove("pressed"); };
      el.addEventListener("touchstart", down, { passive: false });
      el.addEventListener("touchend", up, { passive: false });
      el.addEventListener("touchcancel", up, { passive: false });
      el.addEventListener("mousedown", down);
      el.addEventListener("mouseup", up);
      el.addEventListener("mouseleave", () => { if (touchRaw[keyName]) { setTouchKey(keyName, false); el.classList.remove("pressed"); } });
    };
    wirePill(btnSel, "swap");
    wirePill(btnStart, "pause");
  })();

  const isLeft = () => keys["ArrowLeft"] || keys["KeyA"] || padHeld.left || touchHeld.left;
  const isRight = () => keys["ArrowRight"] || keys["KeyD"] || padHeld.right || touchHeld.right;
  const isUp = () => keys["ArrowUp"] || keys["KeyW"] || padHeld.up || touchHeld.up;
  const isDown = () => keys["ArrowDown"] || keys["KeyS"] || padHeld.down || touchHeld.down;
  const isSprintHeld = () => keys["ShiftLeft"] || keys["ShiftRight"] || keys["KeyX"] || keys["KeyJ"] || padHeld.sprint || touchHeld.sprint;
  const isThrowPressed = () => justPressed["KeyX"] || justPressed["KeyJ"] || padJust.throwBtn || touchJust.throwBtn;
  const isSwapPressed = () => justPressed["Tab"] || justPressed["KeyC"] || padJust.swap || touchJust.swap;
  const isConfirmPressed = () => justPressed["Enter"] || justPressed["Space"] || justPressed["KeyZ"] || padJust.jump || padJust.pause || touchJust.jump || touchJust.pause;

  // 4 Worlds x 5 Curated Best-of-Seeds Levels = Fixed 20-Level Campaign State
  let worldIdx = 0; // 0..3
  let levelIdx = 0; // 0..4
  let currentLevel = null;

  let mode = "title"; // title | playing | paused | stage_clear | game_complete
  let score = 0;
  let totalCoins = 0;
  let totalCandies = 0;
  let starsByLevel = Array(20).fill(0);
  let stageTimer = 0;
  let bannerTimer = 0;
  let bannerText = "";
  let bannerSub = "";
  let screenShake = 0;
  let hitstop = 0;
  let globalTime = 0;

  const bgSnow = Array.from({ length: 38 }, (_, i) => ({
    x: (i * 37) % VIEW_W,
    y: (i * 53) % VIEW_H,
    sp: 6 + (i % 3) * 5,
    size: i % 6 === 0 ? 2 : 1,
    color: i % 9 === 0 ? PAL.R : PAL.W,
  }));

  let mapW = 0, mapH = 14;
  let grid = [];
  let bumpOffsets = [];
  let iceState = [];
  let springState = [];
  let entities = {
    coins: [], candies: [], stars: [], sleighs: [], enemies: [], icicles: [],
    projectiles: [], particles: [], popups: [], checkpoints: [], decor: [], door: null,
  };

  let spawnX = 32, spawnY = 160;
  let stageStarsCollected = 0;
  let stageCoinsCollected = 0;

  const player = {
    hero: "santa",
    x: 32, y: 160,
    w: 10, h: 16,
    vx: 0, vy: 0,
    facing: 1,
    onGround: false,
    onWall: 0,
    onLadder: false,
    coyote: 0,
    jumpBuffer: 0,
    jumpReleased: true,
    hp: 3, maxHp: 3,
    shield: false,
    invuln: 0,
    actionTimer: 0,
    hurtTimer: 0,
    animRow: 0,
    animFrame: 0,
    animTimer: 0,
    ridingSleigh: null,
    dropThruTimer: 0,
  };

  let camX = 0;

  const SOLID_SET = new Set(["#", "P", "B", "C", "V", "?", "G", "R", "X", "E_USED", "U"]);
  const ONEWAY_SET = new Set(["-", "="]);
  const CLIMB_SET = new Set(["H", "|"]);
  const HAZARD_SET = new Set(["^"]);

  function tileAt(tx, ty) {
    if (tx < 0 || tx >= mapW) return "#";
    if (ty < 0 || ty >= mapH) return ".";
    return grid[ty][tx];
  }

  function isSolidAt(tx, ty) {
    const ch = tileAt(tx, ty);
    if (SOLID_SET.has(ch)) return true;
    if (ch === "I") {
      const st = iceState[ty]?.[tx];
      return !st || st.state !== 2;
    }
    return false;
  }

  function isLadderTopAt(tx, ty) {
    return tileAt(tx, ty) === "H" && tileAt(tx, ty - 1) !== "H";
  }

  function drawTile(name, px, py) {
    const t = TILES[name];
    if (!t) return;
    ctx.drawImage(IMG.tileset, t[0], t[1], TILE, TILE, Math.round(px), Math.round(py), TILE, TILE);
  }

  function resolveTileSprite(tx, ty, ch) {
    const same = (x, y, c) => tileAt(x, y) === c;
    if (ch === "#") {
      const u = same(tx, ty - 1, "#"), d = same(tx, ty + 1, "#");
      const l = same(tx - 1, ty, "#"), r = same(tx + 1, ty, "#");
      if (!u && !l) return "terrain_tl";
      if (!u && !r) return "terrain_tr";
      if (!u) return "terrain_top";
      if (!d && !l) return "terrain_bl";
      if (!d && !r) return "terrain_br";
      if (!d) return "terrain_bottom";
      if (!l) return "terrain_left";
      if (!r) return "terrain_right";
      return "terrain_center";
    }
    if (ch === "P") {
      const l = same(tx - 1, ty, "P"), r = same(tx + 1, ty, "P");
      if (!l && !r) return "plat_snow_single";
      if (!l) return "plat_snow_left";
      if (!r) return "plat_snow_right";
      return (tx % 2 === 0) ? "plat_snow_mid_a" : "plat_snow_mid_b";
    }
    if (ch === "-") {
      const l = same(tx - 1, ty, "-"), r = same(tx + 1, ty, "-");
      if (!l) return "oneway_left";
      if (!r) return "oneway_right";
      return "oneway_mid";
    }
    if (ch === "B") {
      const l = same(tx - 1, ty, "B"), r = same(tx + 1, ty, "B");
      if (!l) return "h_brick_left";
      if (!r) return "h_brick_right";
      return "h_brick_mid";
    }
    if (ch === "=") {
      const l = same(tx - 1, ty, "="), r = same(tx + 1, ty, "=");
      if (!l) return "h_candycane_left";
      if (!r) return "h_candycane_right";
      return "h_candycane_mid";
    }
    if (ch === "C") {
      const u = same(tx, ty - 1, "C"), d = same(tx, ty + 1, "C");
      if (!u) return "v_chimney_top";
      if (!d) return "v_chimney_base";
      return "v_chimney_mid";
    }
    if (ch === "V") {
      const u = same(tx, ty - 1, "V"), d = same(tx, ty + 1, "V");
      if (!u) return "v_teal_top";
      if (!d) return "v_teal_base";
      return "v_teal_mid";
    }
    if (ch === "|") return "v_candycane_pole";
    if (ch === "H") return same(tx, ty - 1, "H") ? "ladder_mid" : "ladder_top";
    if (ch === "?") return "block_mystery";
    if (ch === "G") return "block_gift_teal";
    if (ch === "R") return "block_gift_red";
    if (ch === "X") return "block_breakable";
    if (ch === "E_USED") return "block_empty";
    if (ch === "I") return "block_cracked_ice";
    if (ch === "U") return (springState[ty]?.[tx] > 0) ? "block_spring_bounce" : "block_spring_idle";
    if (ch === "^") return "spikes_up";
    if (ch === "v") return "spikes_down";
    return null;
  }

  function spawnParticles(x, y, color, count = 8, speed = 80) {
    for (let i = 0; i < count; i++) {
      const ang = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.5;
      const spd = speed * (0.4 + Math.random() * 0.7);
      entities.particles.push({
        x, y,
        vx: Math.cos(ang) * spd,
        vy: Math.sin(ang) * spd - 35,
        life: 0.30 + Math.random() * 0.22,
        color,
        size: Math.random() > 0.5 ? 2 : 1,
      });
    }
  }

  function addPopup(x, y, text, color = PAL.W) {
    entities.popups.push({ x, y, text, color, life: 0.85 });
  }

  function loadLevel(wIdx, lIdx, keepHero = true) {
    worldIdx = wIdx;
    levelIdx = lIdx;
    currentLevel = CURATED_CAMPAIGN[wIdx].levels[lIdx];
    mapH = currentLevel.rows.length;
    mapW = currentLevel.rows[0].length;
    grid = currentLevel.rows.map(r => r.split(""));
    bumpOffsets = Array.from({ length: mapH }, () => Array(mapW).fill(0));
    iceState = Array.from({ length: mapH }, () => Array.from({ length: mapW }, () => ({ state: 0, timer: 0 })));
    springState = Array.from({ length: mapH }, () => Array(mapW).fill(0));
    entities = {
      coins: [], candies: [], stars: [], sleighs: [], enemies: [], icicles: [],
      projectiles: [], particles: [], popups: [], checkpoints: [], decor: [], door: null,
    };
    stageStarsCollected = 0;
    stageCoinsCollected = 0;
    stageTimer = 0;

    // Slight enemy speed ramp across the 20 levels
    const enemySpeedMult = 1.0 + (wIdx * 5 + lIdx) * 0.025;

    for (let y = 0; y < mapH; y++) {
      for (let x = 0; x < mapW; x++) {
        const ch = grid[y][x];
        const px = x * TILE, py = y * TILE;
        if (ch === "S") {
          spawnX = px + 3; spawnY = py;
          grid[y][x] = ".";
        } else if (ch === "o") {
          entities.coins.push({ x: px, y: py, taken: false, phase: x * 0.5 });
          grid[y][x] = ".";
        } else if (ch === "c") {
          entities.candies.push({ x: px, y: py, taken: false, phase: x * 0.4 });
          grid[y][x] = ".";
        } else if (ch === "*") {
          entities.stars.push({ x: px, y: py, taken: false, phase: x * 0.7 });
          grid[y][x] = ".";
        } else if (ch === "M") {
          entities.sleighs.push({
            x: px, prevX: px, y: py, minX: px - 24, maxX: px + 56,
            w: 48, h: 10, vx: 34 + wIdx * 4,
          });
          grid[y][x] = ".";
        } else if (ch === "E") {
          entities.enemies.push({
            type: "golem", x: px + 2, y: py + 2, w: 12, h: 14,
            vx: -25 * enemySpeedMult, vy: 0, onGround: false, alive: true, squashTimer: 0, anim: 0,
          });
          grid[y][x] = ".";
        } else if (ch === "W") {
          entities.enemies.push({
            type: "hopper", x: px + 2, y: py + 2, w: 12, h: 14,
            vx: -21 * enemySpeedMult, vy: 0, onGround: false, alive: true, squashTimer: 0, hopTimer: 0.7, anim: 0,
          });
          grid[y][x] = ".";
        } else if (ch === "F") {
          entities.checkpoints.push({ x: px, y: py, active: false });
          grid[y][x] = ".";
        } else if (ch === "D") {
          entities.door = { x: px, y: py };
          grid[y][x] = ".";
        } else if (ch === "v") {
          entities.icicles.push({ x: px, y: py, homeX: px, homeY: py, vy: 0, state: "idle", timer: 0 });
          grid[y][x] = ".";
        } else if (ch === "t" || ch === "T" || ch === "L" || ch === ">") {
          entities.decor.push({ type: ch, x: px, y: py });
          grid[y][x] = ".";
        }
      }
    }

    if (!keepHero) player.hero = "santa";
    respawnPlayer(true);
    bannerText = `WORLD ${currentLevel.id}: ${currentLevel.worldName}`;
    bannerSub = currentLevel.subtitle;
    bannerTimer = 2.4;
    updateButtons();
  }

  function respawnPlayer(fullHeal = false) {
    player.x = spawnX;
    player.y = spawnY;
    player.vx = 0;
    player.vy = 0;
    player.onGround = false;
    player.onLadder = false;
    player.jumpBuffer = 0;
    player.hurtTimer = 0;
    player.invuln = 1.0;
    player.ridingSleigh = null;
    if (fullHeal) {
      player.hp = player.maxHp;
      player.shield = false;
    }
    for (const ic of entities.icicles) {
      ic.x = ic.homeX; ic.y = ic.homeY; ic.vy = 0; ic.state = "idle"; ic.timer = 0;
    }
    camX = Math.max(0, Math.min(mapW * TILE - VIEW_W, player.x - VIEW_W * 0.35));
  }

  function hurtPlayer(knockDir = 0) {
    if (player.invuln > 0 || mode !== "playing") return;
    if (player.shield) {
      player.shield = false;
      player.invuln = 1.2;
      player.vy = -140;
      screenShake = 0.12;
      audio.sfxSwap();
      spawnParticles(player.x + 5, player.y + 8, PAL.T, 12, 95);
      addPopup(player.x + 5, player.y - 6, "SHIELD SAVED!", PAL.T);
      return;
    }
    player.hp--;
    player.invuln = 1.4;
    player.hurtTimer = 0.25;
    player.onLadder = false;
    player.vy = -165;
    player.vx = (knockDir !== 0 ? knockDir : -player.facing) * 85;
    screenShake = 0.20;
    hitstop = 0.045;
    audio.sfxHurt();
    spawnParticles(player.x + 5, player.y + 8, PAL.R, 10, 90);
    if (player.hp <= 0) {
      addPopup(player.x + 5, player.y - 6, "OUCH!", PAL.R);
      respawnPlayer(true);
    }
  }

  function bumpBlock(tx, ty, fromSanta) {
    const ch = tileAt(tx, ty);
    if (ch !== "?" && ch !== "G" && ch !== "R" && ch !== "X") return;
    bumpOffsets[ty][tx] = -5;
    const cx = tx * TILE + 8, cy = ty * TILE;

    if (ch === "?") {
      grid[ty][tx] = "E_USED";
      score += 100; totalCoins++; stageCoinsCollected++;
      audio.sfxCoin();
      spawnParticles(cx, cy - 4, PAL.R, 8, 70);
      addPopup(cx, cy - 8, "+100", PAL.S);
    } else if (ch === "G") {
      grid[ty][tx] = "E_USED";
      entities.candies.push({ x: tx * TILE, y: (ty - 1) * TILE, taken: false, phase: 0, isGift: true });
      audio.sfxCandy();
      spawnParticles(cx, cy - 4, PAL.T, 10, 80);
      addPopup(cx, cy - 8, "GIFT!", PAL.T);
    } else if (ch === "R") {
      grid[ty][tx] = "E_USED";
      score += 300; totalCoins += 3; stageCoinsCollected += 3;
      audio.sfxStar();
      spawnParticles(cx, cy - 4, PAL.R, 12, 95);
      addPopup(cx, cy - 8, "3 COINS!", PAL.R);
    } else if (ch === "X") {
      if (fromSanta) {
        grid[ty][tx] = ".";
        score += 50;
        screenShake = 0.08;
        audio.sfxBreak();
        spawnParticles(cx, cy + 8, PAL.R, 10, 110);
        spawnParticles(cx, cy + 8, PAL.W, 6, 85);
      } else {
        audio.sfxBump();
        spawnParticles(cx, cy + 8, PAL.W, 4, 45);
        addPopup(cx, cy - 6, "SANTA BREAKS!", PAL.S);
      }
    }
  }

  function swapHero() {
    player.hero = (player.hero === "santa") ? "elf" : "santa";
    audio.sfxSwap();
    spawnParticles(player.x + 5, player.y + 8, player.hero === "elf" ? PAL.T : PAL.R, 10, 75);
    addPopup(player.x + 5, player.y - 6, player.hero.toUpperCase() + "!", player.hero === "elf" ? PAL.T : PAL.R);
    updateButtons();
  }

  function throwProjectile() {
    if (player.actionTimer > 0) return;
    player.actionTimer = 0.22;
    audio.sfxThrow();
    const isElf = player.hero === "elf";
    entities.projectiles.push({
      x: player.x + (player.facing > 0 ? 10 : -4),
      y: player.y + 5,
      vx: player.facing * (isElf ? 200 : 165),
      vy: isElf ? -20 : -45,
      kind: isElf ? "cane" : "snowball",
      life: 1.1,
      bounces: isElf ? 0 : 1,
    });
  }

  function overlapsSolid(x, y, w, h) {
    const x0 = Math.floor((x + 0.001) / TILE);
    const x1 = Math.floor((x + w - 0.001) / TILE);
    const y0 = Math.floor((y + 0.001) / TILE);
    const y1 = Math.floor((y + h - 0.001) / TILE);
    for (let ty = y0; ty <= y1; ty++) {
      for (let tx = x0; tx <= x1; tx++) {
        if (isSolidAt(tx, ty)) return true;
      }
    }
    return false;
  }

  function moveAndCollidePlayer(dt, isJumpHeldNow) {
    // HORIZONTAL
    player.x += player.vx * dt;
    player.onWall = 0;

    const topT = Math.floor((player.y + 0.5) / TILE);
    const botT = Math.floor((player.y + player.h - 0.5) / TILE);

    if (player.vx > 0) {
      const rightT = Math.floor((player.x + player.w - 0.001) / TILE);
      for (let ty = topT; ty <= botT; ty++) {
        if (isSolidAt(rightT, ty)) {
          player.x = rightT * TILE - player.w;
          player.vx = 0;
          break;
        }
      }
    } else if (player.vx < 0) {
      const leftT = Math.floor((player.x + 0.001) / TILE);
      for (let ty = topT; ty <= botT; ty++) {
        if (isSolidAt(leftT, ty)) {
          player.x = (leftT + 1) * TILE;
          player.vx = 0;
          break;
        }
      }
    }

    if (player.x < 2) { player.x = 2; player.vx = 0; }
    if (player.x + player.w > mapW * TILE - 2) { player.x = mapW * TILE - 2 - player.w; player.vx = 0; }

    // VERTICAL
    const prevBottom = player.y + player.h;
    player.y += player.vy * dt;
    player.onGround = false;
    player.ridingSleigh = null;

    const leftT = Math.floor((player.x + 0.5) / TILE);
    const rightT = Math.floor((player.x + player.w - 0.5) / TILE);

    if (player.vy >= 0) {
      const footT = Math.floor((player.y + player.h - 0.001) / TILE);
      for (let tx = leftT; tx <= rightT; tx++) {
        const ch = tileAt(tx, footT);
        const solid = isSolidAt(tx, footT);
        const oneway = (ONEWAY_SET.has(ch) || isLadderTopAt(tx, footT)) && prevBottom <= footT * TILE + 3.5 && player.dropThruTimer <= 0 && !isDown();
        if (solid || oneway) {
          player.y = footT * TILE - player.h;
          player.vy = 0;
          player.onGround = true;
          if (ch === "I" && iceState[footT][tx].state === 0) {
            iceState[footT][tx] = { state: 1, timer: 0.52 };
            spawnParticles(tx * TILE + 8, footT * TILE + 4, PAL.W, 4, 35);
          }
          if (ch === "U") {
            player.vy = isJumpHeldNow ? -325 : -270;
            player.onGround = false;
            springState[footT][tx] = 0.28;
            audio.sfxSpring();
            spawnParticles(tx * TILE + 8, footT * TILE + 2, PAL.W, 8, 90);
          }
          break;
        }
      }
      if (!player.onGround && player.dropThruTimer <= 0) {
        for (const s of entities.sleighs) {
          if (
            player.x + player.w > s.x + 2 &&
            player.x < s.x + s.w - 2 &&
            prevBottom <= s.y + 5 &&
            player.y + player.h >= s.y
          ) {
            player.y = s.y - player.h;
            player.vy = 0;
            player.onGround = true;
            player.ridingSleigh = s;
            break;
          }
        }
      }
    } else if (player.vy < 0) {
      const headT = Math.floor((player.y + 0.001) / TILE);
      let hitTX = -1;
      for (let tx = leftT; tx <= rightT; tx++) {
        if (isSolidAt(tx, headT)) { hitTX = tx; break; }
      }
      if (hitTX !== -1) {
        const chHit = tileAt(hitTX, headT);
        const interactive = (chHit === "?" || chHit === "G" || chHit === "R" || chHit === "X");
        let nudged = false;
        if (!interactive) {
          for (let d = 1; d <= 4; d++) {
            if (!overlapsSolid(player.x - d, player.y, player.w, player.h)) { player.x -= d; nudged = true; break; }
            if (!overlapsSolid(player.x + d, player.y, player.w, player.h)) { player.x += d; nudged = true; break; }
          }
        }
        if (!nudged) {
          player.y = (headT + 1) * TILE;
          player.vy = 0;
          const centerTX = Math.floor((player.x + player.w / 2) / TILE);
          const bumpTX = isSolidAt(centerTX, headT) ? centerTX : hitTX;
          bumpBlock(bumpTX, headT, player.hero === "santa");
        }
      }
    }
  }

  function advanceNextLevel() {
    if (levelIdx + 1 < 5) {
      loadLevel(worldIdx, levelIdx + 1, true);
      mode = "playing";
    } else if (worldIdx + 1 < 4) {
      loadLevel(worldIdx + 1, 0, true);
      mode = "playing";
    } else {
      mode = "game_complete";
    }
  }

  function update(dt) {
    pollGamepad();
    syncTouchButtons();
    globalTime += dt;
    for (const f of bgSnow) {
      f.y = (f.y + f.sp * dt) % VIEW_H;
      f.x = (f.x - f.sp * 0.22 * dt + VIEW_W) % VIEW_W;
    }

    if (justPressed["KeyM"]) toggleMusic();
    if (justPressed["KeyF"]) toggleFullscreen();
    if ((justPressed["KeyR"] || padJust.restart) && mode !== "title") {
      setMenuOpen(false);
      loadLevel(worldIdx, levelIdx, true);
      mode = "playing";
    }
    if (justPressed["Escape"]) {
      setMenuOpen(!menuOpen);
    } else if (justPressed["KeyP"] || padJust.pause || touchJust.pause) {
      if (menuOpen) setMenuOpen(false);
      else if (mode === "playing") mode = "paused";
      else if (mode === "paused") mode = "playing";
    }
    if (menuOpen) { clearJustPressed(); return; }

    if (mode === "title") {
      if (isSwapPressed()) swapHero();
      if (isConfirmPressed()) {
        audio.unlock();
        audio.sfxCoin();
        score = 0; totalCoins = 0; totalCandies = 0; starsByLevel = Array(20).fill(0);
        loadLevel(0, 0, true);
        mode = "playing";
      }
      clearJustPressed();
      return;
    }

    if (mode === "stage_clear") {
      player.animTimer += dt;
      if (isConfirmPressed()) {
        advanceNextLevel();
      }
      clearJustPressed();
      return;
    }

    if (mode === "game_complete") {
      player.animTimer += dt;
      if (isConfirmPressed()) {
        mode = "title";
      }
      clearJustPressed();
      return;
    }

    if (mode !== "playing") { clearJustPressed(); return; }

    audio.updateMusic(dt, true);

    if (hitstop > 0) { hitstop -= dt; clearJustPressed(); return; }
    if (screenShake > 0) screenShake = Math.max(0, screenShake - dt);
    if (bannerTimer > 0) bannerTimer = Math.max(0, bannerTimer - dt);
    if (player.dropThruTimer > 0) player.dropThruTimer = Math.max(0, player.dropThruTimer - dt);
    stageTimer += dt;

    if (isSwapPressed()) swapHero();
    if (isThrowPressed()) throwProjectile();

    for (let y = 0; y < mapH; y++) {
      for (let x = 0; x < mapW; x++) {
        if (bumpOffsets[y][x] < 0) bumpOffsets[y][x] = Math.min(0, bumpOffsets[y][x] + 36 * dt);
        if (springState[y][x] > 0) springState[y][x] = Math.max(0, springState[y][x] - dt);
        const ice = iceState[y][x];
        if (ice.state === 1) {
          ice.timer -= dt;
          if (ice.timer <= 0) {
            ice.state = 2; ice.timer = 3.5;
            audio.sfxBreak();
            spawnParticles(x * TILE + 8, y * TILE + 8, PAL.T, 7, 70);
            spawnParticles(x * TILE + 8, y * TILE + 8, PAL.W, 5, 65);
          }
        } else if (ice.state === 2) {
          ice.timer -= dt;
          if (ice.timer <= 0) {
            ice.state = 0;
            spawnParticles(x * TILE + 8, y * TILE + 8, PAL.W, 5, 40);
          }
        }
      }
    }

    for (const s of entities.sleighs) {
      s.prevX = s.x;
      s.x += s.vx * dt;
      if (s.x < s.minX) { s.x = s.minX; s.vx = Math.abs(s.vx); }
      if (s.x > s.maxX) { s.x = s.maxX; s.vx = -Math.abs(s.vx); }
      if (player.ridingSleigh === s) player.x += (s.x - s.prevX);
    }

    if (player.invuln > 0) player.invuln = Math.max(0, player.invuln - dt);
    if (player.actionTimer > 0) player.actionTimer = Math.max(0, player.actionTimer - dt);
    if (player.hurtTimer > 0) player.hurtTimer = Math.max(0, player.hurtTimer - dt);

    const centerTX = Math.floor((player.x + player.w / 2) / TILE);
    const midTY = Math.floor((player.y + player.h / 2) / TILE);
    const footTY = Math.floor((player.y + player.h + 1) / TILE);
    const onClimbMid = CLIMB_SET.has(tileAt(centerTX, midTY));
    const onClimbFoot = CLIMB_SET.has(tileAt(centerTX, footTY));
    const onPoleCap = ONEWAY_SET.has(tileAt(centerTX, footTY)) && CLIMB_SET.has(tileAt(centerTX, footTY + 1));
    const onClimbTile = onClimbMid || onClimbFoot;

    // Clean OG Mario Jump & Ladder Separation:
    // - Space / Z / Gamepad A / Game Boy A ALWAYS jump (never hijack into a ladder!)
    // - Up / W / D-Pad Up climbs when overlapping a ladder/pole while grounded or descending;
    //   Keyboard Up/W also jumps when not on a ladder (Gamepad & Game Boy use A so D-Pad Up stays pure climb!)
    const jumpHeld = keys["Space"] || keys["KeyZ"] || padHeld.jump || touchHeld.jump || (!onClimbTile && !player.onLadder && (keys["ArrowUp"] || keys["KeyW"]));
    if (!jumpHeld) player.jumpReleased = true;
    const rawJumpPress = justPressed["Space"] || justPressed["KeyZ"] || padJust.jump || touchJust.jump || (!onClimbTile && (justPressed["ArrowUp"] || justPressed["KeyW"]));
    const jumpPressed = rawJumpPress && player.jumpReleased;

    const wantClimbUp = isUp() && onClimbMid && !keys["Space"] && !keys["KeyZ"] && !padHeld.jump && !touchHeld.jump && (player.onGround || player.vy >= 0);
    const wantClimbDown = isDown() && (onClimbFoot || onPoleCap) && player.onGround;
    if (!player.onLadder && (wantClimbUp || wantClimbDown)) {
      player.onLadder = true;
      player.vx = 0; player.vy = 0;
      if (wantClimbDown && onPoleCap) player.y += 4;
    }
    if (player.onLadder && !onClimbTile && !onPoleCap) player.onLadder = false;

    // =========================================================================
    // AUTHENTIC OG MARIO (SMB1 / SMB3 / SMW) PHYSICS CONSTANTS
    //   - Walk speed (~96 px/s) for pinpoint landings; Hold Shift/X to Sprint (~148 px/s)!
    //   - True Mario momentum & skid turnaround on ground; zero artificial air-brake!
    //   - Pure 2-gravity Mario jump parabola:
    //       * Rising + holding Jump: constant floaty 450 px/s^2 (ZERO weird apex kink!)
    //       * Released early: 1350 px/s^2 for crisp short-hops
    //       * Descending: 960 px/s^2 capped at 240 px/s
    //   - Momentum jump boost: sprinting jumps ~0.5 tiles higher (classic SMB1/SMW!)
    // =========================================================================
    const isElf = player.hero === "elf";
    const sprinting = isSprintHeld();
    const walkMax = isElf ? 106 : 96;
    const runMax = isElf ? 158 : 146;
    const maxSpeed = sprinting ? runMax : walkMax;

    const groundAccel = sprinting ? 430 : 340;
    const groundSkid = 760;    // Crisp classic Mario turnaround brake!
    const groundFric = 380;    // Smooth gentle stop (not icy, not brick-wall!)
    const airAccelFwd = 290;   // Smooth forward control in air
    const airAccelBack = 360;  // Responsive mid-air feathering to nail landings!

    // Jump velocity scales cleanly with horizontal speed (OG SMB1/SMW behavior!)
    const speedRatio = Math.min(1, Math.abs(player.vx) / runMax);
    const baseJump = isElf ? -252 : -242;     // Standing: 4.06 tiles (Santa), 4.41 tiles (Elf)
    const runBoost = isElf ? -16 : -16;       // Sprinting: +0.55 tiles bonus height!
    const jumpVel = baseJump + runBoost * (speedRatio > 0.65 ? (speedRatio - 0.65) / 0.35 : 0);

    if (jumpPressed) player.jumpBuffer = 0.11;
    else player.jumpBuffer = Math.max(0, player.jumpBuffer - dt);

    if (player.onGround && isDown() && (justPressed["Space"] || justPressed["KeyZ"] || padJust.jump || touchJust.jump) && player.jumpReleased) {
      const footT = Math.floor((player.y + player.h + 1) / TILE);
      const chFoot = tileAt(centerTX, footT);
      if (ONEWAY_SET.has(chFoot) || player.ridingSleigh) {
        player.dropThruTimer = 0.18;
        player.y += 2;
        player.onGround = false;
        player.jumpBuffer = 0;
        player.jumpReleased = false;
      }
    }

    if (player.onLadder) {
      const climbSpeed = 76;
      const targetX = centerTX * TILE + (TILE - player.w) / 2;
      player.x += (targetX - player.x) * Math.min(1, dt * 14);
      player.vy = isUp() ? -climbSpeed : isDown() ? climbSpeed : 0;
      player.vx = isLeft() ? -52 : isRight() ? 52 : 0;
      if ((justPressed["Space"] || justPressed["KeyZ"] || padJust.jump || touchJust.jump) && player.jumpReleased) {
        player.onLadder = false;
        player.vy = baseJump * 0.94;
        if (isLeft()) { player.vx = -walkMax * 0.8; player.facing = -1; }
        else if (isRight()) { player.vx = walkMax * 0.8; player.facing = 1; }
        player.jumpBuffer = 0;
        player.jumpReleased = false;
        audio.sfxJump();
      }
      moveAndCollidePlayer(dt, jumpHeld);
    } else {
      if (player.hurtTimer <= 0) {
        let moveDir = 0;
        if (isLeft()) moveDir -= 1;
        if (isRight()) moveDir += 1;

        if (player.onGround) {
          if (moveDir !== 0) {
            player.facing = moveDir;
            const skidding = (player.vx * moveDir < -18);
            const acc = skidding ? groundSkid : groundAccel;
            player.vx += moveDir * acc * dt;
            if (skidding && Math.random() < 0.35) spawnParticles(player.x + 5, player.y + player.h, PAL.W, 1, 22);
            // Smoothly ease down if player lets go of Sprint while moving fast
            if (Math.abs(player.vx) > maxSpeed) {
              const over = Math.abs(player.vx) - maxSpeed;
              player.vx = Math.sign(player.vx) * (maxSpeed + Math.max(0, over - groundFric * dt));
            }
          } else {
            if (Math.abs(player.vx) <= groundFric * dt) player.vx = 0;
            else player.vx -= Math.sign(player.vx) * groundFric * dt;
          }
        } else {
          // Authentic Mario Air Physics: preserve momentum on release, feather cleanly on reverse!
          if (moveDir !== 0) {
            const opposing = (player.vx * moveDir < 0);
            const airAcc = opposing ? airAccelBack : airAccelFwd;
            player.vx += moveDir * airAcc * dt;
            // Don't exceed max speed (unless already launched faster from sprint)
            const airCap = Math.max(maxSpeed, Math.min(runMax, Math.abs(player.vx)));
            if (Math.abs(player.vx) > airCap) player.vx = Math.sign(player.vx) * airCap;
          }
          // Notice: ZERO forced air friction when no arrow key is pressed (true OG Mario!)
        }
      }

      if (player.onGround) player.coyote = 0.095;
      else player.coyote = Math.max(0, player.coyote - dt);

      // Single crisp OG Mario jump (holding jump NEVER multijumps!)
      if (player.jumpBuffer > 0 && player.jumpReleased && player.coyote > 0) {
        player.vy = jumpVel;
        player.onGround = false;
        player.coyote = 0;
        player.jumpBuffer = 0;
        player.jumpReleased = false;
        audio.sfxJump();
        spawnParticles(player.x + 5, player.y + player.h, PAL.W, 4, 38);
      }

      // Authentic OG SMB1 / SMW Pure 2-Gravity Parabola (ZERO apex kink!)
      let grav;
      if (player.vy < 0 && jumpHeld) {
        grav = 450;   // Constant smooth floaty rise while holding Jump!
      } else if (player.vy < 0 && !jumpHeld) {
        grav = 1350;  // Crisp short-hop cut when released early!
      } else {
        grav = 960;   // Confident, clean Mario descent!
      }
      player.vy += grav * dt;
      if (player.vy > 240) player.vy = 240;

      moveAndCollidePlayer(dt, jumpHeld);
    }

    const hL = Math.floor((player.x + 2.5) / TILE), hR = Math.floor((player.x + player.w - 2.5) / TILE);
    const hT = Math.floor((player.y + 3.5) / TILE), hB = Math.floor((player.y + player.h - 2) / TILE);
    for (let ty = hT; ty <= hB; ty++) {
      for (let tx = hL; tx <= hR; tx++) {
        if (HAZARD_SET.has(tileAt(tx, ty))) { hurtPlayer(0); break; }
      }
    }

    if (player.y > mapH * TILE + 24) {
      hurtPlayer(0);
      if (player.hp > 0) respawnPlayer(false);
    }

    const pxC = player.x + player.w / 2, pyC = player.y + player.h / 2;

    // Active Falling Ceiling Icicles (tremble on approach, drop cleanly, shatter on impact!)
    for (const ic of entities.icicles) {
      if (ic.state === "idle") {
        if (Math.abs(pxC - (ic.x + 8)) < 36 && player.y > ic.y - 4) {
          ic.state = "shake";
          ic.timer = 0.42;
          spawnParticles(ic.x + 8, ic.y + 10, PAL.W, 3, 25);
        }
      } else if (ic.state === "shake") {
        ic.timer -= dt;
        if (Math.random() < 0.25) spawnParticles(ic.x + 8, ic.y + 12, PAL.W, 1, 18);
        if (ic.timer <= 0) {
          ic.state = "fall";
          ic.vy = 25;
        }
      } else if (ic.state === "fall") {
        ic.vy = Math.min(205, ic.vy + 520 * dt);
        ic.y += ic.vy * dt;
        if (Math.abs(pxC - (ic.x + 8)) < 9 && Math.abs(pyC - (ic.y + 8)) < 11) {
          hurtPlayer(pxC < ic.x + 8 ? -1 : 1);
          ic.state = "broken";
          ic.timer = 5.5;
          spawnParticles(ic.x + 8, ic.y + 8, PAL.W, 7, 75);
          spawnParticles(ic.x + 8, ic.y + 8, PAL.T, 5, 65);
          continue;
        }
        const itx = Math.floor((ic.x + 8) / TILE);
        const ity = Math.floor((ic.y + 13) / TILE);
        if (isSolidAt(itx, ity) || ic.y > mapH * TILE) {
          ic.state = "broken";
          ic.timer = 5.5;
          audio.sfxBreak();
          spawnParticles(ic.x + 8, ic.y + 10, PAL.W, 6, 70);
          spawnParticles(ic.x + 8, ic.y + 10, PAL.T, 5, 60);
        }
      } else if (ic.state === "broken") {
        ic.timer -= dt;
        if (ic.timer <= 0 && Math.abs(pxC - (ic.homeX + 8)) > 48) {
          ic.x = ic.homeX; ic.y = ic.homeY; ic.vy = 0; ic.state = "idle";
          spawnParticles(ic.x + 8, ic.y + 8, PAL.W, 4, 30);
        }
      }
    }
    for (const c of entities.coins) {
      if (!c.taken && Math.abs(pxC - (c.x + 8)) < 11 && Math.abs(pyC - (c.y + 8)) < 12) {
        c.taken = true;
        score += 100; totalCoins++; stageCoinsCollected++;
        audio.sfxCoin();
        spawnParticles(c.x + 8, c.y + 8, PAL.R, 6, 65);
        addPopup(c.x + 8, c.y, "+100", PAL.S);
      }
    }
    for (const c of entities.candies) {
      if (!c.taken && Math.abs(pxC - (c.x + 8)) < 12 && Math.abs(pyC - (c.y + 8)) < 12) {
        c.taken = true;
        totalCandies++;
        if (player.hp < player.maxHp) {
          player.hp++;
          addPopup(c.x + 8, c.y, "+1 HEART", PAL.R);
        } else if (!player.shield) {
          player.shield = true;
          addPopup(c.x + 8, c.y, "FROST SHIELD!", PAL.T);
        } else {
          score += 250;
          addPopup(c.x + 8, c.y, "+250", PAL.W);
        }
        audio.sfxCandy();
        spawnParticles(c.x + 8, c.y + 8, PAL.T, 8, 75);
      }
    }
    for (const s of entities.stars) {
      if (!s.taken && Math.abs(pxC - (s.x + 8)) < 12 && Math.abs(pyC - (s.y + 8)) < 13) {
        s.taken = true;
        stageStarsCollected++;
        const flatIdx = worldIdx * 5 + levelIdx;
        starsByLevel[flatIdx] = Math.max(starsByLevel[flatIdx], stageStarsCollected);
        score += 500;
        audio.sfxStar();
        spawnParticles(s.x + 8, s.y + 8, PAL.R, 12, 95);
        spawnParticles(s.x + 8, s.y + 8, PAL.W, 8, 80);
        addPopup(s.x + 8, s.y - 4, "STAR +500", PAL.R);
      }
    }

    for (const cp of entities.checkpoints) {
      if (!cp.active && Math.abs(pxC - (cp.x + 8)) < 14 && Math.abs(pyC - (cp.y + 8)) < 16) {
        cp.active = true;
        spawnX = cp.x + 3;
        spawnY = cp.y - 2;
        audio.sfxCheckpoint();
        spawnParticles(cp.x + 8, cp.y + 4, PAL.W, 12, 90);
        spawnParticles(cp.x + 8, cp.y + 4, PAL.R, 8, 75);
        addPopup(cp.x + 8, cp.y - 8, "CHECKPOINT!", PAL.W);
      }
    }

    for (let i = entities.projectiles.length - 1; i >= 0; i--) {
      const p = entities.projectiles[i];
      p.life -= dt;
      p.vy += (p.kind === "snowball" ? 420 : 100) * dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;

      const tx = Math.floor((p.x + 3) / TILE), ty = Math.floor((p.y + 3) / TILE);
      if (isSolidAt(tx, ty)) {
        const ch = tileAt(tx, ty);
        if (ch === "?" || ch === "G" || ch === "R") bumpBlock(tx, ty, p.kind === "snowball");
        if (p.bounces > 0 && p.vy > 0) {
          p.vy = -125; p.bounces--;
          spawnParticles(p.x, p.y, PAL.W, 3, 40);
        } else {
          spawnParticles(p.x, p.y, p.kind === "snowball" ? PAL.W : PAL.R, 5, 55);
          entities.projectiles.splice(i, 1);
          continue;
        }
      }
      let hit = false;
      for (const e of entities.enemies) {
        if (!e.alive) continue;
        if (p.x + 6 > e.x && p.x < e.x + e.w && p.y + 6 > e.y && p.y < e.y + e.h) {
          e.alive = false; e.squashTimer = 0.45;
          score += 200;
          audio.sfxStomp();
          spawnParticles(e.x + 6, e.y + 6, PAL.T, 8, 85);
          addPopup(e.x + 6, e.y - 4, "+200", PAL.W);
          hit = true;
          break;
        }
      }
      if (hit || p.life <= 0) entities.projectiles.splice(i, 1);
    }

    for (const e of entities.enemies) {
      if (!e.alive) {
        if (e.squashTimer > 0) e.squashTimer -= dt;
        continue;
      }
      e.anim += dt * 5;
      e.vy = Math.min(300, e.vy + 760 * dt);

      if (e.type === "hopper" && e.onGround) {
        e.hopTimer -= dt;
        if (e.hopTimer <= 0) {
          e.vy = -215;
          e.onGround = false;
          e.hopTimer = 1.15;
        }
      }

      const nextX = e.x + e.vx * dt;
      const sideTX = Math.floor((e.vx > 0 ? nextX + e.w : nextX) / TILE);
      const bodyTY = Math.floor((e.y + e.h / 2) / TILE);
      const aheadFloorTY = Math.floor((e.y + e.h + 2) / TILE);
      if (
        isSolidAt(sideTX, bodyTY) ||
        (e.onGround && !isSolidAt(sideTX, aheadFloorTY) && !ONEWAY_SET.has(tileAt(sideTX, aheadFloorTY)))
      ) {
        e.vx = -e.vx;
      } else {
        e.x = nextX;
      }

      e.y += e.vy * dt;
      e.onGround = false;
      const footT = Math.floor((e.y + e.h) / TILE);
      const lT = Math.floor((e.x + 1) / TILE), rT = Math.floor((e.x + e.w - 1) / TILE);
      if (e.vy >= 0 && (isSolidAt(lT, footT) || isSolidAt(rT, footT) || ONEWAY_SET.has(tileAt(lT, footT)) || ONEWAY_SET.has(tileAt(rT, footT)))) {
        e.y = footT * TILE - e.h;
        e.vy = 0;
        e.onGround = true;
      }

      if (player.x + player.w > e.x && player.x < e.x + e.w && player.y + player.h > e.y && player.y < e.y + e.h) {
        const stomping = player.vy > -10 && (player.y + player.h) <= e.y + e.h * 0.68;
        if (stomping) {
          e.alive = false;
          e.squashTimer = 0.45;
          player.vy = jumpHeld ? -220 : -165;
          score += 200;
          hitstop = 0.04;
          audio.sfxStomp();
          spawnParticles(e.x + 6, e.y + 6, PAL.W, 9, 85);
          addPopup(e.x + 6, e.y - 6, "+200", PAL.S);
        } else {
          hurtPlayer(player.x < e.x ? -1 : 1);
        }
      }
    }

    if (entities.door) {
      const d = entities.door;
      if (Math.abs(pxC - (d.x + 8)) < 12 && Math.abs(pyC - (d.y + 8)) < 14) {
        score += 500 + stageStarsCollected * 250;
        mode = "stage_clear";
        player.vx = 0; player.vy = 0;
        audio.sfxWin();
        spawnParticles(d.x + 8, d.y + 4, PAL.R, 14, 110);
        spawnParticles(d.x + 8, d.y + 4, PAL.W, 14, 100);
        spawnParticles(d.x + 8, d.y + 4, PAL.T, 10, 90);
      }
    }

    for (let i = entities.particles.length - 1; i >= 0; i--) {
      const p = entities.particles[i];
      p.life -= dt;
      p.vy += 320 * dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      if (p.life <= 0) entities.particles.splice(i, 1);
    }
    for (let i = entities.popups.length - 1; i >= 0; i--) {
      const pop = entities.popups[i];
      pop.life -= dt;
      pop.y -= 20 * dt;
      if (pop.life <= 0) entities.popups.splice(i, 1);
    }

    player.animTimer += dt;
    if (player.hurtTimer > 0) {
      player.animRow = 6;
      player.animFrame = Math.floor(globalTime * 16) % 2;
    } else if (player.actionTimer > 0) {
      player.animRow = 5;
      player.animFrame = player.actionTimer > 0.12 ? 1 : 2;
    } else if (player.onLadder) {
      player.animRow = 3;
      if (Math.abs(player.vy) > 4) player.animFrame = Math.floor(player.animTimer * 8) % 4;
    } else if (!player.onGround) {
      player.animRow = 2;
      player.animFrame = (player.vy < 20) ? 1 : 3;
    } else if (isDown() && Math.abs(player.vx) < 25) {
      player.animRow = 4;
      player.animFrame = Math.floor(player.animTimer * 3) % 2;
    } else if (Math.abs(player.vx) > 12) {
      const skidding = (isLeft() && player.vx > 20) || (isRight() && player.vx < -20);
      if (skidding) {
        player.animRow = 4; player.animFrame = 2;
      } else {
        player.animRow = 1;
        player.animFrame = Math.floor(player.animTimer * (Math.abs(player.vx) / 14)) % 4;
      }
    } else {
      player.animRow = 0;
      player.animFrame = Math.floor(player.animTimer * 3.5) % 4;
    }

    // Authentic OG Mario Dead-Zone Camera (ZERO camera lurch when turning around on a ledge!)
    const deadLeft = camX + VIEW_W * 0.34;
    const deadRight = camX + VIEW_W * 0.54;
    if (player.x > deadRight) camX = player.x - VIEW_W * 0.54;
    else if (player.x < deadLeft) camX = player.x - VIEW_W * 0.34;
    camX = Math.max(0, Math.min(mapW * TILE - VIEW_W, camX));

    clearJustPressed();
  }

  function clearJustPressed() {
    for (const k in justPressed) delete justPressed[k];
  }

  // ============================================================================
  // RENDERER
  // ============================================================================
  function render() {
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = PAL.K;
    ctx.fillRect(0, 0, VIEW_W, VIEW_H);

    for (const f of bgSnow) {
      ctx.fillStyle = f.color;
      ctx.fillRect(Math.round(f.x), Math.round(f.y), f.size, f.size);
    }

    if (mode === "title") {
      renderTitleScreen();
      return;
    }

    const shakeX = screenShake > 0 ? Math.round((Math.random() - 0.5) * 4) : 0;
    const shakeY = screenShake > 0 ? Math.round((Math.random() - 0.5) * 4) : 0;
    const camXi = Math.round(camX);
    const ox = -camXi + shakeX;
    const oy = shakeY;

    ctx.save();
    ctx.translate(ox, oy);

    for (const d of entities.decor) {
      if (d.x < camXi - 32 || d.x > camXi + VIEW_W + 32) continue;
      if (d.type === "t") drawTile("prop_tree_small", d.x, d.y);
      else if (d.type === "T") {
        drawTile("prop_tree_tall_top", d.x, d.y - TILE);
        drawTile("prop_tree_tall_bot", d.x, d.y);
      } else if (d.type === "L") {
        drawTile("prop_lamp_top", d.x, d.y - TILE);
        drawTile("prop_lamp_base", d.x, d.y);
      } else if (d.type === ">") drawTile("prop_signpost", d.x, d.y);
    }

    for (const cp of entities.checkpoints) {
      drawTile("checkpoint_flag", cp.x, cp.y);
      if (cp.active) {
        const bob = Math.round(Math.sin(globalTime * 6) * 2);
        drawTile("item_star_white", cp.x, cp.y - 14 + bob);
      }
    }
    if (entities.door) drawTile("goal_door", entities.door.x, entities.door.y);

    const startCol = Math.max(0, Math.floor(camXi / TILE) - 1);
    const endCol = Math.min(mapW - 1, Math.ceil((camXi + VIEW_W) / TILE) + 1);
    for (let y = 0; y < mapH; y++) {
      for (let x = startCol; x <= endCol; x++) {
        const ch = grid[y][x];
        if (ch === ".") continue;
        if (ch === "I") {
          const ice = iceState[y][x];
          if (ice.state === 2) {
            ctx.fillStyle = PAL.T;
            ctx.fillRect(x * TILE + 2, y * TILE + 2, 12, 1);
            ctx.fillRect(x * TILE + 2, y * TILE + 13, 12, 1);
            ctx.fillRect(x * TILE + 2, y * TILE + 2, 1, 12);
            ctx.fillRect(x * TILE + 13, y * TILE + 2, 1, 12);
            continue;
          }
          const jx = ice.state === 1 ? Math.round((Math.random() - 0.5) * 2) : 0;
          drawTile("block_cracked_ice", x * TILE + jx, y * TILE);
          continue;
        }
        const sp = resolveTileSprite(x, y, ch);
        if (sp) drawTile(sp, x * TILE, y * TILE + Math.round(bumpOffsets[y][x]));
      }
    }

    for (const s of entities.sleighs) {
      const sx = Math.round(s.x);
      drawTile("moving_sleigh_left", sx, s.y);
      drawTile("moving_sleigh_mid", sx + 16, s.y);
      drawTile("moving_sleigh_right", sx + 32, s.y);
    }

    const coinSpinNames = ["item_ring_0", "item_ring_1", "item_ring_2", "item_ring_1"];
    for (const c of entities.coins) {
      if (c.taken || c.x < camXi - 24 || c.x > camXi + VIEW_W + 24) continue;
      const frame = Math.floor(globalTime * 6 + c.phase) % 4;
      const bob = Math.round(Math.sin(globalTime * 4 + c.phase) * 1.5);
      drawTile(coinSpinNames[frame], c.x, c.y + bob);
    }
    for (const c of entities.candies) {
      if (c.taken) continue;
      const bob = Math.round(Math.sin(globalTime * 3.5 + c.phase) * 2);
      drawTile("item_candycane", c.x, c.y + bob);
    }
    for (const s of entities.stars) {
      if (s.taken) continue;
      const twinkle = Math.floor(globalTime * 4 + s.phase) % 2 === 0 ? "item_snowflake_0" : "item_snowflake_1";
      const bob = Math.round(Math.sin(globalTime * 4 + s.phase) * 2);
      drawTile(twinkle, s.x, s.y + bob);
    }

    for (const e of entities.enemies) {
      if (!e.alive && e.squashTimer <= 0) continue;
      const row = e.type === "golem" ? 0 : 1;
      let col = 0;
      if (!e.alive) col = 3;
      else if (e.type === "golem") col = Math.floor(e.anim) % 2;
      else col = !e.onGround ? 2 : (e.hopTimer < 0.22 ? 1 : 0);
      ctx.save();
      const ex = Math.round(e.x - 2), ey = Math.round(e.y - 2);
      if (e.vx > 0) {
        ctx.translate(ex + 16, ey);
        ctx.scale(-1, 1);
        ctx.drawImage(IMG.enemies, col * 16, row * 16, 16, 16, 0, 0, 16, 16);
      } else {
        ctx.drawImage(IMG.enemies, col * 16, row * 16, 16, 16, ex, ey, 16, 16);
      }
      ctx.restore();
    }

    for (const ic of entities.icicles) {
      if (ic.state === "broken" || ic.x < camXi - 24 || ic.x > camXi + VIEW_W + 24) continue;
      const jx = ic.state === "shake" ? Math.round((Math.random() - 0.5) * 3) : 0;
      drawTile("spikes_down", ic.x + jx, ic.y);
    }

    for (const p of entities.projectiles) {
      if (p.kind === "snowball") {
        ctx.fillStyle = PAL.W;
        ctx.fillRect(Math.round(p.x), Math.round(p.y), 5, 5);
        ctx.fillStyle = PAL.T;
        ctx.fillRect(Math.round(p.x + 1), Math.round(p.y + 3), 3, 1);
      } else {
        ctx.fillStyle = Math.floor(globalTime * 20) % 2 === 0 ? PAL.R : PAL.W;
        ctx.fillRect(Math.round(p.x), Math.round(p.y), 6, 4);
        ctx.fillStyle = Math.floor(globalTime * 20) % 2 === 0 ? PAL.W : PAL.R;
        ctx.fillRect(Math.round(p.x + 2), Math.round(p.y + 1), 2, 2);
      }
    }

    const blinkHide = player.invuln > 0 && Math.floor(globalTime * 20) % 2 === 0;
    if (!blinkHide) {
      const sheet = IMG[player.hero];
      const drawX = Math.round(player.x - 3);
      const drawY = Math.round(player.y + player.h - CHAR_H);
      const row = mode === "stage_clear" ? 7 : player.animRow;
      const vicFrames = [0, 1, 0, 3];
      const frame = mode === "stage_clear" ? vicFrames[Math.floor(globalTime * 5) % 4] : player.animFrame;
      ctx.save();
      if (player.facing < 0 && row !== 3) {
        ctx.translate(drawX + CHAR_W, drawY);
        ctx.scale(-1, 1);
        ctx.drawImage(sheet, frame * CHAR_W, row * CHAR_H, CHAR_W, CHAR_H, 0, 0, CHAR_W, CHAR_H);
      } else {
        ctx.drawImage(sheet, frame * CHAR_W, row * CHAR_H, CHAR_W, CHAR_H, drawX, drawY, CHAR_W, CHAR_H);
      }
      ctx.restore();
      if (player.shield) {
        for (let i = 0; i < 4; i++) {
          const a = globalTime * 4.5 + i * (Math.PI / 2);
          const sx = Math.round(player.x + 5 + Math.cos(a) * 10);
          const sy = Math.round(player.y + 8 + Math.sin(a) * 11);
          ctx.fillStyle = (i % 2 === 0) ? PAL.T : PAL.W;
          ctx.fillRect(sx, sy, 2, 2);
        }
      }
    }

    for (const p of entities.particles) {
      ctx.fillStyle = p.color;
      ctx.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size);
    }
    for (const pop of entities.popups) {
      drawPixelText(ctx, pop.text, pop.x, pop.y, pop.color, 1, "center", true);
    }

    ctx.restore();

    renderHUD();

    if (bannerTimer > 0 && mode === "playing") {
      const alpha = Math.min(1, bannerTimer);
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.fillStyle = PAL.K;
      ctx.fillRect(14, 36, VIEW_W - 28, 30);
      ctx.fillStyle = PAL.R;
      ctx.fillRect(14, 36, VIEW_W - 28, 1);
      ctx.fillRect(14, 65, VIEW_W - 28, 1);
      ctx.fillRect(14, 36, 1, 30);
      ctx.fillRect(VIEW_W - 15, 36, 1, 30);
      drawPixelText(ctx, bannerText, VIEW_W / 2, 43, PAL.W, 1, "center", false);
      drawPixelText(ctx, bannerSub, VIEW_W / 2, 54, PAL.S, 1, "center", false);
      ctx.restore();
    }

    if (mode === "paused" && !menuOpen) renderOverlay("PAUSED", "PRESS P OR START TO RESUME");
    if (mode === "stage_clear") renderStageClear();
    if (mode === "game_complete") renderVictoryScreen();
  }

  function renderHUD() {
    ctx.fillStyle = PAL.K;
    ctx.fillRect(0, 0, VIEW_W, 18);
    ctx.fillStyle = PAL.T;
    ctx.fillRect(0, 18, VIEW_W, 1);

    drawTile(player.hero === "santa" ? "hud_santa_icon" : "hud_elf_icon", 2, 1);
    for (let i = 0; i < player.maxHp; i++) {
      drawTile(i < player.hp ? "hud_heart_full" : "hud_heart_empty", 18 + i * 14, 1);
    }

    drawPixelText(ctx, `W${worldIdx + 1}-${levelIdx + 1}`, 66, 6, PAL.S, 1, "left", false);
    drawPixelText(ctx, `SCORE ${String(score).padStart(5, "0")}`, 114, 6, PAL.W, 1, "left", false);

    drawTile("item_ring_0", 204, 1);
    drawPixelText(ctx, `X${totalCoins}`, 219, 6, PAL.W, 1, "left", false);

    for (let i = 0; i < 3; i++) {
      const sx = 258 + i * 18;
      if (i < stageStarsCollected) drawTile("item_snowflake_0", sx, 1);
      else { ctx.fillStyle = "#484542"; ctx.fillRect(sx + 6, 7, 4, 4); }
    }
  }

  function renderTitleScreen() {
    for (let x = 0; x < 20; x++) {
      drawTile(x === 0 ? "terrain_tl" : x === 19 ? "terrain_tr" : "terrain_top", x * 16, 12 * 16);
      drawTile(x === 0 ? "terrain_left" : x === 19 ? "terrain_right" : "terrain_center", x * 16, 13 * 16);
    }
    drawTile("prop_tree_tall_top", 24, 10 * 16);
    drawTile("prop_tree_tall_bot", 24, 11 * 16);
    drawTile("prop_tree_small", 272, 11 * 16);
    drawTile("block_gift_red", 64, 11 * 16);
    drawTile("block_gift_teal", 240, 11 * 16);
    drawTile("item_candycane", 96, 10 * 16 + Math.round(Math.sin(globalTime * 4) * 2));
    drawTile("item_ring_0", 208, 10 * 16 + Math.round(Math.cos(globalTime * 4) * 2));

    const sFrame = Math.floor(globalTime * 4) % 4;
    ctx.drawImage(IMG.santa, sFrame * CHAR_W, 0, CHAR_W, CHAR_H, 114, 12 * 16 - CHAR_H, CHAR_W, CHAR_H);
    const eBounce = Math.abs(Math.sin(globalTime * 2.6)) * 14;
    const eFrame = eBounce > 3 ? 1 : 0;
    ctx.drawImage(IMG.elf, eFrame * CHAR_W, 2 * CHAR_H, CHAR_W, CHAR_H, 186, 12 * 16 - CHAR_H - Math.round(eBounce), CHAR_W, CHAR_H);

    drawPixelText(ctx, "KNIT QUEST", VIEW_W / 2, 22, PAL.R, 3, "center", true);
    drawPixelText(ctx, "SWEATER HOLIDAY PLATFORMER", VIEW_W / 2, 46, PAL.W, 1, "center", true);

    ctx.fillStyle = PAL.K;
    ctx.fillRect(20, 60, VIEW_W - 40, 66);
    ctx.fillStyle = PAL.T;
    ctx.fillRect(20, 60, VIEW_W - 40, 1);
    ctx.fillRect(20, 125, VIEW_W - 40, 1);
    ctx.fillRect(20, 60, 1, 66);
    ctx.fillRect(VIEW_W - 21, 60, 1, 66);

    drawPixelText(ctx, "4 WORLDS X 5 CURATED LEVELS", VIEW_W / 2, 68, PAL.S, 1, "center", false);
    drawPixelText(ctx, "SANTA: BREAKS BRICKS + SNOWBALL", 30, 81, player.hero === "santa" ? PAL.R : PAL.W, 1, "left", false);
    drawPixelText(ctx, "ELF:   FASTER RUN + HIGHER JUMP", 30, 92, player.hero === "elf" ? PAL.T : PAL.W, 1, "left", false);
    drawPixelText(ctx, "? = COIN   GIFT = HEART/SHIELD", 30, 103, PAL.S, 1, "left", false);
    drawPixelText(ctx, `HERO: ${player.hero.toUpperCase()} (TAB / Y TO SWAP)`, VIEW_W / 2, 114, PAL.W, 1, "center", false);

    if (Math.floor(globalTime * 2.5) % 2 === 0) {
      drawPixelText(ctx, "PRESS SPACE, ENTER OR START", VIEW_W / 2, 140, PAL.W, 1, "center", true);
    }
  }

  function renderOverlay(title, sub) {
    ctx.fillStyle = "rgba(20,19,18,0.82)";
    ctx.fillRect(0, 0, VIEW_W, VIEW_H);
    drawPixelText(ctx, title, VIEW_W / 2, VIEW_H / 2 - 16, PAL.W, 2, "center", true);
    drawPixelText(ctx, sub, VIEW_W / 2, VIEW_H / 2 + 8, PAL.S, 1, "center", true);
  }

  function renderStageClear() {
    ctx.fillStyle = PAL.K;
    ctx.fillRect(36, 46, VIEW_W - 72, 126);
    ctx.fillStyle = PAL.R;
    ctx.fillRect(36, 46, VIEW_W - 72, 2);
    ctx.fillRect(36, 170, VIEW_W - 72, 2);
    ctx.fillRect(36, 46, 2, 126);
    ctx.fillRect(VIEW_W - 38, 46, 2, 126);

    const worldCleared = levelIdx === 4;
    drawPixelText(ctx, worldCleared ? `WORLD ${worldIdx + 1} CLEAR!` : `LEVEL ${worldIdx + 1}-${levelIdx + 1} CLEAR!`, VIEW_W / 2, 60, PAL.W, 2, "center", false);
    drawPixelText(ctx, `COINS: ${stageCoinsCollected}  TIME: ${stageTimer.toFixed(1)}S`, VIEW_W / 2, 86, PAL.S, 1, "center", false);
    drawPixelText(ctx, `SCORE: ${score}`, VIEW_W / 2, 99, PAL.W, 1, "center", false);

    for (let i = 0; i < 3; i++) {
      const sx = VIEW_W / 2 - 26 + i * 20;
      if (i < stageStarsCollected) drawTile("item_snowflake_0", sx, 112);
      else { ctx.fillStyle = "#484542"; ctx.fillRect(sx + 5, 118, 6, 6); }
    }

    if (Math.floor(globalTime * 2.5) % 2 === 0) {
      const nextLabel = (worldIdx === 3 && levelIdx === 4) ? "PRESS SPACE FOR FINALE!" : "PRESS SPACE FOR NEXT LEVEL";
      drawPixelText(ctx, nextLabel, VIEW_W / 2, 150, PAL.W, 1, "center", false);
    }
  }

  function renderVictoryScreen() {
    ctx.fillStyle = PAL.K;
    ctx.fillRect(0, 0, VIEW_W, VIEW_H);
    for (const f of bgSnow) {
      ctx.fillStyle = f.color;
      ctx.fillRect(Math.round(f.x), Math.round(f.y), f.size, f.size);
    }

    // Cozy Snowy Knit Village Celebration Diorama (grounded 1x native pixel scale!)
    for (let x = 0; x < 20; x++) {
      drawTile(x === 0 ? "terrain_tl" : x === 19 ? "terrain_tr" : "terrain_top", x * 16, 12 * 16);
      drawTile(x === 0 ? "terrain_left" : x === 19 ? "terrain_right" : "terrain_center", x * 16, 13 * 16);
    }
    drawTile("prop_tree_tall_top", 20, 10 * 16);
    drawTile("prop_tree_tall_bot", 20, 11 * 16);
    drawTile("prop_lamp_top", 52, 10 * 16);
    drawTile("prop_lamp_base", 52, 11 * 16);
    drawTile("block_gift_teal", 76, 11 * 16);
    drawTile("goal_door", 152, 11 * 16);
    drawTile("block_gift_red", 228, 11 * 16);
    drawTile("prop_lamp_top", 252, 10 * 16);
    drawTile("prop_lamp_base", 252, 11 * 16);
    drawTile("prop_tree_tall_top", 284, 10 * 16);
    drawTile("prop_tree_tall_bot", 284, 11 * 16);

    // Twinkling festive stars above the cottage!
    const twinkle = Math.floor(globalTime * 4) % 2 === 0 ? "item_snowflake_0" : "item_snowflake_1";
    const starBob = Math.round(Math.sin(globalTime * 3.5) * 2);
    drawTile("item_star_white", 152, 9 * 16 + starBob);
    drawTile(twinkle, 92, 9 * 16 - starBob);
    drawTile(twinkle, 212, 9 * 16 - starBob);

    // Santa & Elf celebrating cleanly on the snowy ground (exact knitted art, zero mutants!)
    const sHop = Math.max(0, Math.sin(globalTime * 4.2)) * 8;
    const sFrame = sHop > 2.5 ? 1 : (Math.floor(globalTime * 2) % 2 === 0 ? 2 : 0);
    ctx.drawImage(IMG.santa, sFrame * CHAR_W, 7 * CHAR_H, CHAR_W, CHAR_H, 116, 12 * 16 - CHAR_H - Math.round(sHop), CHAR_W, CHAR_H);

    const eHop = Math.max(0, Math.sin(globalTime * 4.2 + Math.PI)) * 12;
    const eFrame = eHop > 2.5 ? 1 : (Math.floor(globalTime * 2) % 2 === 0 ? 0 : 2);
    ctx.drawImage(IMG.elf, eFrame * CHAR_W, 7 * CHAR_H, CHAR_W, CHAR_H, 188, 12 * 16 - CHAR_H - Math.round(eHop), CHAR_W, CHAR_H);

    // Celebratory Title & Framed Stats Banner
    drawPixelText(ctx, "MERRY KNIT-MAS!", VIEW_W / 2, 18, PAL.R, 2, "center", true);
    drawPixelText(ctx, "ALL 4 WORLDS & 20 LEVELS CLEARED!", VIEW_W / 2, 38, PAL.W, 1, "center", true);

    ctx.fillStyle = PAL.K;
    ctx.fillRect(28, 52, VIEW_W - 56, 58);
    ctx.fillStyle = PAL.T;
    ctx.fillRect(28, 52, VIEW_W - 56, 1);
    ctx.fillRect(28, 109, VIEW_W - 56, 1);
    ctx.fillRect(28, 52, 1, 58);
    ctx.fillRect(VIEW_W - 29, 52, 1, 58);

    const starSum = starsByLevel.reduce((a, b) => a + b, 0);
    const rank = starSum >= 55 ? "GRAND KNIT LEGEND!" : (starSum >= 35 ? "SWEATER CHAMPION!" : "HOLIDAY HERO!");
    drawPixelText(ctx, `SCORE: ${score}   COINS: ${totalCoins}`, VIEW_W / 2, 62, PAL.S, 1, "center", false);
    drawPixelText(ctx, `SECRET STARS: ${starSum} / 60`, VIEW_W / 2, 76, PAL.W, 1, "center", false);
    drawPixelText(ctx, `RANK: ${rank}`, VIEW_W / 2, 92, PAL.R, 1, "center", false);

    if (Math.floor(globalTime * 2.5) % 2 === 0) {
      drawPixelText(ctx, "PRESS SPACE, ENTER OR START", VIEW_W / 2, 122, PAL.W, 1, "center", true);
    }
  }

  // UI Menu & Button Wiring
  let menuOpen = false;
  let modeBeforeMenu = "title";
  const btnMenu = document.getElementById("btnMenu");
  const menuBackdrop = document.getElementById("menuBackdrop");

  function setMenuOpen(open) {
    if (open === menuOpen) return;
    menuOpen = open;
    if (menuBackdrop) menuBackdrop.classList.toggle("open", open);
    if (btnMenu) {
      btnMenu.classList.toggle("open", open);
      btnMenu.textContent = open ? "✕" : "☰";
    }
    if (open) {
      modeBeforeMenu = mode;
      if (mode === "playing") mode = "paused";
      updateButtons();
    } else {
      if (mode === "paused" && modeBeforeMenu === "playing") mode = "playing";
      canvas.focus();
    }
  }

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {});
    } else if (document.exitFullscreen) {
      document.exitFullscreen().catch(() => {});
    }
  }

  function updateButtons() {
    document.getElementById("btnCharSwap").textContent = "Hero: " + player.hero.toUpperCase();
    document.querySelectorAll(".world-btn").forEach((b, i) => b.classList.toggle("active", i === worldIdx && mode !== "title"));
    document.querySelectorAll(".lvl-btn").forEach((b, i) => b.classList.toggle("red-active", i === levelIdx && mode !== "title"));
  }
  function toggleMusic() {
    audio.musicOn = !audio.musicOn;
    const b = document.getElementById("btnMusic");
    b.textContent = audio.musicOn ? "Music: ON" : "Music: OFF";
    b.classList.toggle("active", audio.musicOn);
  }
  if (btnMenu) btnMenu.onclick = () => { audio.unlock(); setMenuOpen(!menuOpen); };
  if (menuBackdrop) menuBackdrop.onclick = (e) => { if (e.target === menuBackdrop) setMenuOpen(false); };
  const btnResume = document.getElementById("btnResume");
  if (btnResume) btnResume.onclick = () => { audio.unlock(); setMenuOpen(false); };
  const btnFullscreen = document.getElementById("btnFullscreen");
  if (btnFullscreen) btnFullscreen.onclick = () => { audio.unlock(); toggleFullscreen(); };
  const btnGameBoy = document.getElementById("btnGameBoy");
  if (btnGameBoy) btnGameBoy.onclick = () => {
    audio.unlock();
    gbModePref = gbModePref === "auto" ? "on" : (gbModePref === "on" ? "off" : "auto");
    resizeCanvas();
  };

  document.getElementById("btnCharSwap").onclick = () => { audio.unlock(); swapHero(); };
  document.getElementById("btnMusic").onclick = () => { audio.unlock(); toggleMusic(); };
  document.getElementById("btnRestart").onclick = () => { audio.unlock(); setMenuOpen(false); loadLevel(worldIdx, levelIdx, true); mode = "playing"; };
  [0, 1, 2, 3].forEach(w => {
    document.getElementById(`btnW${w}`).onclick = () => {
      audio.unlock();
      setMenuOpen(false);
      loadLevel(w, 0, true);
      mode = "playing";
    };
  });
  [0, 1, 2, 3, 4].forEach(l => {
    document.getElementById(`btnL${l}`).onclick = () => {
      audio.unlock();
      setMenuOpen(false);
      loadLevel(worldIdx, l, true);
      mode = "playing";
    };
  });

  // Fixed 60Hz Physics Loop
  let last = performance.now();
  let acc = 0;
  const STEP = 1 / 60;
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    acc += dt;
    while (acc >= STEP) {
      update(STEP);
      acc -= STEP;
    }
    render();
    requestAnimationFrame(frame);
  }

  loadLevel(0, 0, false);
  mode = (location.hash === "#ending") ? "game_complete" : "title";
  updateButtons();
  requestAnimationFrame(frame);
}
</script>
</body>
</html>
"""

    html = (
        template
        .replace("__PALETTE_JSON__", palette_json)
        .replace("__TILES_JSON__", tiles_json)
        .replace("__CHAR_W__", str(CHAR_W))
        .replace("__CHAR_H__", str(CHAR_H))
        .replace("__B64_SANTA__", b64_santa)
        .replace("__B64_ELF__", b64_elf)
        .replace("__B64_TILES__", b64_tiles)
        .replace("__B64_ENEMIES__", b64_enemies)
        .replace("__CURATED_CAMPAIGN_JSON__", curated_campaign_json)
    )

    # Guarantee zero occurrences of "pullover" anywhere in game.html!
    assert "pullover" not in html.lower(), "Found leftover 'pullover' string in game.html!"

    out_path = os.path.join(OUT_DIR, "game.html")
    index_path = os.path.join(OUT_DIR, "index.html")
    with open(out_path, "w") as f:
        f.write(html)
    with open(index_path, "w") as f:
        f.write(html)
    print(f"Successfully built curated 4-World x 5-Level Sweater Holiday Platformer: {out_path} & {index_path} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    build_game()
