// news-image-20261205 entry program.
//
// The picture for this entry is the entry.png sitting next to this file
// (rendered by render.py in this repo). Running the program copies that
// file into the output directory - /output inside the grader, or
// $MAKEFUN_OUTPUT_DIR when run locally:
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// After copying, the program sanity-checks the picture against the
// competition gate (at most 1 MiB, at most 1024x1024 pixels, PNG or
// JPEG) and prints one line per broken limit to stderr. The copy
// happens either way; the warnings just let a local run catch an
// oversized picture before it is submitted. Node standard library only.

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_EDGE = 1024; // pixels, both axes

const source = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

copyFileSync(source, join(outDir, "entry.png"));

for (const problem of gateProblems(source)) {
  console.error(`entry.png: ${problem}`);
}

/** Every gate limit the picture at `file` breaks; empty when it fits. */
function gateProblems(file: URL): string[] {
  const problems: string[] = [];
  const bytes = statSync(file).size;
  if (bytes > MAX_BYTES) {
    problems.push(`is ${bytes} bytes, over the ${MAX_BYTES}-byte cap`);
  }

  // Only the header is needed to learn the pixel size; read a bounded
  // prefix so a huge file cannot blow up memory here.
  const head = readFileSync(file).subarray(0, 4 * 1024 * 1024);
  const size = pixelSize(head);
  if (size === null) {
    problems.push("is not a PNG or JPEG whose dimensions can be read");
  } else if (size.width > MAX_EDGE || size.height > MAX_EDGE) {
    problems.push(
      `is ${size.width}x${size.height} pixels, over the ${MAX_EDGE}x${MAX_EDGE} cap`,
    );
  } else if (size.width < 1 || size.height < 1) {
    problems.push(`has impossible dimensions ${size.width}x${size.height}`);
  }
  return problems;
}

/** Width/height from a PNG IHDR chunk or a JPEG frame header, else null. */
function pixelSize(buf: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number) => (buf[at]! << 8) | buf[at + 1]!;
  const u32 = (at: number) =>
    ((buf[at]! << 24) | (buf[at + 1]! << 16) | (buf[at + 2]! << 8) | buf[at + 3]!) >>> 0;

  // PNG: 8-byte signature, then the IHDR chunk carries width/height
  // as big-endian u32s at offsets 16 and 20.
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (
    buf.length >= 24 &&
    pngSig.every((b, i) => buf[i] === b) &&
    String.fromCharCode(...buf.subarray(12, 16)) === "IHDR"
  ) {
    return { width: u32(16), height: u32(20) };
  }

  // JPEG: starts FF D8 FF; walk the marker segments until a start-of-
  // frame marker (C0-CF except C4, C8, CC) whose payload holds the
  // frame height and width.
  if (buf.length < 3 || buf[0] !== 0xff || buf[1] !== 0xd8 || buf[2] !== 0xff) {
    return null;
  }
  let at = 2;
  while (at + 9 <= buf.length && buf[at] === 0xff) {
    const marker = buf[at + 1]!;
    if (marker === 0xff) {
      at += 1; // padding byte before a real marker
      continue;
    }
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      at += 2; // standalone markers carry no payload
      continue;
    }
    const segLen = u16(at + 2);
    const isFrame =
      marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isFrame) {
      return { width: u16(at + 7), height: u16(at + 5) };
    }
    if (segLen < 2) return null;
    at += 2 + segLen;
  }
  return null;
}
