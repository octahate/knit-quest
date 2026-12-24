#!/usr/bin/env node
/**
 * Curates the single best-scoring deterministic 4-World x 5-Level campaign (20 levels)
 * by evaluating 2,000 verified candidate seeds per level slot (40,000 candidates total!)
 * using a Mario platformer design rubric:
 *   - 100% strict grounding + conservative Santa parabolic BFS reachability
 *   - Maximum chunk variety & zero consecutive repeated chunks
 *   - Cross-level diversity within each world (distinct openings & sequences)
 *   - Ideal 3-star pacing across early/mid/late thirds + elevated secret star placements
 *   - Interactive block richness ('?', 'G', 'R', 'X') & coin arc flow
 *   - Smooth enemy spacing & escalating challenge curve from W1-1 to W4-5
 *   - World-signature set-pieces (Village / Rooftops / Cavern / North Pole Spire)
 *   - Multi-tier verticality (varied elevation layers)
 */

const fs = require("fs");
const path = require("path");
const { WORLDS, buildRawLevel, verifyGeneratedLevel } = require("./level_gen.js");

const CANDIDATES_PER_LEVEL = 2000;

const SIGNATURE_CHUNKS = {
  village: ["block_meadow", "chimney_hops", "split_bridge", "spring_ridge"],
  rooftops: ["rooftop_gap", "sleigh_crossing", "pole_ascent", "candy_bridges"],
  cavern: ["ice_bridge_safe", "ice_sprint", "cavern_alcove", "block_meadow"],
  spire: ["sleigh_crossing", "ice_sprint", "chimney_hops", "pole_ascent", "spring_ridge"],
};

function scoreLevel(lvl, world, worldIdx, levelIdx, priorWorldLevels) {
  const rows = lvl.rows;
  const H = rows.length;
  const W = rows[0].length;
  const chunks = lvl.chunks || [];
  const overallIdx = worldIdx * 5 + levelIdx; // 0..19
  const diff = overallIdx / 19;

  let score = 0;

  // 1. Chunk Diversity & Zero Consecutive Repeats
  const uniqueChunks = new Set(chunks).size;
  score += uniqueChunks * 18;
  let consecutiveRepeats = 0;
  for (let i = 1; i < chunks.length; i++) {
    if (chunks[i] === chunks[i - 1]) consecutiveRepeats++;
  }
  score -= consecutiveRepeats * 45;

  // Penalize repeating any chunk 3+ times in one level
  const chunkCounts = {};
  for (const c of chunks) chunkCounts[c] = (chunkCounts[c] || 0) + 1;
  for (const cnt of Object.values(chunkCounts)) {
    if (cnt >= 3) score -= (cnt - 2) * 30;
  }

  // 2. World-Signature Set-Piece Presence
  const sigs = SIGNATURE_CHUNKS[world.theme] || [];
  let sigHit = 0;
  for (const s of sigs) {
    if (chunkCounts[s]) sigHit++;
  }
  score += sigHit * 14;

  // Reward classic SMB 1-1 feel on W1-1 specifically (opening with block_meadow or chimney_hops)
  if (worldIdx === 0 && levelIdx === 0) {
    if (chunks[0] === "block_meadow") score += 28;
    if (chunkCounts["chimney_hops"]) score += 18;
    if (chunkCounts["staircase_run"] || chunkCounts["spring_ridge"]) score += 14;
  }

  // 3. Cross-level Diversity within the same World
  const seqStr = chunks.join(",");
  for (const prev of priorWorldLevels) {
    if (prev.chunks[0] === chunks[0]) score -= 18; // distinct opening chunk
    if (prev.chunks[prev.chunks.length - 1] === chunks[chunks.length - 1]) score -= 10;
    if (prev.chunks.join(",") === seqStr) score -= 200; // never duplicate sequence
    // Jaccard overlap penalty
    const setA = new Set(prev.chunks);
    let overlap = 0;
    for (const c of new Set(chunks)) if (setA.has(c)) overlap++;
    if (overlap === new Set(chunks).size && prev.chunks.length === chunks.length) score -= 22;
  }

  // 4. Scan Tile Features
  const stars = [];
  const enemies = [];
  let coins = 0, qBlocks = 0, gBlocks = 0, rBlocks = 0, xBlocks = 0;
  let sleighs = 0, springs = 0, ladders = 0, poles = 0, iceTiles = 0, spikes = 0;
  const standRows = new Set();
  let spawnX = 2;

  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const ch = rows[y][x];
      if (ch === "S") spawnX = x;
      else if (ch === "*") stars.push({ x, y });
      else if (ch === "E" || ch === "W") enemies.push({ x, y, type: ch });
      else if (ch === "o") coins++;
      else if (ch === "?") qBlocks++;
      else if (ch === "G") gBlocks++;
      else if (ch === "R") rBlocks++;
      else if (ch === "X") xBlocks++;
      else if (ch === "M") sleighs++;
      else if (ch === "U") springs++;
      else if (ch === "H") ladders++;
      else if (ch === "|") poles++;
      else if (ch === "I") iceTiles++;
      else if (ch === "^" || ch === "v") spikes++;

      if ((ch === "#" || ch === "P" || ch === "-" || ch === "=" || ch === "B") && y > 0 && rows[y - 1][x] === ".") {
        standRows.add(y);
      }
    }
  }

  // 5. Star Pacing & Secret Elevation (3 stars spaced near 25% / 55% / 80%)
  if (stars.length === 3) {
    stars.sort((a, b) => a.x - b.x);
    const nx = stars.map(s => s.x / W);
    const targets = [0.25, 0.55, 0.80];
    let posErr = 0;
    for (let i = 0; i < 3; i++) posErr += Math.abs(nx[i] - targets[i]);
    score += Math.max(0, 35 - posErr * 65);

    const minGap = Math.min(nx[1] - nx[0], nx[2] - nx[1]);
    if (minGap >= 0.20) score += 20;
    else if (minGap < 0.14) score -= 25;

    // Reward elevated secret stars (above ground y <= 7)
    const highStars = stars.filter(s => s.y <= 7).length;
    score += highStars * 10;
  }

  // 6. Interactive Blocks & Coin Arc Sweet Spot
  const totalInteractive = qBlocks + gBlocks + rBlocks + xBlocks;
  score += Math.min(18, totalInteractive * 1.6);
  if (gBlocks >= 1) score += 10; // at least one gift block (heart/shield!)
  if (qBlocks >= 2) score += 8;
  if (rBlocks >= 1) score += 6;
  if (xBlocks >= 2) score += 6; // rewards Santa's brick-breaking power!

  // Sweet spot for coins: 14..34
  if (coins >= 14 && coins <= 34) score += 16;
  else score += Math.max(0, 16 - Math.abs(coins - 24) * 0.8);

  // 7. Enemy Count & Fair Spacing (scales smoothly with difficulty)
  const targetEnemies = Math.round(2.5 + diff * 5.0); // ~3 in 1-1, ~7-8 in 4-5
  score += Math.max(-10, 18 - Math.abs(enemies.length - targetEnemies) * 4);

  enemies.sort((a, b) => a.x - b.x);
  for (let i = 0; i < enemies.length; i++) {
    if (enemies[i].x - spawnX < 11) score -= 25; // never crowd spawn!
    if (i > 0 && enemies[i].x - enemies[i - 1].x < 5) score -= 12; // avoid unfair clumps
  }
  const hasHopper = enemies.some(e => e.type === "W");
  const hasGolem = enemies.some(e => e.type === "E");
  if (diff >= 0.25 && hasHopper && hasGolem) score += 10;

  // 8. Verticality & Fun Mechanics Bonus
  score += Math.min(20, standRows.size * 4);
  if (sleighs >= 1 && (world.theme === "rooftops" || world.theme === "spire")) score += 12;
  if (springs >= 1) score += 8;
  if (poles >= 1 && (world.theme === "rooftops" || world.theme === "spire")) score += 10;
  if (iceTiles >= 4 && (world.theme === "cavern" || world.theme === "spire")) score += 10;
  if (ladders >= 2) score += 6;

  // World 3 Cavern should feel atmospheric with hanging stalactites
  if (world.theme === "cavern" && spikes >= 4) score += 8;

  return {
    score: Math.round(score * 10) / 10,
    stats: {
      W,
      uniqueChunks,
      consecutiveRepeats,
      coins,
      interactive: totalInteractive,
      enemies: enemies.length,
      standRows: standRows.size,
      starCols: stars.map(s => `${s.x}@y${s.y}`),
    },
  };
}

function curateAll() {
  const worldsOut = [];
  const flatLevels = [];
  let totalTested = 0;
  let totalValid = 0;

  console.log(`=== CURATING BEST-OF-${CANDIDATES_PER_LEVEL} SEEDS PER LEVEL (20 LEVELS TOTAL) ===\n`);

  for (let w = 0; w < WORLDS.length; w++) {
    const world = WORLDS[w];
    const priorWorldLevels = [];
    const worldLevels = [];

    console.log(`--- WORLD ${world.id}: ${world.name} (${world.theme}) ---`);

    for (let l = 0; l < 5; l++) {
      const overallIdx = w * 5 + l;
      const diff = overallIdx / 19;
      const localDiff = l / 4;

      let best = null;
      let bestEval = null;

      for (let i = 0; i < CANDIDATES_PER_LEVEL; i++) {
        totalTested++;
        const seed = (100000 + overallIdx * 5003 + i * 7919) >>> 0;
        const lvl = buildRawLevel(world, w, l, diff, localDiff, seed);
        const check = verifyGeneratedLevel(lvl);
        if (!check.ok) continue;
        totalValid++;

        const ev = scoreLevel(lvl, world, w, l, priorWorldLevels);
        if (!bestEval || ev.score > bestEval.score) {
          lvl.seed = seed;
          lvl.qualityScore = ev.score;
          best = lvl;
          bestEval = ev;
        }
      }

      if (!best) {
        console.error(`FATAL: No valid candidate found for W${w + 1}-${l + 1}`);
        process.exit(1);
      }

      // Final paranoid re-verification
      const finalCheck = verifyGeneratedLevel(best);
      if (!finalCheck.ok) {
        console.error(`FATAL: Final verify failed for ${best.id}:`, finalCheck.errors);
        process.exit(1);
      }

      priorWorldLevels.push(best);
      const cleanLevel = {
        id: best.id,
        worldId: best.worldId,
        levelNum: best.levelNum,
        worldName: best.worldName,
        name: best.name,
        subtitle: best.subtitle,
        difficulty: best.difficulty,
        seed: best.seed,
        qualityScore: best.qualityScore,
        chunks: best.chunks,
        rows: best.rows,
      };
      worldLevels.push(cleanLevel);
      flatLevels.push(cleanLevel);

      const st = bestEval.stats;
      console.log(
        `  ${best.id} | score=${String(best.qualityScore).padStart(5)} | seed=${String(best.seed).padStart(8)} | ` +
        `${String(st.W).padStart(3)}x14 | chunks=${st.uniqueChunks}/${best.chunks.length} | ` +
        `coins=${String(st.coins).padStart(2)} | blk=${String(st.interactive).padStart(2)} | foes=${st.enemies} | ` +
        `stars=[${st.starCols.join(",")}] | [${best.chunks.join(" -> ")}]`
      );
    }

    worldsOut.push({
      ...world,
      levels: worldLevels,
    });
    console.log("");
  }

  const out = {
    version: "1.0",
    title: "KNIT QUEST — Curated 4x5 Sweater Holiday Campaign",
    candidatesEvaluatedPerLevel: CANDIDATES_PER_LEVEL,
    totalCandidatesTested: totalTested,
    totalCandidatesPassedVerification: totalValid,
    worlds: worldsOut,
  };

  const outPath = path.join(__dirname, "curated_campaign.json");
  fs.writeFileSync(outPath, JSON.stringify(out, null, 2));
  console.log(`Saved curated 20-level campaign to ${outPath} (${(fs.statSync(outPath).size / 1024).toFixed(1)} KB)`);
  console.log(`Evaluated ${totalTested.toLocaleString()} seeds (${totalValid.toLocaleString()} passed 100% grounding + parabolic BFS).`);
}

curateAll();
