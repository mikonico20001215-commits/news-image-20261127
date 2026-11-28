// main.ts — news-image-20261127 entry program (Node 22, stdlib only).
//
// Reads the pre-rendered front page (entry.png, stored beside this file),
// validates that it is a whole, well-formed PNG of exactly 1024x1024 pixels
// and at most 1 MiB, then writes it byte-for-byte to /output/entry.png
// (or $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set, for local
// testing). The copy is read back and compared byte-for-byte; any mismatch
// is a hard failure. No network, no dependencies, fully deterministic:
// two runs write identical bytes.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const MAX_BYTES = 1024 * 1024;

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function readPngDimensions(buf: Buffer): { width: number; height: number } {
  if (buf.length < 8 || !buf.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail("entry.png is not a PNG (bad signature)");
  }
  // First chunk must be IHDR: 4-byte length, "IHDR", 13 bytes of data.
  if (buf.length < 33) fail("entry.png is too short to contain an IHDR chunk");
  const length = buf.readUInt32BE(8);
  const type = buf.toString("latin1", 12, 16);
  if (type !== "IHDR" || length !== 13) {
    fail(`entry.png first chunk is not IHDR (got ${type}, length ${length})`);
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  return { width, height };
}

function hasValidIend(buf: Buffer): boolean {
  // A whole PNG ends with an IEND chunk: 00 00 00 00 49 45 4e 44 ae 42 60 82
  const IEND = Buffer.from([
    0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
  ]);
  return buf.length >= 12 && buf.subarray(buf.length - 12).equals(IEND);
}

// CRC-32 (IEEE) table, built once at load.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

// Walk the whole chunk chain: every chunk must fit inside the file, carry
// a correct CRC, and the chain must end exactly at IEND with no trailing
// bytes. A truncated or spliced file fails here even if its IHDR and IEND
// look fine on their own.
function validateChunkChain(buf: Buffer): void {
  let offset = 8;
  let seenIdat = false;
  let seenIend = false;
  while (offset + 8 <= buf.length) {
    const length = buf.readUInt32BE(offset);
    const type = buf.toString("latin1", offset + 4, offset + 8);
    const dataEnd = offset + 8 + length;
    const chunkEnd = dataEnd + 4;
    if (chunkEnd > buf.length) {
      fail(`PNG chunk ${type} at offset ${offset} runs past end of file`);
    }
    const storedCrc = buf.readUInt32BE(dataEnd);
    const computed = crc32(buf.subarray(offset + 4, dataEnd));
    if (storedCrc !== computed) {
      fail(`PNG chunk ${type} at offset ${offset} has a bad CRC`);
    }
    if (type === "IDAT") seenIdat = true;
    if (type === "IEND") {
      if (length !== 0) fail("IEND chunk must be empty");
      if (chunkEnd !== buf.length) fail("trailing bytes after IEND chunk");
      seenIend = true;
      break;
    }
    offset = chunkEnd;
  }
  if (!seenIend) fail("PNG has no IEND chunk");
  if (!seenIdat) fail("PNG has no IDAT chunk (no image data)");
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(here, "entry.png");
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  const outPath = join(outDir, "entry.png");

  let png: Buffer;
  try {
    png = readFileSync(sourcePath);
  } catch {
    fail(`cannot read ${sourcePath}`);
  }

  if (png!.length > MAX_BYTES) {
    fail(`entry.png is ${png!.length} bytes, over the 1 MiB limit`);
  }
  const { width, height } = readPngDimensions(png!);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    fail(`entry.png is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
  }
  // IHDR layout: width(4) height(4) bit depth(1) colour type(1) ...
  const bitDepth = png!.readUInt8(24);
  const colourType = png!.readUInt8(25);
  if (bitDepth !== 8 || (colourType !== 2 && colourType !== 6)) {
    fail(`entry.png has unexpected IHDR bit depth ${bitDepth} / colour type ${colourType}`);
  }
  validateChunkChain(png!);
  if (!hasValidIend(png!)) {
    fail("entry.png has no valid IEND trailer");
  }

  mkdirSync(outDir, { recursive: true });
  writeFileSync(outPath, png!);

  // Read the copy back and refuse to report success if it differs.
  const back = readFileSync(outPath);
  if (!back.equals(png!)) {
    fail("written entry.png differs from the source image");
  }

  console.log(`wrote ${outPath} (${png!.length} bytes, ${width}x${height})`);
}

main();
