// Entry program for the make.fun competition news-image-20261203
// ("Sum up 3 December's world news in one image"), written for this entry.
//
// The picture is the whole entry: entry.png, a broadsheet front page that
// sums up Thursday 3 December 2026, drawn beforehand by make_image.py from
// the story slate in stories.json. This program's only job is to deliver
// those exact bytes to the grader's output folder, unchanged, so the two
// grading runs produce identical files and the judge sees the page as drawn.
//
// It runs on Node 22 with the standard library only and no network.
// Locally, MAKEFUN_OUTPUT_DIR stands in for the grader's /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync } from "node:fs";
import { join } from "node:path";

const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(targetDir, "entry.png");

copyFileSync(new URL("./entry.png", import.meta.url), target);

// A quiet sanity note on stderr: the gate accepts at most 1 MiB and
// 1024x1024 pixels, and this page is drawn at exactly 1024x1024.
const bytes = statSync(target).size;
if (bytes > 1_048_576) {
  console.error(`entry.png is ${bytes} bytes, over the 1 MiB gate cap`);
}
