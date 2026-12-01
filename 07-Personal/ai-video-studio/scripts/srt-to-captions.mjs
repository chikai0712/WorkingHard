#!/usr/bin/env node
/**
 * Convert a Whisper-generated .srt file into Remotion captions.json
 *
 * Usage:
 *   node scripts/srt-to-captions.mjs <input.srt> <output.json>
 * Example:
 *   node scripts/srt-to-captions.mjs public/episodes/ep01-php2shell/voiceover.srt public/episodes/ep01-php2shell/captions.json
 */
import fs from 'node:fs';
import path from 'node:path';

const [, , inputPath, outputPath] = process.argv;

if (!inputPath || !outputPath) {
  console.error('Usage: node scripts/srt-to-captions.mjs <input.srt> <output.json>');
  process.exit(1);
}

function parseTimestamp(ts) {
  const match = ts.trim().match(/(\d{2}):(\d{2}):(\d{2})[,.](\d{3})/);
  if (!match) {
    throw new Error(`Invalid SRT timestamp: ${ts}`);
  }
  const [, hh, mm, ss, ms] = match;
  return Number(hh) * 3600 + Number(mm) * 60 + Number(ss) + Number(ms) / 1000;
}

const raw = fs.readFileSync(inputPath, 'utf-8').replace(/\r\n/g, '\n');
const blocks = raw
  .split(/\n{2,}/)
  .map((b) => b.trim())
  .filter(Boolean);

const cues = [];
for (const block of blocks) {
  const lines = block.split('\n');
  const timeLineIndex = lines.findIndex((l) => l.includes('-->'));
  if (timeLineIndex === -1) continue;

  const [startRaw, endRaw] = lines[timeLineIndex].split('-->');
  const text = lines
    .slice(timeLineIndex + 1)
    .join(' ')
    .replace(/<[^>]+>/g, '')
    .trim();

  if (!text) continue;
  cues.push({
    startSec: Number(parseTimestamp(startRaw).toFixed(3)),
    endSec: Number(parseTimestamp(endRaw).toFixed(3)),
    text,
  });
}

fs.mkdirSync(path.dirname(outputPath), { recursive: true });
fs.writeFileSync(outputPath, JSON.stringify(cues, null, 2), 'utf-8');
console.log(`Converted ${cues.length} caption cues -> ${outputPath}`);
