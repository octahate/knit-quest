# KNIT QUEST — Sweater Holiday Platformer

A self-contained 8-bit retro holiday platformer and 5-color knitted pixel-art asset pack inspired pixel-for-pixel by a festive knitted holiday sweater.

## Play

Open `index.html` (or `game.html`) directly in any modern browser — zero build steps, zero dependencies, zero external assets.

### Features
- **Strict 5-Color Sweater Knit Palette:** Heather Knit Charcoal (`#242322`), Cherry Crimson (`#EE1E34`), Petrol Spruce Teal (`#2C7E8C`), Warm Apricot Peach (`#F0CAA2`), and Crisp Wool White (`#F0F0EC`).
- **Two Playable Heroes (Swap Anytime):**
  - **Santa:** Breaks brick blocks from below and throws bouncing snowballs.
  - **Elf:** Runs faster, jumps higher, and throws straight candy-cane boomerangs.
- **OG Mario Controls, Physics & Camera:**
  - Walk vs. Sprint momentum (`Shift` / `X` hold) with classic skid turnaround and sprint jump boost.
  - Pure 2-gravity SMB1/SMW jump parabola (short-hop on tap, floaty full arc on hold, never multijumps when held).
  - Authentic mid-air momentum preservation and a rock-steady dead-zone camera.
- **4 Worlds × 5 Curated Levels (20 Fixed Levels):**
  - **World 1 — Knit Village:** Cozy hills, brick blocks, and chimneys.
  - **World 2 — Chimney Rooftops:** Sky bridges, candy-cane poles, and moving sleighs.
  - **World 3 — Frostbite Cavern:** Ice caves, stalactites, and cracked ice bridges.
  - **World 4 — North Pole Spire:** Fortress gauntlet to the summit.
  - Each of the 20 levels is the highest-scoring layout curated from 2,000 verified candidate seeds per stage (40,000 evaluated total), mathematically verified for 100% grounding and reachability.
- **Full HTML5 Gamepad Support:** Plug in any Xbox, PlayStation, Switch Pro, 8BitDo, or USB/Bluetooth controller (standard W3C Gamepad API).
- **Mobile Game Boy Handheld Mode:** Loading on a phone automatically renders a tactile **Knit Boy** handheld shell (portrait DMG style + landscape handheld layout) with a continuous multi-touch sliding D-Pad, slanted crimson `B` (Run/Throw) & `A` (Jump) buttons supporting classic thumb-roll, `SWAP` & `START` rubber pills, and subtle haptics. Can also be toggled manually from the `☰` menu on desktop.
- **Crisp Pixel Art & 8-Bit Chiptune Audio:** Custom 1-bit `5×5` bitmap font, clean viewport scaling (`320×224` native), and synthesized Web Audio holiday chiptune music & SFX.

## Controls

| Action | Keyboard | Gamepad (Standard) |
| --- | --- | --- |
| Walk / Climb | `←` `→` `↑` `↓` or `A` `D` `W` `S` | D-Pad or Left Stick |
| Jump (Hold = Higher) | `Space` / `Z` / `↑` / `W` | `A` / Cross |
| Sprint (Hold) · Throw (Tap) | `Shift` / `X` / `J` | `X` / `B` (Square / Circle) · `LT` / `RT` Sprint |
| Swap Hero (Santa ↔ Elf) | `Tab` / `C` | `Y` / Triangle · `LB` / `RB` |
| Pause / Resume | `P` / `Esc` | `Start` / Options |
| Restart Level | `R` | `Select` / Back |
| Toggle Music | `M` | — |

## Project Structure

- `index.html` / `game.html` — Self-contained playable game (ready for GitHub Pages).
- `preview.html` — Interactive pixel-art sprite sheet & 72-tile tileset previewer.
- `sprites/` — `santa_sheet.png` (`64×160`), `elf_sheet.png` (`64×160`), `enemies_sheet.png` (`64×32`), plus JSON metadata.
- `tileset/` — `tileset.png` (`128×144`, 72 tiles at `16×16`) and `tileset.json`.
- `exact_originals/` — Exact 1:1 knitted figure extractions (`1x` and `12x` previews).
- `curated_campaign.json` — The 20 curated best-of-seed levels baked into the game.
- `build_pack.py`, `build_game.py`, `level_gen.js`, `curate_campaign.js` — Reproducible build & curation pipeline.

## Rebuilding

```bash
python3 build_pack.py       # Rebuilds sprites, tileset, palette files, and preview.html
node curate_campaign.js     # Re-runs 40,000-seed curation -> curated_campaign.json
python3 build_game.py       # Rebuilds game.html and index.html
```
