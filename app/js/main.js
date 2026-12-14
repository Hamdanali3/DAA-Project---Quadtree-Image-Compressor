import {
  compressImageToQuadtree,
  renderQuadtreeToRGBA,
  drawQuadtreeGrid,
  findLeafAtPoint,
  computePSNR,
  encodeQTreeBinary,
  decodeQTreeBinary
} from './quadtree.js';
import { SAMPLE_PRESETS, renderSampleImage } from './samples.js';
import { drawQuadtreeDiagram, renderLevelBreakdownTable } from './treeVisualizer.js';
import { runComplexityBenchmark, drawBenchmarkChart } from './benchmark.js';

const state = {
  presetId: 'alpine-sunset',
  sourceName: 'Alpine Dusk',
  uploadedImage: null,
  decodedFromFile: false,
  N: 512,
  mode: 'standard', // 'standard' | 'sat'
  threshold: 18,
  maxDepth: 9,
  showGrid: true,
  splitWipe: true,
  wipeRatio: 0.44,
  origRGBA: null,
  compRGBA: null,
  result: null,
  psnrInfo: null,
  hoverNode: null,
  animTimer: null,
  animDepth: Infinity,
  benchResults: null
};

// DOM references
const els = {
  navTabs: document.querySelectorAll('.nav-tab'),
  tabPanels: document.querySelectorAll('.tab-panel'),
  modePill: document.getElementById('modeComplexityPill'),
  activeSourceTag: document.getElementById('activeSourceTag'),
  presetGrid: document.getElementById('presetGrid'),
  uploadZone: document.getElementById('uploadZone'),
  fileInput: document.getElementById('fileInput'),
  resBtns: document.querySelectorAll('[data-res]'),
  modeBtns: document.querySelectorAll('[data-mode]'),
  thresholdSlider: document.getElementById('thresholdSlider'),
  thresholdVal: document.getElementById('thresholdVal'),
  depthSlider: document.getElementById('depthSlider'),
  depthVal: document.getElementById('depthVal'),
  depthMaxHint: document.getElementById('depthMaxHint'),
  gridToggle: document.getElementById('gridToggle'),
  wipeToggle: document.getElementById('wipeToggle'),
  animateBtn: document.getElementById('animateBtn'),
  exportPngBtn: document.getElementById('exportPngBtn'),
  exportQtreeBtn: document.getElementById('exportQtreeBtn'),
  stageTitle: document.getElementById('stageTitle'),
  animDepthBadge: document.getElementById('animDepthBadge'),
  psnrBadge: document.getElementById('psnrBadge'),
  sizeBadge: document.getElementById('sizeBadge'),
  canvasFrame: document.getElementById('canvasFrame'),
  origCanvas: document.getElementById('origCanvas'),
  compCanvas: document.getElementById('compCanvas'),
  overlayCanvas: document.getElementById('overlayCanvas'),
  labelLeft: document.getElementById('labelLeft'),
  labelRight: document.getElementById('labelRight'),
  wipeDivider: document.getElementById('wipeDivider'),
  hoverHud: document.getElementById('hoverHud'),
  kpiRatio: document.getElementById('kpiRatio'),
  kpiSavings: document.getElementById('kpiSavings'),
  kpiLeaves: document.getElementById('kpiLeaves'),
  kpiPixels: document.getElementById('kpiPixels'),
  kpiNodes: document.getElementById('kpiNodes'),
  kpiMaxNodes: document.getElementById('kpiMaxNodes'),
  kpiPsnr: document.getElementById('kpiPsnr'),
  kpiMse: document.getElementById('kpiMse'),
  kpiTime: document.getElementById('kpiTime'),
  kpiOps: document.getElementById('kpiOps'),
  inspRecurrence: document.getElementById('inspRecurrence'),
  inspTimeBound: document.getElementById('inspTimeBound'),
  inspSpaceBound: document.getElementById('inspSpaceBound'),
  inspObsOps: document.getElementById('inspObsOps'),
  treeCanvas: document.getElementById('treeCanvas'),
  levelTableBody: document.getElementById('levelTableBody'),
  runBenchBtn: document.getElementById('runBenchBtn'),
  benchStatus: document.getElementById('benchStatus'),
  benchTimeCanvas: document.getElementById('benchTimeCanvas'),
  benchOpsCanvas: document.getElementById('benchOpsCanvas'),
  benchTableBody: document.getElementById('benchTableBody')
};

function formatKB(bytes) {
  return bytes < 1024 ? `${bytes} B` : `${(bytes / 1024).toFixed(1)} KB`;
}

function initPresets() {
  els.presetGrid.innerHTML = '';
  for (const preset of SAMPLE_PRESETS) {
    const btn = document.createElement('button');
    btn.className = `preset-btn ${preset.id === state.presetId ? 'active' : ''}`;
    btn.dataset.preset = preset.id;
    btn.title = preset.desc;
    btn.innerHTML = `<span class="p-name">${preset.name}</span><span class="p-tag">${preset.tag}</span>`;
    btn.addEventListener('click', () => {
      state.presetId = preset.id;
      state.sourceName = preset.name;
      state.uploadedImage = null;
      state.decodedFromFile = false;
      updatePresetSelection();
      loadSourceAndCompress();
    });
    els.presetGrid.appendChild(btn);
  }
}

function updatePresetSelection() {
  document.querySelectorAll('.preset-btn').forEach((b) => {
    b.classList.toggle('active', !state.uploadedImage && !state.decodedFromFile && b.dataset.preset === state.presetId);
  });
}

function extractImageRGBA(img, N) {
  const c = document.createElement('canvas');
  c.width = N;
  c.height = N;
  const ctx = c.getContext('2d');
  // Center-crop square for clean power-of-2 Quadtree subdivision
  const side = Math.min(img.naturalWidth || img.width, img.naturalHeight || img.height);
  const sx = ((img.naturalWidth || img.width) - side) / 2;
  const sy = ((img.naturalHeight || img.height) - side) / 2;
  ctx.drawImage(img, sx, sy, side, side, 0, 0, N, N);
  return ctx.getImageData(0, 0, N, N).data;
}

function stopAnimation() {
  if (state.animTimer) {
    clearInterval(state.animTimer);
    state.animTimer = null;
  }
  state.animDepth = Infinity;
  els.animDepthBadge.style.display = 'none';
  els.animateBtn.textContent = '▶ Animate Level-by-Level Build';
}

function loadSourceAndCompress() {
  stopAnimation();
  const N = state.N;
  const maxLog = Math.round(Math.log2(N));
  els.depthSlider.max = String(maxLog);
  if (state.maxDepth > maxLog) {
    state.maxDepth = maxLog;
    els.depthSlider.value = String(maxLog);
  }
  els.depthVal.textContent = String(state.maxDepth);
  els.depthMaxHint.textContent = `${maxLog} (1×1 px)`;
  els.activeSourceTag.textContent = `${N}×${N}`;

  if (state.uploadedImage) {
    state.origRGBA = extractImageRGBA(state.uploadedImage, N);
  } else {
    state.origRGBA = renderSampleImage(state.presetId, N);
  }

  runCompression();
}

function runCompression() {
  if (!state.origRGBA) return;
  const N = state.N;

  state.result = compressImageToQuadtree(state.origRGBA, N, {
    threshold: state.threshold,
    maxDepth: state.maxDepth,
    mode: state.mode
  });

  state.compRGBA = renderQuadtreeToRGBA(state.result.root, N);
  state.psnrInfo = computePSNR(state.origRGBA, state.compRGBA);

  drawOriginalCanvas();
  drawCompressedCanvas(Infinity);
  updateWipeLayout();
  updateMetricsUI();
  updateInspectorUI();
}

function drawOriginalCanvas() {
  const N = state.N;
  els.origCanvas.width = N;
  els.origCanvas.height = N;
  const ctx = els.origCanvas.getContext('2d');
  const imgData = new ImageData(new Uint8ClampedArray(state.origRGBA), N, N);
  ctx.putImageData(imgData, 0, 0);
}

function drawCompressedCanvas(renderDepth = Infinity) {
  if (!state.result) return;
  const N = state.N;
  els.compCanvas.width = N;
  els.compCanvas.height = N;
  const ctx = els.compCanvas.getContext('2d');

  const rgba =
    renderDepth === Infinity
      ? state.compRGBA
      : renderQuadtreeToRGBA(state.result.root, N, { renderDepth });
  const imgData = new ImageData(new Uint8ClampedArray(rgba), N, N);
  ctx.putImageData(imgData, 0, 0);

  if (state.showGrid) {
    drawQuadtreeGrid(ctx, state.result.root, 1, { renderDepth });
  }
}

function drawHoverOverlay() {
  const N = state.N;
  els.overlayCanvas.width = N;
  els.overlayCanvas.height = N;
  const ctx = els.overlayCanvas.getContext('2d');
  ctx.clearRect(0, 0, N, N);

  const node = state.hoverNode;
  if (!node) return;

  ctx.save();
  ctx.strokeStyle = '#FACC15';
  ctx.lineWidth = Math.max(2, N / 256);
  ctx.strokeRect(node.x + 0.5, node.y + 0.5, Math.max(1, node.size - 1), Math.max(1, node.size - 1));
  ctx.fillStyle = 'rgba(250, 204, 21, 0.16)';
  ctx.fillRect(node.x, node.y, node.size, node.size);
  ctx.restore();
}

function updateWipeLayout() {
  if (state.splitWipe && !state.decodedFromFile) {
    const pct = Math.round(state.wipeRatio * 1000) / 10;
    els.origCanvas.style.display = 'block';
    els.origCanvas.style.clipPath = `inset(0 ${100 - pct}% 0 0)`;
    els.wipeDivider.style.display = 'block';
    els.wipeDivider.style.left = `${pct}%`;
    els.labelLeft.style.display = 'block';
    els.labelRight.style.display = 'block';
  } else {
    els.origCanvas.style.display = 'none';
    els.wipeDivider.style.display = 'none';
    els.labelLeft.style.display = 'none';
    els.labelRight.style.display = 'block';
  }
}

function updateMetricsUI() {
  const r = state.result;
  const p = state.psnrInfo;
  if (!r) return;

  const isSAT = r.mode === 'sat';
  els.modePill.className = `complexity-pill ${isSAT ? 'sat' : ''}`;
  els.modePill.innerHTML = isSAT
    ? 'T<sub>opt</sub>(n) = 4T(n/4) + c &rArr; &Theta;(n)'
    : 'T(n) = 4T(n/4) + cn &rArr; &Theta;(n log n)';

  els.stageTitle.textContent = `${state.sourceName} — Adaptive Quadtree Compression`;
  const psnrStr = !p || !isFinite(p.psnr) ? '∞ dB (Exact)' : `${p.psnr.toFixed(2)} dB`;
  els.psnrBadge.textContent = `PSNR: ${psnrStr}`;
  els.sizeBadge.textContent = `.qtree: ${formatKB(r.qtreeBytes)} (raw ${formatKB(r.rawBytes)})`;

  els.kpiRatio.textContent = `${r.compressionRatio.toFixed(2)}×`;
  els.kpiSavings.textContent = `${Math.max(0, r.spaceSavingsPct).toFixed(1)}% smaller than raw RGB`;
  els.kpiLeaves.textContent = r.leafCount.toLocaleString();
  els.kpiPixels.textContent = `representing ${r.totalPixels.toLocaleString()} px`;
  els.kpiNodes.textContent = r.totalNodes.toLocaleString();
  els.kpiMaxNodes.textContent = `depth ${r.maxDepthReached}/${r.maxPossibleDepth} · max ${r.maxPossibleNodes.toLocaleString()}`;
  els.kpiPsnr.textContent = !p || !isFinite(p.psnr) ? '∞ dB' : `${p.psnr.toFixed(2)} dB`;
  els.kpiMse.textContent = p ? `MSE: ${p.mse.toFixed(2)}` : 'Decoded from .qtree';
  els.kpiTime.textContent = `${r.buildTimeMs.toFixed(2)} ms`;
  els.kpiOps.textContent = `${r.totalOps.toLocaleString()} ${isSAT ? 'SAT + node ops' : 'pixel scans'}`;
}

function updateInspectorUI() {
  const r = state.result;
  if (!r) return;
  const isSAT = r.mode === 'sat';

  els.inspRecurrence.innerHTML = isSAT
    ? 'T<sub>opt</sub>(n) = 4T<sub>opt</sub>(n/4) + c (+ &Theta;(n) SAT build)'
    : 'T(n) = 4T(n/4) + c&middot;n, &nbsp; T(1) = c<sub>0</sub>';
  els.inspTimeBound.innerHTML = isSAT
    ? '&Theta;(n) worst-case &amp; best-case'
    : '&Theta;(n log<sub>4</sub> n) = &Theta;(n log n) worst-case';
  els.inspSpaceBound.innerHTML = isSAT
    ? '&Theta;(n) SAT + &Theta;(n) tree + O(log<sub>4</sub> n) stack'
    : '&Theta;(n) worst-case tree (&Theta;(L) compressed) + O(log<sub>4</sub> n) stack';
  els.inspObsOps.textContent = `${r.totalOps.toLocaleString()} ops (depth ${r.maxDepthReached})`;

  drawQuadtreeDiagram(els.treeCanvas, r.root);
  renderLevelBreakdownTable(els.levelTableBody, r);
}

// Event Wiring
function setupEvents() {
  // Tabs
  els.navTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      const target = tab.dataset.tab;
      els.navTabs.forEach((t) => {
        t.classList.toggle('active', t === tab);
        t.setAttribute('aria-selected', String(t === tab));
      });
      els.tabPanels.forEach((p) => {
        p.classList.toggle('active', p.id === `tab-${target}`);
      });
      if (target === 'inspector') {
        requestAnimationFrame(() => drawQuadtreeDiagram(els.treeCanvas, state.result?.root));
      } else if (target === 'benchmark') {
        requestAnimationFrame(() => {
          drawBenchmarkChart(els.benchTimeCanvas, state.benchResults, { metric: 'time' });
          drawBenchmarkChart(els.benchOpsCanvas, state.benchResults, { metric: 'ops' });
        });
      }
    });
  });

  // Resolution buttons
  els.resBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      state.N = Number(btn.dataset.res);
      state.decodedFromFile = false;
      els.resBtns.forEach((b) => b.classList.toggle('active', b === btn));
      loadSourceAndCompress();
    });
  });

  // Mode buttons
  els.modeBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      state.mode = btn.dataset.mode;
      els.modeBtns.forEach((b) => {
        b.classList.toggle('active', b === btn);
        b.classList.toggle('sat-active', b === btn && state.mode === 'sat');
      });
      if (!state.decodedFromFile) runCompression();
    });
  });

  // Sliders
  els.thresholdSlider.addEventListener('input', () => {
    stopAnimation();
    state.threshold = Number(els.thresholdSlider.value);
    els.thresholdVal.textContent = String(state.threshold);
    state.decodedFromFile = false;
    runCompression();
  });

  els.depthSlider.addEventListener('input', () => {
    stopAnimation();
    state.maxDepth = Number(els.depthSlider.value);
    els.depthVal.textContent = String(state.maxDepth);
    state.decodedFromFile = false;
    runCompression();
  });

  // Toggles
  els.gridToggle.addEventListener('change', () => {
    state.showGrid = els.gridToggle.checked;
    drawCompressedCanvas(state.animDepth);
  });

  els.wipeToggle.addEventListener('change', () => {
    state.splitWipe = els.wipeToggle.checked;
    updateWipeLayout();
  });

  // Animate build level-by-level
  els.animateBtn.addEventListener('click', () => {
    if (state.animTimer) {
      stopAnimation();
      drawCompressedCanvas(Infinity);
      return;
    }
    if (!state.result) return;
    const targetMax = state.result.maxDepthReached;
    let d = 0;
    state.animDepth = 0;
    els.animDepthBadge.style.display = 'inline-block';
    els.animDepthBadge.textContent = `Depth: 0 / ${targetMax}`;
    els.animateBtn.textContent = '■ Stop Animation';
    drawCompressedCanvas(0);

    state.animTimer = setInterval(() => {
      d++;
      if (d > targetMax) {
        stopAnimation();
        drawCompressedCanvas(Infinity);
        return;
      }
      state.animDepth = d;
      els.animDepthBadge.textContent = `Depth: ${d} / ${targetMax}`;
      drawCompressedCanvas(d);
    }, 520);
  });

  // Wipe Dragging + Hover Inspector
  let draggingWipe = false;

  const updateWipeFromClientX = (clientX) => {
    const rect = els.canvasFrame.getBoundingClientRect();
    const ratio = Math.min(0.96, Math.max(0.04, (clientX - rect.left) / rect.width));
    state.wipeRatio = ratio;
    updateWipeLayout();
  };

  els.wipeDivider.addEventListener('pointerdown', (e) => {
    draggingWipe = true;
    els.wipeDivider.setPointerCapture(e.pointerId);
    e.preventDefault();
  });

  window.addEventListener('pointermove', (e) => {
    if (draggingWipe) updateWipeFromClientX(e.clientX);
  });

  window.addEventListener('pointerup', () => {
    draggingWipe = false;
  });

  els.canvasFrame.addEventListener('pointermove', (e) => {
    if (draggingWipe || !state.result) return;
    const rect = els.canvasFrame.getBoundingClientRect();
    const px = Math.floor(((e.clientX - rect.left) / rect.width) * state.N);
    const py = Math.floor(((e.clientY - rect.top) / rect.height) * state.N);
    if (px < 0 || py < 0 || px >= state.N || py >= state.N) return;

    const leaf = findLeafAtPoint(state.result.root, px, py, state.animDepth);
    if (leaf !== state.hoverNode) {
      state.hoverNode = leaf;
      drawHoverOverlay();
      if (leaf) {
        els.hoverHud.innerHTML = `
          <span><strong>Leaf Quadrant:</strong> <span class="mono">(${leaf.x}, ${leaf.y})</span> &middot; <span class="mono">${leaf.size}&times;${leaf.size} px</span></span>
          <span><strong>Depth:</strong> <span class="mono">${leaf.depth}</span> &middot; <strong>RMSE:</strong> <span class="mono">${leaf.error.toFixed(2)}</span></span>
          <span><span class="swatch" style="background: rgb(${leaf.r},${leaf.g},${leaf.b});"></span><span class="mono">rgb(${leaf.r}, ${leaf.g}, ${leaf.b})</span></span>
        `;
      }
    }
  });

  els.canvasFrame.addEventListener('pointerleave', () => {
    state.hoverNode = null;
    drawHoverOverlay();
    els.hoverHud.innerHTML =
      '<span>Hover over the image to inspect any leaf quadrant\'s coordinates, depth, variance, and mean RGB.</span>';
  });

  // Upload handling (images OR .qtree binary decode)
  const handleFile = (file) => {
    if (!file) return;
    if (file.name.toLowerCase().endsWith('.qtree')) {
      const reader = new FileReader();
      reader.onload = () => {
        try {
          stopAnimation();
          const decoded = decodeQTreeBinary(reader.result);
          state.N = decoded.N;
          state.sourceName = `${file.name} (Decoded)`;
          state.decodedFromFile = true;
          state.result = decoded;
          state.compRGBA = renderQuadtreeToRGBA(decoded.root, decoded.N);
          state.origRGBA = state.compRGBA;
          state.psnrInfo = null;
          updatePresetSelection();
          drawCompressedCanvas(Infinity);
          updateWipeLayout();
          updateMetricsUI();
          updateInspectorUI();
        } catch (err) {
          alert(`Failed to decode .qtree file: ${err.message}`);
        }
      };
      reader.readAsArrayBuffer(file);
      return;
    }

    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      state.uploadedImage = img;
      state.sourceName = file.name.replace(/\.[^.]+$/, '');
      state.decodedFromFile = false;
      updatePresetSelection();
      loadSourceAndCompress();
      URL.revokeObjectURL(url);
    };
    img.src = url;
  };

  els.uploadZone.addEventListener('click', () => els.fileInput.click());
  els.uploadZone.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      els.fileInput.click();
    }
  });
  els.fileInput.addEventListener('change', () => {
    handleFile(els.fileInput.files[0]);
    els.fileInput.value = '';
  });
  els.uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    els.uploadZone.classList.add('dragover');
  });
  els.uploadZone.addEventListener('dragleave', () => els.uploadZone.classList.remove('dragover'));
  els.uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    els.uploadZone.classList.remove('dragover');
    handleFile(e.dataTransfer.files[0]);
  });

  // Export PNG
  els.exportPngBtn.addEventListener('click', () => {
    const link = document.createElement('a');
    link.download = `quadtree_${state.sourceName.toLowerCase().replace(/\s+/g, '_')}_t${state.threshold}.png`;
    link.href = els.compCanvas.toDataURL('image/png');
    link.click();
  });

  // Export .qtree binary
  els.exportQtreeBtn.addEventListener('click', () => {
    if (!state.result) return;
    const buf = encodeQTreeBinary(state.result);
    const blob = new Blob([buf], { type: 'application/octet-stream' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.download = `quadtree_${state.sourceName.toLowerCase().replace(/\s+/g, '_')}_t${state.threshold}.qtree`;
    link.href = url;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  // Complexity Benchmark Runner
  els.runBenchBtn.addEventListener('click', async () => {
    els.runBenchBtn.disabled = true;
    els.benchStatus.textContent = 'Running worst-case trials...';
    els.benchTableBody.innerHTML = '';

    const results = await runComplexityBenchmark(state.presetId, (done, total, row) => {
      els.benchStatus.textContent = `Profiling ${row.N}×${row.N} (${done}/${total})...`;
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td class="mono">${row.N}×${row.N}</td>
        <td class="mono">${row.n.toLocaleString()}</td>
        <td class="mono">${row.log4n}</td>
        <td class="mono">${row.totalNodes.toLocaleString()}</td>
        <td class="mono" style="color: var(--accent); font-weight: 600;">${row.stdOps.toLocaleString()}</td>
        <td class="mono" style="color: var(--emerald); font-weight: 600;">${row.satOps.toLocaleString()}</td>
        <td class="mono">${row.stdMs.toFixed(2)} ms</td>
        <td class="mono">${row.satMs.toFixed(2)} ms</td>
        <td class="mono"><strong>${row.speedup.toFixed(2)}×</strong></td>
      `;
      els.benchTableBody.appendChild(tr);
    });

    state.benchResults = results;
    drawBenchmarkChart(els.benchTimeCanvas, results, { metric: 'time' });
    drawBenchmarkChart(els.benchOpsCanvas, results, { metric: 'ops' });
    els.benchStatus.textContent = `Completed 6 sizes (up to 512×512 = 262,144 px)`;
    els.runBenchBtn.disabled = false;
  });

  // Redraw responsive canvases on resize
  window.addEventListener('resize', () => {
    if (document.getElementById('tab-inspector').classList.contains('active')) {
      drawQuadtreeDiagram(els.treeCanvas, state.result?.root);
    }
    if (document.getElementById('tab-benchmark').classList.contains('active') && state.benchResults) {
      drawBenchmarkChart(els.benchTimeCanvas, state.benchResults, { metric: 'time' });
      drawBenchmarkChart(els.benchOpsCanvas, state.benchResults, { metric: 'ops' });
    }
  });
}

// Bootstrap
initPresets();
setupEvents();
loadSourceAndCompress();
