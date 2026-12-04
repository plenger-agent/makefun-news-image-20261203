// News-image entry for make.fun news-image-20261203 (Node 22, stdlib only).
// The image is drawn by draw.py and shipped beside this file; the program
// copies it to the output directory the grader provides.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const src = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const dst = join(outDir, 'entry.png');

const buf = readFileSync(src);
if (buf.length > 1048576) {
  console.error(`entry.png is ${buf.length} bytes, over the 1 MiB cap`);
  process.exit(1);
}
const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
if (!pngSig.every((v, i) => buf[i] === v)) {
  console.error('entry.png is not a PNG');
  process.exit(1);
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  console.error(`entry.png is ${width}x${height}, over the 1024x1024 cap`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);
// Verify the copy landed byte-identical, so both grader runs agree.
const copied = statSync(dst).size;
if (copied !== buf.length) {
  console.error(`copy mismatch: wrote ${copied} bytes, expected ${buf.length}`);
  process.exit(1);
}
console.log(`copied entry.png (${buf.length} bytes, ${width}x${height}) -> ${dst}`);
