/**
 * QuadStudio Core Engine — Region Quadtree Data Structure & Algorithms
 *
 * Implements:
 * 1. Standard Recursive Quadtree Decomposition:
 *    Recurrence (worst case): T(n) = 4T(n/4) + c*n  =>  Theta(n log n)
 * 2. Summed-Area Table (Integral Image) Optimized Quadtree:
 *    Preprocessing: Theta(n), Recurrence: T_opt(n) = 4T_opt(n/4) + c => Theta(n)
 * 3. Preorder Binary .qtree Codec (Encode & Decode)
 * 4. PSNR / MSE Image Quality Metrics & Level-by-Level Instrumentation
 */

export class QuadNode {
  constructor(x, y, size, depth, r, g, b, error) {
    this.x = x;
    this.y = y;
    this.size = size;
    this.depth = depth;
    this.r = r;
    this.g = g;
    this.b = b;
    this.error = error;
    this.isLeaf = true;
    this.children = null; // [NW, NE, SW, SE] when internal
  }
}

/**
 * Build 6 2D prefix-sum (Summed-Area) tables for R, G, B, R^2, G^2, B^2.
 * Time Complexity: Theta(n) where n = N^2.
 * Space Complexity: Theta(n) (6 * (N+1)^2 Float64 entries).
 */
export function buildSummedAreaTables(rgba, N) {
  const stride = N + 1;
  const len = stride * stride;
  const sR = new Uint32Array(len);
  const sG = new Uint32Array(len);
  const sB = new Uint32Array(len);
  const sR2 = new Float64Array(len);
  const sG2 = new Float64Array(len);
  const sB2 = new Float64Array(len);

  for (let y = 1; y <= N; y++) {
    let rowR = 0, rowG = 0, rowB = 0;
    let rowR2 = 0, rowG2 = 0, rowB2 = 0;
    const rowOff = y * stride;
    const prevOff = (y - 1) * stride;
    const imgRowOff = (y - 1) * N;

    for (let x = 1; x <= N; x++) {
      const idx = (imgRowOff + (x - 1)) * 4;
      const r = rgba[idx];
      const g = rgba[idx + 1];
      const b = rgba[idx + 2];

      rowR += r;
      rowG += g;
      rowB += b;
      rowR2 += r * r;
      rowG2 += g * g;
      rowB2 += b * b;

      const cur = rowOff + x;
      const up = prevOff + x;
      sR[cur] = sR[up] + rowR;
      sG[cur] = sG[up] + rowG;
      sB[cur] = sB[up] + rowB;
      sR2[cur] = sR2[up] + rowR2;
      sG2[cur] = sG2[up] + rowG2;
      sB2[cur] = sB2[up] + rowB2;
    }
  }

  return { stride, sR, sG, sB, sR2, sG2, sB2, buildOps: N * N };
}

function querySAT(table, stride, x, y, size) {
  const x2 = x + size;
  const y2 = y + size;
  return (
    table[y2 * stride + x2] -
    table[y * stride + x2] -
    table[y2 * stride + x] +
    table[y * stride + x]
  );
}

function computeStatsStandard(rgba, N, x, y, size) {
  let sumR = 0, sumG = 0, sumB = 0;
  let sumR2 = 0, sumG2 = 0, sumB2 = 0;
  const count = size * size;

  for (let py = y; py < y + size; py++) {
    let idx = (py * N + x) * 4;
    for (let px = 0; px < size; px++) {
      const r = rgba[idx];
      const g = rgba[idx + 1];
      const b = rgba[idx + 2];
      sumR += r;
      sumG += g;
      sumB += b;
      sumR2 += r * r;
      sumG2 += g * g;
      sumB2 += b * b;
      idx += 4;
    }
  }

  const meanR = sumR / count;
  const meanG = sumG / count;
  const meanB = sumB / count;
  const varR = Math.max(0, sumR2 / count - meanR * meanR);
  const varG = Math.max(0, sumG2 / count - meanG * meanG);
  const varB = Math.max(0, sumB2 / count - meanB * meanB);
  const mse = (varR + varG + varB) / 3;
  return {
    r: Math.round(meanR),
    g: Math.round(meanG),
    b: Math.round(meanB),
    rmse: Math.sqrt(mse),
    ops: count
  };
}

function computeStatsSAT(sat, x, y, size) {
  const count = size * size;
  const { stride, sR, sG, sB, sR2, sG2, sB2 } = sat;

  const sumR = querySAT(sR, stride, x, y, size);
  const sumG = querySAT(sG, stride, x, y, size);
  const sumB = querySAT(sB, stride, x, y, size);
  const sumR2 = querySAT(sR2, stride, x, y, size);
  const sumG2 = querySAT(sG2, stride, x, y, size);
  const sumB2 = querySAT(sB2, stride, x, y, size);

  const meanR = sumR / count;
  const meanG = sumG / count;
  const meanB = sumB / count;
  const varR = Math.max(0, sumR2 / count - meanR * meanR);
  const varG = Math.max(0, sumG2 / count - meanG * meanG);
  const varB = Math.max(0, sumB2 / count - meanB * meanB);
  const mse = (varR + varG + varB) / 3;

  return {
    r: Math.round(meanR),
    g: Math.round(meanG),
    b: Math.round(meanB),
    rmse: Math.sqrt(mse),
    ops: 1
  };
}

/**
 * Build a Region Quadtree using either 'standard' (Theta(n log n)) or 'sat' (Theta(n)) mode.
 */
export function compressImageToQuadtree(rgba, N, { threshold = 18, maxDepth = 9, mode = 'standard' } = {}) {
  const t0 = performance.now();
  const maxPossibleDepth = Math.round(Math.log2(N));
  const clampedMaxDepth = Math.min(maxDepth, maxPossibleDepth);

  let sat = null;
  let preprocessingOps = 0;
  let satTimeMs = 0;

  if (mode === 'sat') {
    const tSat0 = performance.now();
    sat = buildSummedAreaTables(rgba, N);
    satTimeMs = performance.now() - tSat0;
    preprocessingOps = sat.buildOps;
  }

  const levelStats = Array.from({ length: maxPossibleDepth + 1 }, (_, d) => ({
    depth: d,
    nodes: 0,
    leaves: 0,
    internal: 0,
    ops: 0,
    maxTheoreticalNodes: Math.pow(4, d),
    blockSize: N / Math.pow(2, d)
  }));

  let totalNodes = 0;
  let leafCount = 0;
  let internalCount = 0;
  let maxDepthReached = 0;
  let recursionOps = 0;

  function build(x, y, size, depth) {
    const stats =
      mode === 'sat'
        ? computeStatsSAT(sat, x, y, size)
        : computeStatsStandard(rgba, N, x, y, size);

    totalNodes++;
    recursionOps += stats.ops;
    if (depth > maxDepthReached) maxDepthReached = depth;

    const lvl = levelStats[depth];
    lvl.nodes++;
    lvl.ops += stats.ops;

    const node = new QuadNode(x, y, size, depth, stats.r, stats.g, stats.b, stats.rmse);

    if (size === 1 || depth >= clampedMaxDepth || stats.rmse <= threshold) {
      node.isLeaf = true;
      leafCount++;
      lvl.leaves++;
      return node;
    }

    node.isLeaf = false;
    internalCount++;
    lvl.internal++;
    const half = size >> 1;

    node.children = [
      build(x, y, half, depth + 1),               // NW
      build(x + half, y, half, depth + 1),        // NE
      build(x, y + half, half, depth + 1),        // SW
      build(x + half, y + half, half, depth + 1)  // SE
    ];

    return node;
  }

  const root = build(0, 0, N, 0);
  const buildTimeMs = performance.now() - t0;

  // Compact binary .qtree byte estimate: 10-byte header + ceil(totalNodes/8) topology bits + 3 bytes/leaf
  const rawBytes = N * N * 3;
  const qtreeBytes = 10 + Math.ceil(totalNodes / 8) + leafCount * 3;
  const compressionRatio = rawBytes / qtreeBytes;
  const spaceSavingsPct = (1 - qtreeBytes / rawBytes) * 100;

  return {
    root,
    N,
    totalPixels: N * N,
    mode,
    threshold,
    maxDepth: clampedMaxDepth,
    maxPossibleDepth,
    totalNodes,
    leafCount,
    internalCount,
    maxDepthReached,
    maxPossibleNodes: Math.floor((4 * N * N - 1) / 3),
    preprocessingOps,
    recursionOps,
    totalOps: preprocessingOps + recursionOps,
    satTimeMs,
    buildTimeMs,
    rawBytes,
    qtreeBytes,
    compressionRatio,
    spaceSavingsPct,
    levelStats: levelStats.slice(0, maxDepthReached + 1)
  };
}

/**
 * Render the Quadtree into a Uint8ClampedArray RGBA buffer (optionally up to renderDepth for animation).
 */
export function renderQuadtreeToRGBA(root, N, { renderDepth = Infinity } = {}) {
  const out = new Uint8ClampedArray(N * N * 4);

  function fillNode(node) {
    if (node.isLeaf || node.depth >= renderDepth || !node.children) {
      const { x, y, size, r, g, b } = node;
      for (let py = y; py < y + size; py++) {
        let idx = (py * N + x) * 4;
        for (let px = 0; px < size; px++) {
          out[idx] = r;
          out[idx + 1] = g;
          out[idx + 2] = b;
          out[idx + 3] = 255;
          idx += 4;
        }
      }
      return;
    }
    for (let i = 0; i < 4; i++) {
      fillNode(node.children[i]);
    }
  }

  fillNode(root);
  return out;
}

/**
 * Draw crisp quadrant borders onto a Canvas 2D context.
 */
export function drawQuadtreeGrid(ctx, root, scale, { renderDepth = Infinity, strokeStyle = 'rgba(15, 23, 42, 0.34)' } = {}) {
  ctx.save();
  ctx.strokeStyle = strokeStyle;
  ctx.lineWidth = 1;
  ctx.beginPath();

  function trace(node) {
    if (node.isLeaf || node.depth >= renderDepth || !node.children) {
      if (node.size * scale >= 3) {
        const x = Math.round(node.x * scale) + 0.5;
        const y = Math.round(node.y * scale) + 0.5;
        const s = Math.round(node.size * scale);
        ctx.rect(x, y, s, s);
      }
      return;
    }
    for (let i = 0; i < 4; i++) trace(node.children[i]);
  }

  trace(root);
  ctx.stroke();
  ctx.restore();
}

/**
 * Find the leaf QuadNode containing pixel (px, py) in O(log_4 n) time.
 */
export function findLeafAtPoint(root, px, py, maxRenderDepth = Infinity) {
  let node = root;
  while (node && !node.isLeaf && node.depth < maxRenderDepth && node.children) {
    const half = node.size >> 1;
    const isEast = px >= node.x + half ? 1 : 0;
    const isSouth = py >= node.y + half ? 2 : 0;
    node = node.children[isSouth + isEast];
  }
  return node;
}

/**
 * Compute Peak Signal-to-Noise Ratio (PSNR) and MSE between original and compressed RGBA buffers.
 */
export function computePSNR(origRGBA, compRGBA) {
  const numPixels = origRGBA.length / 4;
  let sumSq = 0;
  for (let i = 0; i < origRGBA.length; i += 4) {
    const dr = origRGBA[i] - compRGBA[i];
    const dg = origRGBA[i + 1] - compRGBA[i + 1];
    const db = origRGBA[i + 2] - compRGBA[i + 2];
    sumSq += dr * dr + dg * dg + db * db;
  }
  const mse = sumSq / (numPixels * 3);
  if (mse === 0) return { mse: 0, psnr: Infinity };
  const psnr = 10 * Math.log10((255 * 255) / mse);
  return { mse, psnr };
}

/**
 * Serialize Quadtree into compact binary .qtree ArrayBuffer.
 * Format:
 *   [0..3]  ASCII 'QTRE'
 *   [4..5]  Uint16 N (big-endian)
 *   [6..9]  Uint32 totalNodes (big-endian)
 *   [10..13] Uint32 leafCount (big-endian)
 *   [14 .. 14 + ceil(totalNodes/8) - 1] Preorder bit-packed topology (1=leaf, 0=internal)
 *   [remaining] 3 * leafCount RGB bytes in preorder leaf order
 */
export function encodeQTreeBinary(result) {
  const { root, N, totalNodes, leafCount } = result;
  const topoBytesLen = Math.ceil(totalNodes / 8);
  const headerLen = 14;
  const totalBytes = headerLen + topoBytesLen + leafCount * 3;
  const buffer = new ArrayBuffer(totalBytes);
  const view = new DataView(buffer);
  const bytes = new Uint8Array(buffer);

  // Magic 'QTRE'
  bytes[0] = 0x51;
  bytes[1] = 0x54;
  bytes[2] = 0x52;
  bytes[3] = 0x45;
  view.setUint16(4, N, false);
  view.setUint32(6, totalNodes, false);
  view.setUint32(10, leafCount, false);

  let bitIdx = 0;
  let colorOffset = headerLen + topoBytesLen;

  function visit(node) {
    const bytePos = headerLen + (bitIdx >> 3);
    const bitPos = 7 - (bitIdx & 7);
    if (node.isLeaf) {
      bytes[bytePos] |= 1 << bitPos;
      bytes[colorOffset++] = node.r;
      bytes[colorOffset++] = node.g;
      bytes[colorOffset++] = node.b;
      bitIdx++;
    } else {
      bitIdx++;
      for (let i = 0; i < 4; i++) visit(node.children[i]);
    }
  }

  visit(root);
  return buffer;
}

/**
 * Decode a compact binary .qtree ArrayBuffer back into a QuadNode tree & metadata.
 */
export function decodeQTreeBinary(arrayBuffer) {
  const view = new DataView(arrayBuffer);
  const bytes = new Uint8Array(arrayBuffer);
  if (bytes[0] !== 0x51 || bytes[1] !== 0x54 || bytes[2] !== 0x52 || bytes[3] !== 0x45) {
    throw new Error('Invalid .qtree file signature.');
  }

  const N = view.getUint16(4, false);
  const totalNodes = view.getUint32(6, false);
  const leafCount = view.getUint32(10, false);
  const headerLen = 14;
  const topoBytesLen = Math.ceil(totalNodes / 8);

  let bitIdx = 0;
  let colorOffset = headerLen + topoBytesLen;
  let maxDepthReached = 0;
  const maxPossibleDepth = Math.round(Math.log2(N));
  const levelStats = Array.from({ length: maxPossibleDepth + 1 }, (_, d) => ({
    depth: d,
    nodes: 0,
    leaves: 0,
    internal: 0,
    ops: 0,
    maxTheoreticalNodes: Math.pow(4, d),
    blockSize: N / Math.pow(2, d)
  }));

  function rebuild(x, y, size, depth) {
    const bytePos = headerLen + (bitIdx >> 3);
    const bitPos = 7 - (bitIdx & 7);
    const isLeaf = ((bytes[bytePos] >> bitPos) & 1) === 1;
    bitIdx++;

    if (depth > maxDepthReached) maxDepthReached = depth;
    const lvl = levelStats[depth];
    lvl.nodes++;
    lvl.ops++;

    if (isLeaf) {
      const r = bytes[colorOffset++];
      const g = bytes[colorOffset++];
      const b = bytes[colorOffset++];
      lvl.leaves++;
      return new QuadNode(x, y, size, depth, r, g, b, 0);
    }

    lvl.internal++;
    const half = size >> 1;
    const nw = rebuild(x, y, half, depth + 1);
    const ne = rebuild(x + half, y, half, depth + 1);
    const sw = rebuild(x, y + half, half, depth + 1);
    const se = rebuild(x + half, y + half, half, depth + 1);
    const node = new QuadNode(
      x,
      y,
      size,
      depth,
      Math.round((nw.r + ne.r + sw.r + se.r) / 4),
      Math.round((nw.g + ne.g + sw.g + se.g) / 4),
      Math.round((nw.b + ne.b + sw.b + se.b) / 4),
      0
    );
    node.isLeaf = false;
    node.children = [nw, ne, sw, se];
    return node;
  }

  const root = rebuild(0, 0, N, 0);
  const rawBytes = N * N * 3;
  const qtreeBytes = arrayBuffer.byteLength;
  return {
    root,
    N,
    totalPixels: N * N,
    mode: 'decoded',
    threshold: 0,
    maxDepth: maxDepthReached,
    maxPossibleDepth,
    totalNodes,
    leafCount,
    internalCount: totalNodes - leafCount,
    maxDepthReached,
    maxPossibleNodes: Math.floor((4 * N * N - 1) / 3),
    preprocessingOps: 0,
    recursionOps: totalNodes,
    totalOps: totalNodes,
    satTimeMs: 0,
    buildTimeMs: 0,
    rawBytes,
    qtreeBytes,
    compressionRatio: rawBytes / qtreeBytes,
    spaceSavingsPct: (1 - qtreeBytes / rawBytes) * 100,
    levelStats: levelStats.slice(0, maxDepthReached + 1)
  };
}
