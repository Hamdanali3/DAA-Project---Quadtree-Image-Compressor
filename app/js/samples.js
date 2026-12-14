/**
 * Built-in rich procedural sample images tailored to showcase Quadtree spatial adaptivity:
 * large smooth regions compress into huge quadrants while crisp edges subdivide deeply.
 */

export const SAMPLE_PRESETS = [
  {
    id: 'alpine-sunset',
    name: 'Alpine Dusk',
    tag: 'Landscape',
    desc: 'Smooth sky gradients with sharp layered mountain ridges & lake reflections'
  },
  {
    id: 'bauhaus-studio',
    name: 'Bauhaus Poster',
    tag: 'Geometric',
    desc: 'High-contrast circles, diagonals, and flat blocks showcasing extreme savings'
  },
  {
    id: 'solar-eclipse',
    name: 'Orbital Eclipse',
    tag: 'Radial',
    desc: 'Concentric atmospheric halos, starfield, and planetary crescent edge detail'
  },
  {
    id: 'botanical-koi',
    name: 'Koi Pond',
    tag: 'Organic',
    desc: 'Curved lily pads, ripples, and vibrant organic detail against tranquil water'
  }
];

export function renderSampleImage(presetId, N) {
  const canvas = document.createElement('canvas');
  canvas.width = N;
  canvas.height = N;
  const ctx = canvas.getContext('2d');
  const s = N / 512;

  ctx.save();
  ctx.scale(s, s);

  if (presetId === 'alpine-sunset') {
    // Rich dusk sky
    const sky = ctx.createLinearGradient(0, 0, 0, 310);
    sky.addColorStop(0, '#0F1B3D');
    sky.addColorStop(0.38, '#2B3A67');
    sky.addColorStop(0.68, '#C8553D');
    sky.addColorStop(0.92, '#F28F3B');
    sky.addColorStop(1, '#FFD166');
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, 512, 320);

    // Sun glow & disc
    const glow = ctx.createRadialGradient(340, 215, 10, 340, 215, 125);
    glow.addColorStop(0, 'rgba(255, 245, 200, 0.95)');
    glow.addColorStop(0.35, 'rgba(255, 190, 92, 0.45)');
    glow.addColorStop(1, 'rgba(255, 150, 70, 0)');
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(340, 215, 125, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#FFF6D6';
    ctx.beginPath();
    ctx.arc(340, 215, 38, 0, Math.PI * 2);
    ctx.fill();

    // Distant mountain range
    ctx.fillStyle = '#3D3B6E';
    ctx.beginPath();
    ctx.moveTo(0, 320);
    ctx.lineTo(0, 245);
    ctx.lineTo(75, 185);
    ctx.lineTo(148, 232);
    ctx.lineTo(232, 145);
    ctx.lineTo(315, 230);
    ctx.lineTo(418, 162);
    ctx.lineTo(512, 228);
    ctx.lineTo(512, 320);
    ctx.closePath();
    ctx.fill();

    // Snow highlight ridge
    ctx.fillStyle = '#F7B267';
    ctx.beginPath();
    ctx.moveTo(232, 145);
    ctx.lineTo(258, 173);
    ctx.lineTo(240, 176);
    ctx.lineTo(232, 165);
    ctx.closePath();
    ctx.fill();

    // Foreground mountain range
    ctx.fillStyle = '#1B223C';
    ctx.beginPath();
    ctx.moveTo(0, 345);
    ctx.lineTo(0, 280);
    ctx.lineTo(110, 215);
    ctx.lineTo(210, 295);
    ctx.lineTo(328, 248);
    ctx.lineTo(445, 204);
    ctx.lineTo(512, 265);
    ctx.lineTo(512, 345);
    ctx.closePath();
    ctx.fill();

    // Calm alpine lake
    const lake = ctx.createLinearGradient(0, 320, 0, 512);
    lake.addColorStop(0, '#D97B48');
    lake.addColorStop(0.28, '#463F6E');
    lake.addColorStop(0.7, '#16203B');
    lake.addColorStop(1, '#0B1120');
    ctx.fillStyle = lake;
    ctx.fillRect(0, 320, 512, 192);

    // Sun reflection ribbons on water
    ctx.fillStyle = 'rgba(255, 230, 160, 0.72)';
    const ribbons = [
      [304, 332, 72, 6],
      [312, 346, 56, 5],
      [318, 362, 46, 5],
      [325, 380, 34, 4],
      [330, 400, 26, 4],
      [334, 422, 18, 3],
      [336, 446, 14, 3]
    ];
    for (const [rx, ry, rw, rh] of ribbons) {
      ctx.fillRect(rx, ry, rw, rh);
    }

    // Crisp pine silhouette left bank
    ctx.fillStyle = '#0B1020';
    const trees = [
      [28, 342, 36, 95],
      [62, 355, 30, 78],
      [92, 368, 26, 65],
      [470, 350, 38, 88],
      [438, 365, 28, 70]
    ];
    for (const [tx, ty, tw, th] of trees) {
      ctx.beginPath();
      ctx.moveTo(tx, ty - th);
      ctx.lineTo(tx - tw / 2, ty);
      ctx.lineTo(tx + tw / 2, ty);
      ctx.closePath();
      ctx.fill();
    }
  } else if (presetId === 'bauhaus-studio') {
    // Cream gallery canvas
    ctx.fillStyle = '#F4EFE6';
    ctx.fillRect(0, 0, 512, 512);

    // Bold color-blocked regions
    ctx.fillStyle = '#1D3557';
    ctx.fillRect(0, 0, 256, 256);

    ctx.fillStyle = '#E63946';
    ctx.fillRect(256, 0, 256, 128);

    ctx.fillStyle = '#F4A261';
    ctx.fillRect(384, 128, 128, 256);

    ctx.fillStyle = '#2A9D8F';
    ctx.fillRect(0, 384, 256, 128);

    // Giant Bauhaus concentric rings
    ctx.fillStyle = '#E9C46A';
    ctx.beginPath();
    ctx.arc(256, 256, 136, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#1D3557';
    ctx.beginPath();
    ctx.arc(256, 256, 94, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#F4EFE6';
    ctx.beginPath();
    ctx.arc(256, 256, 54, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#E63946';
    ctx.beginPath();
    ctx.arc(256, 256, 24, 0, Math.PI * 2);
    ctx.fill();

    // Sharp diagonal architectural beam
    ctx.strokeStyle = '#111827';
    ctx.lineWidth = 18;
    ctx.beginPath();
    ctx.moveTo(40, 472);
    ctx.lineTo(472, 40);
    ctx.stroke();

    // Accent geometric triangle
    ctx.fillStyle = '#111827';
    ctx.beginPath();
    ctx.moveTo(64, 64);
    ctx.lineTo(176, 64);
    ctx.lineTo(64, 176);
    ctx.closePath();
    ctx.fill();

    // Crisp stripe pattern bottom-right
    ctx.fillStyle = '#1D3557';
    for (let i = 0; i < 6; i++) {
      ctx.fillRect(280, 396 + i * 18, 200, 9);
    }
  } else if (presetId === 'solar-eclipse') {
    // Deep space background
    const bg = ctx.createRadialGradient(256, 256, 40, 256, 256, 360);
    bg.addColorStop(0, '#1E1B4B');
    bg.addColorStop(0.5, '#0F172A');
    bg.addColorStop(1, '#020617');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 512, 512);

    // Deterministic stars
    ctx.fillStyle = '#E2E8F0';
    for (let i = 0; i < 65; i++) {
      const sx = ((i * 197 + 43) % 496) + 8;
      const sy = ((i * 313 + 89) % 496) + 8;
      const sr = (i % 5 === 0) ? 2.4 : 1.3;
      ctx.beginPath();
      ctx.arc(sx, sy, sr, 0, Math.PI * 2);
      ctx.fill();
    }

    // Corona glow
    const corona = ctx.createRadialGradient(256, 256, 86, 256, 256, 215);
    corona.addColorStop(0, 'rgba(255, 250, 220, 1)');
    corona.addColorStop(0.18, 'rgba(56, 189, 248, 0.85)');
    corona.addColorStop(0.48, 'rgba(99, 102, 241, 0.35)');
    corona.addColorStop(1, 'rgba(2, 6, 23, 0)');
    ctx.fillStyle = corona;
    ctx.beginPath();
    ctx.arc(256, 256, 215, 0, Math.PI * 2);
    ctx.fill();

    // Tilted orbital ring
    ctx.save();
    ctx.translate(256, 256);
    ctx.rotate(-0.38);
    ctx.strokeStyle = 'rgba(248, 250, 252, 0.85)';
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.ellipse(0, 0, 196, 46, 0, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(56, 189, 248, 0.55)';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.ellipse(0, 0, 220, 56, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    // Eclipsing moon disc
    ctx.fillStyle = '#020617';
    ctx.beginPath();
    ctx.arc(256, 256, 86, 0, Math.PI * 2);
    ctx.fill();

    // Bright diamond-ring flare
    const flare = ctx.createRadialGradient(320, 194, 2, 320, 194, 48);
    flare.addColorStop(0, '#FFFFFF');
    flare.addColorStop(0.3, 'rgba(186, 230, 253, 0.85)');
    flare.addColorStop(1, 'rgba(56, 189, 248, 0)');
    ctx.fillStyle = flare;
    ctx.beginPath();
    ctx.arc(320, 194, 48, 0, Math.PI * 2);
    ctx.fill();
  } else {
    // Botanical Koi Pond
    const water = ctx.createRadialGradient(256, 256, 20, 256, 256, 360);
    water.addColorStop(0, '#0E7490');
    water.addColorStop(0.55, '#155E75');
    water.addColorStop(1, '#083344');
    ctx.fillStyle = water;
    ctx.fillRect(0, 0, 512, 512);

    // Subtle concentric water ripples
    ctx.strokeStyle = 'rgba(165, 243, 252, 0.22)';
    ctx.lineWidth = 3;
    for (const r of [75, 130, 185, 240]) {
      ctx.beginPath();
      ctx.arc(270, 260, r, 0, Math.PI * 2);
      ctx.stroke();
    }

    // Lily pads
    const pads = [
      { x: 112, y: 120, r: 78, notch: 0.4, c1: '#15803D', c2: '#22C55E' },
      { x: 405, y: 118, r: 64, notch: 2.5, c1: '#166534', c2: '#16A34A' },
      { x: 105, y: 402, r: 68, notch: 5.1, c1: '#14532D', c2: '#15803D' },
      { x: 400, y: 396, r: 84, notch: 3.7, c1: '#166534', c2: '#22C55E' }
    ];
    for (const p of pads) {
      const grad = ctx.createRadialGradient(p.x - 12, p.y - 12, 8, p.x, p.y, p.r);
      grad.addColorStop(0, p.c2);
      grad.addColorStop(1, p.c1);
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(p.x, p.y);
      ctx.arc(p.x, p.y, p.r, p.notch + 0.35, p.notch + Math.PI * 2 - 0.15);
      ctx.closePath();
      ctx.fill();
    }

    // Pink lotus flower on bottom-right pad
    ctx.save();
    ctx.translate(400, 396);
    for (let i = 0; i < 10; i++) {
      ctx.rotate((Math.PI * 2) / 10);
      ctx.fillStyle = i % 2 === 0 ? '#F472B6' : '#FBCFE8';
      ctx.beginPath();
      ctx.ellipse(22, 0, 22, 10, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = '#FACC15';
    ctx.beginPath();
    ctx.arc(0, 0, 12, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Stylized orange-and-white Koi fish swimming centrally
    ctx.save();
    ctx.translate(256, 256);
    ctx.rotate(-0.45);
    // Tail fin
    ctx.fillStyle = '#FDBA74';
    ctx.beginPath();
    ctx.moveTo(-88, 0);
    ctx.lineTo(-142, -34);
    ctx.lineTo(-128, 0);
    ctx.lineTo(-142, 34);
    ctx.closePath();
    ctx.fill();
    // Pectoral fins
    ctx.beginPath();
    ctx.ellipse(15, -36, 32, 14, -0.5, 0, Math.PI * 2);
    ctx.ellipse(15, 36, 32, 14, 0.5, 0, Math.PI * 2);
    ctx.fill();
    // Body
    ctx.fillStyle = '#FFF7ED';
    ctx.beginPath();
    ctx.ellipse(0, 0, 96, 36, 0, 0, Math.PI * 2);
    ctx.fill();
    // Vivid koi markings
    ctx.fillStyle = '#EA580C';
    ctx.beginPath();
    ctx.ellipse(38, -6, 32, 22, 0.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(-28, 8, 28, 19, -0.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#1E293B';
    ctx.beginPath();
    ctx.arc(72, -12, 4.5, 0, Math.PI * 2);
    ctx.arc(72, 12, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  ctx.restore();
  return ctx.getImageData(0, 0, N, N).data;
}
