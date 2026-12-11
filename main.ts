// "A Little Off the Top" — make.fun entry for One Image: The Fridge at 3 A.M.
//
// The image is the entry: build_entry.py (PIL, offline, deterministic)
// paints entry.png — a broccoli in a barber chair getting its floret
// crown trimmed by a chili-pepper barber inside a fridge at 3 a.m. —
// and this program is the courier that hands the grader a copy of it.
// Nothing here draws, fetches, or invents: it only copies, and it
// refuses rather than hand over a wrong file.
//
// Run it outside the grader like this:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Node 22, standard library only.

import { mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ONE_MIB = 1024 * 1024;
const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = resolve(here, 'entry.png');

let info;
try {
  info = statSync(sourcePath);
} catch {
  throw new Error('entry.png is not beside main.ts yet — run build_entry.py first');
}
if (!info.isFile()) {
  throw new Error('entry.png beside main.ts is not a regular file');
}
if (info.size > ONE_MIB) {
  throw new Error(`entry.png is ${info.size} bytes, over the 1 MiB gate`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
const bytes = readFileSync(sourcePath);
const destPath = join(outDir, 'entry.png');
writeFileSync(destPath, bytes);
if (statSync(destPath).size !== bytes.length) {
  throw new Error('entry.png did not copy whole — refusing to leave a partial output');
}
console.log(`wrote ${destPath} (${bytes.length} bytes)`);
