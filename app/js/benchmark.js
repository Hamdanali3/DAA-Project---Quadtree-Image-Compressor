/**
 * Empirical DAA Complexity Benchmarker
 * Measures worst-case (threshold = 0) execution time & exact operation counts
 * across power-of-two dimensions N = 16, 32, 64, 128, 256, 512
 * comparing Standard Recursive Theta(n log n) vs Summed-Area Table Theta(n).
 */

import { compressImageToQuadtree } from './quadtree.js';

export const BENCHMARK_SIZES = [16, 32, 64, 128, 256, 512];

/**
 * Generates a deterministic high-entropy N×N image where every 2×2 neighborhood
 * has non-zero variance, forcing the true worst-case full 4-ary tree of (4n-1)/3 nodes
 * when threshold = 0.
 */
function generateWorstCaseRGBA(N) {
  const n = N * N;
  const rgba = new Uint8ClampedArray(n * 4);
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      const idx = (y * N + x) * 4;
      rgba[idx] = (x * 73 + y * 137 + ((x ^ y) * 17)) & 255;
      rgba[idx + 1] = (x * 193 + y * 59 + ((x + y) * 31)) & 255;
      rgba[idx + 2] = (x * 41 + y * 211 + ((x * y) & 255)) & 255;
      rgba[idx + 3] = 255;
    }
  }
  return rgba;
}

export async function runComplexityBenchmark(_presetId, onProgress) {
  const results = [];

  for (let idx = 0; idx < BENCHMARK_SIZES.length; idx++) {
    const N = BENCHMARK_SIZES[idx];
    const n = N * N;
    const log4n = Math.round(Math.log2(N)); // log_4(N^2) = log_2(N)
    const rgba = generateWorstCaseRGBA(N);
    const reps = N <= 32 ? 60 : N <= 64 ? 20 : N <= 128 ? 6 : N <= 256 ? 3 : 2;

    // Warmup 1 pass
    compressImageToQuadtree(rgba, N, { threshold: 0, maxDepth: log4n, mode: 'standard' });
    compressImageToQuadtree(rgba, N, { threshold: 0, maxDepth: log4n, mode: 'sat' });

    // Batched timing for Standard mode (eliminates 0.1ms browser timer quantization)
    let stdRes;
    const tStd0 = performance.now();
    for (let r = 0; r < reps; r++) {
      stdRes = compressImageToQuadtree(rgba, N, {
        threshold: 0,
        maxDepth: log4n,
        mode: 'standard'
      });
    }
    const stdMs = (performance.now() - tStd0) / reps;

    // Batched timing for SAT mode
    let satRes;
    const tSat0 = performance.now();
    for (let r = 0; r < reps; r++) {
      satRes = compressImageToQuadtree(rgba, N, {
        threshold: 0,
        maxDepth: log4n,
        mode: 'sat'
      });
    }
    const satMs = (performance.now() - tSat0) / reps;

    const row = {
      N,
      n,
      log4n,
      totalNodes: stdRes.totalNodes,
      stdOps: stdRes.totalOps,
      satOps: satRes.totalOps,
      stdMs,
      satMs,
      theoreticalNLogN: n * (log4n + 1),
      theoreticalN: n,
      speedup: satMs > 0 ? stdMs / satMs : 1
    };
    results.push(row);

    if (onProgress) onProgress(idx + 1, BENCHMARK_SIZES.length, row);
    await new Promise((r) => setTimeout(r, 15));
  }

  return results;
}

export function drawBenchmarkChart(canvas, results, { metric = 'time' } = {}) {
  const dpr = window.devicePixelRatio || 1;
  const width = canvas.clientWidth || 500;
  const height = 270;
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(height * dpr);
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  ctx.fillStyle = '#FFFFFF';
  ctx.fillRect(0, 0, width, height);

  if (!results || results.length === 0) {
    ctx.fillStyle = '#94A3B8';
    ctx.font = '500 13px "Inter", system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Click "Run Worst-Case Benchmark" to measure live curves', width / 2, height / 2);
    return;
  }

  const pad = { top: 28, right: 48, bottom: 44, left: 68 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const stdVals = results.map((r) => (metric === 'time' ? r.stdMs : r.stdOps));
  const satVals = results.map((r) => (metric === 'time' ? r.satMs : r.satOps));
  const maxY = Math.max(...stdVals, ...satVals, 1) * 1.12;
  const maxX = results[results.length - 1].n;

  const mapX = (nVal) => pad.left + (nVal / maxX) * plotW;
  const mapY = (yVal) => pad.top + plotH - (yVal / maxY) * plotH;

  // Horizontal grid lines
  ctx.font = '500 10.5px "JetBrains Mono", ui-monospace, monospace';
  const yTicks = 4;
  for (let i = 0; i <= yTicks; i++) {
    const val = (maxY * i) / yTicks;
    const py = mapY(val);
    ctx.strokeStyle = '#F1F5F9';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.left, py);
    ctx.lineTo(pad.left + plotW, py);
    ctx.stroke();

    ctx.fillStyle = '#64748B';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    const label =
      metric === 'time'
        ? `${val.toFixed(val < 10 ? 1 : 0)} ms`
        : val >= 1e6
        ? `${(val / 1e6).toFixed(1)}M`
        : val >= 1e3
        ? `${(val / 1e3).toFixed(0)}k`
        : `${Math.round(val)}`;
    ctx.fillText(label, pad.left - 8, py);
  }

  // Axes
  ctx.strokeStyle = '#CBD5E1';
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.moveTo(pad.left, pad.top);
  ctx.lineTo(pad.left, pad.top + plotH);
  ctx.lineTo(pad.left + plotW, pad.top + plotH);
  ctx.stroke();

  // X ticks nicely spaced without collision
  ctx.fillStyle = '#64748B';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  ctx.fillText('0', pad.left, pad.top + plotH + 8);
  for (const r of results) {
    if (r.N === 256 || r.N === 512) {
      const px = mapX(r.n);
      ctx.fillText(`${r.N}² (${(r.n / 1000).toFixed(0)}k)`, px, pad.top + plotH + 8);
    }
  }
  ctx.fillStyle = '#475569';
  ctx.font = '600 11px "Inter", system-ui, sans-serif';
  ctx.fillText('Total Pixels n = N² (Worst-Case τ = 0, Full Tree)', pad.left + plotW / 2, height - 14);

  // Dashed theoretical reference curve scaled to final Standard point
  const lastStd = stdVals[stdVals.length - 1];
  const lastNLogN = results[results.length - 1].theoreticalNLogN;
  const scaleTheory = lastNLogN > 0 ? lastStd / lastNLogN : 0;

  ctx.save();
  ctx.strokeStyle = 'rgba(37, 99, 235, 0.35)';
  ctx.lineWidth = 1.6;
  ctx.setLineDash([5, 4]);
  ctx.beginPath();
  results.forEach((r, idx) => {
    const px = mapX(r.n);
    const py = mapY(r.theoreticalNLogN * scaleTheory);
    if (idx === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  });
  ctx.stroke();
  ctx.restore();

  // Plot helper
  function plotSeries(values, color) {
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    results.forEach((r, idx) => {
      const px = mapX(r.n);
      const py = mapY(values[idx]);
      if (idx === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.stroke();

    results.forEach((r, idx) => {
      const px = mapX(r.n);
      const py = mapY(values[idx]);
      ctx.beginPath();
      ctx.arc(px, py, 4, 0, Math.PI * 2);
      ctx.fillStyle = '#FFFFFF';
      ctx.fill();
      ctx.lineWidth = 2.2;
      ctx.strokeStyle = color;
      ctx.stroke();
    });
  }

  plotSeries(stdVals, '#2563EB');
  plotSeries(satVals, '#059669');

  // Compact inline legend top-left inside plot
  const lx = pad.left + 12;
  const ly = pad.top + 8;
  ctx.font = '600 11px "Inter", system-ui, sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';

  const items = [
    { color: '#2563EB', label: 'Standard Recursive Θ(n log n)', dashed: false },
    { color: '#059669', label: 'Prefix-Sum SAT Θ(n)', dashed: false },
    { color: 'rgba(37, 99, 235, 0.55)', label: 'Theoretical c · n log₄ n fit', dashed: true }
  ];

  items.forEach((item, i) => {
    const y = ly + i * 17;
    ctx.save();
    ctx.strokeStyle = item.color;
    ctx.lineWidth = 2.2;
    if (item.dashed) ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(lx, y);
    ctx.lineTo(lx + 18, y);
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = '#334155';
    ctx.fillText(item.label, lx + 24, y);
  });
}
