/**
 * Interactive Quadtree & Recursion Tree Inspector
 * Renders the top levels of the actual compressed Quadtree alongside
 * level-by-level complexity metrics comparing observed work vs worst-case theory.
 */

export function drawQuadtreeDiagram(canvas, root) {
  const dpr = window.devicePixelRatio || 1;
  const width = canvas.clientWidth || 720;
  const height = 310;
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(height * dpr);
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = '#FFFFFF';
  ctx.fillRect(0, 0, width, height);

  if (!root) return;

  // Render depths 0, 1, 2, 3 (up to 1 + 4 + 16 + 64 nodes cleanly spaced)
  const maxShowDepth = 3;
  const levelY = [34, 108, 194, 274];
  const nodeRadii = [18, 14, 9, 4.5];
  const labels = ['NW', 'NE', 'SW', 'SE'];

  // Subtle horizontal level guides & annotations
  ctx.font = '500 11px "JetBrains Mono", ui-monospace, monospace';
  ctx.textBaseline = 'middle';
  for (let d = 0; d <= maxShowDepth; d++) {
    ctx.strokeStyle = '#F1F5F9';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(64, levelY[d]);
    ctx.lineTo(width - 14, levelY[d]);
    ctx.stroke();

    ctx.fillStyle = '#64748B';
    ctx.textAlign = 'left';
    ctx.fillText(`d = ${d}`, 12, levelY[d]);
  }

  const leftPad = 68;
  const usableW = width - leftPad - 18;

  function drawSubtree(node, xMin, xMax, depth) {
    const cx = (xMin + xMax) / 2;
    const cy = levelY[depth];
    const r = nodeRadii[depth];

    // Draw edges to children first
    if (!node.isLeaf && node.children && depth < maxShowDepth) {
      const span = (xMax - xMin) / 4;
      for (let i = 0; i < 4; i++) {
        const child = node.children[i];
        const childXMin = xMin + i * span;
        const childXMax = childXMin + span;
        const childCx = (childXMin + childXMax) / 2;
        const childCy = levelY[depth + 1];

        ctx.strokeStyle = child.isLeaf ? '#CBD5E1' : '#94A3B8';
        ctx.lineWidth = depth === 0 ? 1.6 : depth === 1 ? 1.1 : 0.7;
        ctx.beginPath();
        ctx.moveTo(cx, cy + r);
        ctx.bezierCurveTo(cx, (cy + childCy) / 2, childCx, (cy + childCy) / 2, childCx, childCy - nodeRadii[depth + 1]);
        ctx.stroke();

        drawSubtree(child, childXMin, childXMax, depth + 1);
      }

      // Draw crisp NW/NE/SW/SE quadrant pills above curves on depth 0
      if (depth === 0) {
        for (let i = 0; i < 4; i++) {
          const childXMin = xMin + i * span;
          const childCx = childXMin + span / 2;
          const childCy = levelY[1];
          const lx = (cx + childCx) / 2;
          const ly = (cy + childCy) / 2;
          ctx.fillStyle = '#FFFFFF';
          ctx.fillRect(lx - 14, ly - 8, 28, 16);
          ctx.fillStyle = '#334155';
          ctx.font = '600 10px "JetBrains Mono", ui-monospace, monospace';
          ctx.textAlign = 'center';
          ctx.fillText(labels[i], lx, ly);
        }
      }
    } else if (!node.isLeaf && depth === maxShowDepth) {
      // Subtle indicator that subtree continues deeper
      ctx.strokeStyle = '#93C5FD';
      ctx.lineWidth = 1;
      ctx.setLineDash([2, 2]);
      ctx.beginPath();
      ctx.moveTo(cx, cy + r + 1);
      ctx.lineTo(cx, cy + r + 13);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // Draw node circle filled with its actual mean RGB color
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fillStyle = `rgb(${node.r}, ${node.g}, ${node.b})`;
    ctx.fill();

    // Ring distinguishes Leaf (solid emerald/white halo) vs Internal (indigo ring)
    ctx.lineWidth = depth <= 1 ? 2.4 : 1.4;
    ctx.strokeStyle = node.isLeaf ? '#059669' : '#2563EB';
    ctx.stroke();

    if (depth === 0) {
      ctx.fillStyle = '#0F172A';
      ctx.font = '600 10px "JetBrains Mono", ui-monospace, monospace';
      ctx.textAlign = 'left';
      ctx.fillText(`Root (${node.size}×${node.size}, RMSE ${node.error.toFixed(1)})`, cx + r + 10, cy);
    }
  }

  drawSubtree(root, leftPad, leftPad + usableW, 0);
}

export function renderLevelBreakdownTable(tbody, result) {
  tbody.innerHTML = '';
  if (!result) return;

  const isSAT = result.mode === 'sat';
  const totalPixels = result.totalPixels;

  for (const lvl of result.levelStats) {
    const tr = document.createElement('tr');
    const ratioPct = ((lvl.nodes / lvl.maxTheoreticalNodes) * 100).toFixed(1);
    const theoreticalLevelCost = isSAT
      ? `${lvl.maxTheoreticalNodes.toLocaleString()} · c`
      : `${totalPixels.toLocaleString()} · c`;

    tr.innerHTML = `
      <td class="mono">i = ${lvl.depth}</td>
      <td class="mono">${lvl.blockSize}×${lvl.blockSize}</td>
      <td class="mono"><strong>${lvl.nodes.toLocaleString()}</strong> <span class="muted">/ ${lvl.maxTheoreticalNodes.toLocaleString()} (${ratioPct}%)</span></td>
      <td class="mono"><span class="badge-leaf">${lvl.leaves.toLocaleString()}</span> / <span class="badge-int">${lvl.internal.toLocaleString()}</span></td>
      <td class="mono">${lvl.ops.toLocaleString()}</td>
      <td class="mono muted">${theoreticalLevelCost}</td>
    `;
    tbody.appendChild(tr);
  }
}
