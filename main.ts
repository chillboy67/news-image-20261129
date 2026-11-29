// news-image-20261129 — entry program for the make.fun news-image contest.
//
// The front page is drawn ahead of time by draw.py and bundled in this
// repository as entry.png; this program just places a copy of it at the
// output path the grader reads. Node 22, standard library only, no
// network, no randomness: the same bundled bytes go out on every run,
// so the grader's two runs write identical files.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

function repoRoot(): string {
  return fileURLToPath(new URL(".", import.meta.url));
}

function outputPath(): string {
  const dir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  return join(dir, "entry.png");
}

function main(): void {
  const bundled = join(repoRoot(), "entry.png");
  const bytes = readFileSync(bundled);
  if (bytes.length === 0) {
    throw new Error("bundled entry.png is empty");
  }
  const target = outputPath();
  mkdirSync(dirname(target), { recursive: true });
  writeFileSync(target, bytes);
  // Read back what was written: the copy must be byte-identical, or
  // the run has failed loudly instead of handing the grader a bad file.
  const written = readFileSync(target);
  if (!written.equals(bytes)) {
    throw new Error("output does not match the bundled image");
  }
}

main();
