"""
Generates publication-quality (300 DPI) mathematical figures and empirical plots
for the Quadtree Image Compressor DAA Report and Presentation.
"""

import os
import math
import shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'report', 'figures')
os.makedirs(OUT_DIR, exist_ok=True)

# Global typography & styling
plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 10,
    'axes.edgecolor': '#CBD5E1',
    'axes.linewidth': 0.9,
    'axes.titlesize': 11.5,
    'axes.titleweight': 'bold',
    'axes.labelsize': 10,
    'xtick.color': '#475569',
    'ytick.color': '#475569',
    'text.color': '#0F172A',
    'mathtext.fontset': 'cm'
})


def make_alpine_image(N=512):
    """Recreates a rich crisp Alpine Sunset landscape at N x N in numpy RGB."""
    y_grid, x_grid = np.mgrid[0:N, 0:N].astype(np.float64)
    img = np.zeros((N, N, 3), dtype=np.float64)
    sx = x_grid / N * 512.0
    sy = y_grid / N * 512.0

    # Sky gradient (0..320)
    t_sky = np.clip(sy / 320.0, 0, 1)
    sky_r = np.interp(t_sky, [0, 0.38, 0.68, 0.92, 1.0], [15, 43, 200, 242, 255])
    sky_g = np.interp(t_sky, [0, 0.38, 0.68, 0.92, 1.0], [27, 58, 85, 143, 209])
    sky_b = np.interp(t_sky, [0, 0.38, 0.68, 0.92, 1.0], [61, 103, 61, 59, 102])
    img[:, :, 0] = sky_r
    img[:, :, 1] = sky_g
    img[:, :, 2] = sky_b

    # Sun glow & disc
    dist = np.sqrt((sx - 340.0) ** 2 + (sy - 215.0) ** 2)
    glow = np.clip(1.0 - dist / 125.0, 0, 1) ** 2
    img[:, :, 0] = np.clip(img[:, :, 0] + glow * 110, 0, 255)
    img[:, :, 1] = np.clip(img[:, :, 1] + glow * 95, 0, 255)
    img[:, :, 2] = np.clip(img[:, :, 2] + glow * 75, 0, 255)
    sun_mask = dist <= 38.0
    img[sun_mask] = [255, 246, 214]

    # Lake gradient (320..512)
    lake_mask = sy >= 320.0
    t_lake = np.clip((sy - 320.0) / 192.0, 0, 1)
    img[lake_mask, 0] = np.interp(t_lake[lake_mask], [0, 0.28, 0.7, 1.0], [217, 70, 22, 11])
    img[lake_mask, 1] = np.interp(t_lake[lake_mask], [0, 0.28, 0.7, 1.0], [123, 63, 32, 17])
    img[lake_mask, 2] = np.interp(t_lake[lake_mask], [0, 0.28, 0.7, 1.0], [72, 110, 59, 32])

    pil_img = Image.fromarray(img.astype(np.uint8), mode='RGB')
    draw = ImageDraw.Draw(pil_img)
    sc = N / 512.0
    pts = lambda arr: [(int(x * sc), int(y * sc)) for x, y in arr]

    # Distant mountains
    draw.polygon(pts([(0, 320), (0, 245), (75, 185), (148, 232), (232, 145),
                      (315, 230), (418, 162), (512, 228), (512, 320)]), fill=(61, 59, 110))
    # Foreground mountains
    draw.polygon(pts([(0, 325), (0, 280), (110, 215), (210, 295), (328, 248),
                      (445, 204), (512, 265), (512, 325)]), fill=(27, 34, 60))
    # Sun reflection ribbons
    ribbons = [(304, 332, 72, 6), (312, 346, 56, 5), (318, 362, 46, 5),
               (325, 380, 34, 4), (330, 400, 26, 4), (334, 422, 18, 3)]
    for rx, ry, rw, rh in ribbons:
        draw.rectangle(pts([(rx, ry), (rx + rw, ry + rh)]), fill=(245, 212, 145))
    # Pine silhouettes
    trees = [(28, 342, 36, 95), (62, 355, 30, 78), (92, 368, 26, 65),
             (470, 350, 38, 88), (438, 365, 28, 70)]
    for tx, ty, tw, th in trees:
        draw.polygon(pts([(tx, ty - th), (tx - tw / 2, ty), (tx + tw / 2, ty)]), fill=(11, 16, 32))

    return np.array(pil_img, dtype=np.float64)


def build_quadtree_np(img, threshold, max_depth=9):
    """Exact Region Quadtree compressor matching app/js/quadtree.js."""
    N = img.shape[0]
    out = np.zeros_like(img, dtype=np.uint8)
    rects = []
    stats = {'nodes': 0, 'leaves': 0}

    def recurse(x, y, size, depth):
        stats['nodes'] += 1
        block = img[y:y + size, x:x + size]
        mean = block.mean(axis=(0, 1))
        mse = np.mean((block - mean) ** 2)
        rmse = math.sqrt(max(0.0, mse))

        if size == 1 or depth >= max_depth or rmse <= threshold:
            stats['leaves'] += 1
            col = np.clip(np.round(mean), 0, 255).astype(np.uint8)
            out[y:y + size, x:x + size] = col
            rects.append((x, y, size))
            return

        half = size // 2
        recurse(x, y, half, depth + 1)
        recurse(x + half, y, half, depth + 1)
        recurse(x, y + half, half, depth + 1)
        recurse(x + half, y + half, half, depth + 1)

    recurse(0, 0, N, 0)
    mse_total = float(np.mean((img - out.astype(np.float64)) ** 2))
    psnr = float('inf') if mse_total == 0 else 10.0 * math.log10((255.0 ** 2) / mse_total)
    raw_bytes = N * N * 3
    qtree_bytes = 14 + math.ceil(stats['nodes'] / 8) + stats['leaves'] * 3
    return out, rects, stats['nodes'], stats['leaves'], psnr, raw_bytes / qtree_bytes, qtree_bytes


def generate_fig1_decomposition():
    img = make_alpine_image(512)
    thresholds = [None, 8, 18, 32]
    fig, axes = plt.subplots(1, 4, figsize=(13.2, 3.85), dpi=300)
    fig.patch.set_facecolor('white')

    for ax, tau in zip(axes, thresholds):
        if tau is None:
            ax.imshow(img.astype(np.uint8))
            ax.set_title('Original Image (512×512)', fontsize=10.5, pad=8)
            ax.set_xlabel('Raw RGB: 768.0 KB\n262,144 pixels', fontsize=8.8, color='#475569')
        else:
            out, rects, nodes, leaves, psnr, ratio, qbytes = build_quadtree_np(img, tau)
            pil_out = Image.fromarray(out)
            draw = ImageDraw.Draw(pil_out)
            for (x, y, s) in rects:
                if s >= 4:
                    draw.rectangle([x, y, x + s - 1, y + s - 1], outline=(30, 41, 59))
            ax.imshow(np.array(pil_out))
            ax.set_title(rf'Threshold $\tau = {tau}$', fontsize=10.5, pad=8)
            ax.set_xlabel(
                f'Leaves: {leaves:,}  |  .qtree: {qbytes/1024:.1f} KB\n'
                f'Ratio: {ratio:.1f}×  |  PSNR: {psnr:.1f} dB',
                fontsize=8.6, color='#1E293B'
            )
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor('#CBD5E1')
            spine.set_linewidth(1.0)

    plt.tight_layout(w_pad=1.2)
    path = os.path.join(OUT_DIR, 'fig1_quadtree_decomposition.png')
    fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', path)


def generate_fig2_recursion_tree():
    """Draws a publication-grade CLRS-style Recursion Tree for T(n) = 4T(n/4) + cn."""
    fig, ax = plt.subplots(figsize=(12.2, 5.9), dpi=300)
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    ax.set_xlim(-0.8, 12.6)
    ax.set_ylim(-0.6, 6.4)
    ax.axis('off')

    # Column header for right-side level sums
    ax.text(10.65, 6.08, 'Level Cost', fontsize=10.5, fontweight='bold', ha='center', color='#1E3A8A')
    ax.plot([9.35, 12.15], [5.85, 5.85], color='#CBD5E1', lw=1.2)

    def draw_node(x, y, text, w=1.05, h=0.46, fc='#EFF6FF', ec='#2563EB', tc='#0F172A', fs=9.5):
        box = patches.FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle='round,pad=0.04,rounding_size=0.10',
            facecolor=fc, edgecolor=ec, linewidth=1.3, zorder=3
        )
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=fs, color=tc, zorder=4)

    # Level 0 (y = 5.4)
    y0, y1, y2, y3, y4 = 5.4, 4.15, 2.85, 1.85, 0.85
    cx = 4.6
    draw_node(cx, y0, r'$cn$', w=1.15, h=0.48, fc='#DBEAFE', ec='#1D4ED8', fs=11)
    ax.text(-0.55, y0, 'Level 0', fontsize=9, fontweight='bold', color='#475569', va='center')
    ax.annotate('', xy=(9.3, y0), xytext=(5.4, y0),
                arrowprops=dict(arrowstyle='->', color='#94A3B8', ls='--', lw=1.0))
    ax.text(10.65, y0, r'$1 \cdot cn = cn$', fontsize=10, ha='center', va='center', color='#0F172A')

    # Level 1 (4 nodes)
    x1 = [1.3, 3.5, 5.7, 7.9]
    for x in x1:
        ax.plot([cx, x], [y0 - 0.25, y1 + 0.25], color='#64748B', lw=1.2, zorder=1)
        draw_node(x, y1, r'$c\left(\frac{n}{4}\right)$', w=1.08, h=0.52, fc='#EFF6FF', ec='#2563EB', fs=9.5)
    ax.text(-0.55, y1, 'Level 1', fontsize=9, fontweight='bold', color='#475569', va='center')
    ax.annotate('', xy=(9.3, y1), xytext=(8.6, y1),
                arrowprops=dict(arrowstyle='->', color='#94A3B8', ls='--', lw=1.0))
    ax.text(10.65, y1, r'$4 \cdot c\frac{n}{4} = cn$', fontsize=10, ha='center', va='center', color='#0F172A')

    # Level 2 (show 3 groups + ellipsis representing 16 nodes)
    offsets = [-0.72, -0.24, 0.24, 0.72]
    for idx_p, xp in enumerate(x1):
        if idx_p in (0, 1, 3):
            for dx in offsets:
                xc = xp + dx
                ax.plot([xp, xc], [y1 - 0.27, y2 + 0.22], color='#94A3B8', lw=0.95, zorder=1)
                draw_node(xc, y2, r'$\frac{cn}{16}$', w=0.42, h=0.42, fc='#F8FAFC', ec='#3B82F6', fs=7.8)
        else:
            ax.text(xp, y2, r'$\cdots$', fontsize=16, ha='center', va='center', color='#64748B')
    ax.text(-0.55, y2, 'Level 2', fontsize=9, fontweight='bold', color='#475569', va='center')
    ax.annotate('', xy=(9.3, y2), xytext=(8.9, y2),
                arrowprops=dict(arrowstyle='->', color='#94A3B8', ls='--', lw=1.0))
    ax.text(10.65, y2, r'$16 \cdot c\frac{n}{16} = cn$', fontsize=10, ha='center', va='center', color='#0F172A')

    # Level i ellipsis row
    for xd in [1.3, 3.5, 5.7, 7.9]:
        ax.text(xd, y3, r'$\vdots$', fontsize=15, ha='center', va='center', color='#64748B')
    ax.text(-0.55, y3, r'Level $i$', fontsize=9, fontweight='bold', color='#475569', va='center')
    ax.text(10.65, y3, r'$4^i \cdot c\frac{n}{4^i} = cn$', fontsize=10, ha='center', va='center', color='#1D4ED8')

    # Leaf level h = log_4 n
    leaf_xs = [0.65, 1.3, 1.95, 2.75, 3.4, 4.05, 7.15, 7.8, 8.45]
    for xl in leaf_xs:
        draw_node(xl, y4, r'$c_0$', w=0.48, h=0.38, fc='#ECFDF5', ec='#059669', tc='#065F46', fs=9)
    ax.text(5.6, y4, r'$\cdots \quad (4^{\log_4 n} = n \text{ leaves}) \quad \cdots$',
            fontsize=9.2, ha='center', va='center', color='#065F46', fontweight='bold')
    ax.text(-0.55, y4, r'Level $h$', fontsize=9, fontweight='bold', color='#065F46', va='center')
    ax.annotate('', xy=(9.3, y4), xytext=(8.8, y4),
                arrowprops=dict(arrowstyle='->', color='#10B981', ls='--', lw=1.0))
    ax.text(10.65, y4, r'$n \cdot T(1) = c_0 n$', fontsize=10, ha='center', va='center', color='#065F46')

    # Height indicator bracket cleanly separated from Level labels & edges
    ax.annotate('', xy=(0.15, y4), xytext=(0.15, y0),
                arrowprops=dict(arrowstyle='<->', color='#D97706', lw=1.6))
    ax.text(0.28, (y2 + y3) / 2 - 0.05, r'$h = \log_4 n$' + '\nlevels',
            fontsize=8.3, color='#B45309', fontweight='bold', ha='left', va='center',
            bbox=dict(boxstyle='round,pad=0.20', facecolor='#FFFBEB', edgecolor='#FCD34D', lw=0.9), zorder=5)

    # Bottom summary equation banner
    banner = patches.FancyBboxPatch(
        (0.4, -0.45), 11.75, 0.78,
        boxstyle='round,pad=0.06,rounding_size=0.12',
        facecolor='#F8FAFC', edgecolor='#2563EB', linewidth=1.3
    )
    ax.add_patch(banner)
    ax.text(
        6.27, -0.06,
        r'$\mathrm{Total\ Cost:}\quad T(n) \;=\; \sum_{i=0}^{\log_4 n - 1} cn \;+\; c_0 n \;=\; c\,n\log_4 n + c_0 n \;=\; \Theta(n \log n)$',
        ha='center', va='center', fontsize=11.2, color='#0F172A'
    )

    ax.set_title(r'Recursion Tree for Standard Quadtree Construction: $T(n) = 4T(n/4) + cn$',
                 fontsize=12.5, fontweight='bold', color='#0F172A', pad=8)

    path = os.path.join(OUT_DIR, 'fig2_recursion_tree.png')
    fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', path)


def generate_fig3_complexity_comparison():
    """Plots exact worst-case operation growth and normalized Ops/pixel confirming Theta(n log n) vs Theta(n)."""
    Ns = np.array([16, 32, 64, 128, 256, 512])
    ns = Ns ** 2
    log4n = np.log2(Ns)  # since log_4(N^2) = log_2(N)
    std_ops = ns * (log4n + 1)
    sat_ops = (7 * ns - 1) / 3.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.4), dpi=300)
    fig.patch.set_facecolor('white')

    # Left panel: Total worst-case operations vs n
    ax1.plot(ns / 1000.0, std_ops / 1e6, '-o', color='#2563EB', lw=2.3, ms=6.5,
             mfc='white', mew=2.0, label=r'Standard Recursive: $n(\log_4 n + 1) = \Theta(n \log n)$')
    ax1.plot(ns / 1000.0, sat_ops / 1e6, '-s', color='#059669', lw=2.3, ms=6.0,
             mfc='white', mew=2.0, label=r'Prefix-Sum SAT: $(7n-1)/3 = \Theta(n)$')
    ax1.fill_between(ns / 1000.0, sat_ops / 1e6, std_ops / 1e6, color='#DBEAFE', alpha=0.35)
    ax1.annotate('4.29× fewer ops\nat 512×512', xy=(262.144, 1.48), xytext=(155, 1.05),
                 arrowprops=dict(arrowstyle='->', color='#1E40AF', lw=1.2),
                 fontsize=9, fontweight='bold', color='#1E3A8A',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#EFF6FF', edgecolor='#93C5FD'))
    ax1.set_title(r'(a) Worst-Case Operations vs. Pixel Count $n = N^2$', pad=10)
    ax1.set_xlabel(r'Total Pixels $n$ (thousands)')
    ax1.set_ylabel('Exact Operations (millions)')
    ax1.grid(True, linestyle='--', alpha=0.45, color='#CBD5E1')
    ax1.legend(loc='upper left', frameon=True, facecolor='white', edgecolor='#E2E8F0', fontsize=8.8)

    # Right panel: Normalized Ops per Pixel T(n)/n vs log2(N) = log4(n)
    ax2.plot(log4n, std_ops / ns, '-o', color='#2563EB', lw=2.4, ms=6.5,
             mfc='white', mew=2.0, label=r'Standard $T(n)/n = \log_4 n + 1$ (grows linearly)')
    ax2.plot(log4n, sat_ops / ns, '-s', color='#059669', lw=2.4, ms=6.0,
             mfc='white', mew=2.0, label=r'Prefix-Sum SAT $T_{\mathrm{opt}}(n)/n \approx 7/3$ (constant)')
    for x_v, y_s, y_o, n_lbl in zip(log4n, std_ops / ns, sat_ops / ns, Ns):
        ax2.annotate(f'{y_s:.0f}', (x_v, y_s + 0.45), ha='center', fontsize=8.5, color='#1D4ED8', fontweight='bold')
        if n_lbl in (16, 128, 512):
            ax2.annotate(f'{y_o:.2f}', (x_v, y_o - 0.8), ha='center', fontsize=8.3, color='#047857', fontweight='bold')
    ax2.set_xticks(log4n)
    ax2.set_xticklabels([f'{int(d)}\n({int(N)}²)' for d, N in zip(log4n, Ns)], fontsize=8.5)
    ax2.set_ylim(0, 11.8)
    ax2.set_title(r'(b) Amortized Work per Pixel $T(n)/n$ vs. Tree Depth $\log_4 n$', pad=10)
    ax2.set_xlabel(r'Recursion Depth $h = \log_4 n$ (Grid $N \times N$)')
    ax2.set_ylabel(r'Operations per Pixel ($T(n)/n$)')
    ax2.grid(True, linestyle='--', alpha=0.45, color='#CBD5E1')
    ax2.legend(loc='upper left', frameon=True, facecolor='white', edgecolor='#E2E8F0', fontsize=8.8)

    plt.tight_layout(w_pad=2.2)
    path = os.path.join(OUT_DIR, 'fig3_complexity_comparison.png')
    fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', path)


def generate_fig4_rate_distortion():
    """Sweeps threshold tau on Alpine Dusk (512x512) to plot PSNR vs Compression Ratio & Leaf pruning."""
    img = make_alpine_image(512)
    taus = [0, 2, 4, 7, 10, 14, 18, 22, 26, 30, 35]
    psnrs, ratios, leaves_list, savings_list = [], [], [], []
    for t in taus:
        _, _, nodes, leaves, psnr, ratio, qbytes = build_quadtree_np(img, t)
        psnrs.append(55.0 if not math.isfinite(psnr) else psnr)
        ratios.append(ratio)
        leaves_list.append(leaves)
        savings_list.append((1.0 - qbytes / (512 * 512 * 3)) * 100.0)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.3), dpi=300)
    fig.patch.set_facecolor('white')

    # Left: PSNR vs Compression Ratio on log-scale X-axis
    ax1.plot(ratios[1:], psnrs[1:], '-o', color='#2563EB', lw=2.3, ms=6.2, mfc='white', mew=2.0)
    ax1.set_xscale('log')
    ax1.set_xticks([20, 40, 80, 150, 250])
    ax1.set_xticklabels(['20×', '40×', '80×', '150×', '250×'])
    ax1.xaxis.set_minor_formatter(plt.NullFormatter())
    offsets = {2: (6, -3), 4: (6, 4), 7: (6, 4), 10: (6, 4), 18: (6, 5), 26: (6, 5), 35: (-28, 9)}
    for t, r_v, p_v in zip(taus[1:], ratios[1:], psnrs[1:]):
        if t in offsets:
            dx, dy = offsets[t]
            ax1.annotate(rf'$\tau={t}$', (r_v, p_v), xytext=(dx, dy),
                         textcoords='offset points', fontsize=8.5, color='#1E293B', fontweight='bold')
    ax1.set_title('(a) Rate–Distortion Curve (Alpine Dusk, 512×512)', pad=10)
    ax1.set_xlabel('Compression Ratio — Raw RGB / .qtree Bytes (log scale)')
    ax1.set_ylabel('Reconstruction Quality — PSNR (dB)')
    ax1.grid(True, which='both', linestyle='--', alpha=0.4, color='#CBD5E1')

    # Right: Leaf Count & Space Savings vs Threshold tau
    color_l = '#2563EB'
    color_s = '#059669'
    l1 = ax2.plot(taus, [lv / 1000.0 for lv in leaves_list], '-o', color=color_l, lw=2.2, ms=5.8,
                  mfc='white', mew=2.0, label='Active Leaf Quadrants $L$ (thousands)')
    ax2.set_xlabel(r'Error Threshold ($\tau$ RMSE)')
    ax2.set_ylabel('Leaf Quadrants $L$ (thousands)', color=color_l)
    ax2.tick_params(axis='y', labelcolor=color_l)
    ax2.grid(True, linestyle='--', alpha=0.45, color='#CBD5E1')

    ax2b = ax2.twinx()
    l2 = ax2b.plot(taus, savings_list, '--s', color=color_s, lw=2.0, ms=5.2,
                   mfc='white', mew=1.8, label='Storage Savings (%)')
    ax2b.set_ylabel('Storage Savings vs. Raw RGB (%)', color=color_s)
    ax2b.tick_params(axis='y', labelcolor=color_s)
    ax2b.set_ylim(20, 105)
    ax2.set_title(r'(b) Tree Pruning & Storage Savings vs. Threshold $\tau$', pad=10)

    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax2.legend(lines, labels, loc='center right', frameon=True, facecolor='white', edgecolor='#E2E8F0', fontsize=8.4)

    plt.tight_layout(w_pad=2.2)
    path = os.path.join(OUT_DIR, 'fig4_rate_distortion.png')
    fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', path)


if __name__ == '__main__':
    generate_fig1_decomposition()
    generate_fig2_recursion_tree()
    generate_fig3_complexity_comparison()
    generate_fig4_rate_distortion()

    # Copy host-verified live web app screenshots into report/figures for report & slides
    src_studio = r'C:\Users\abc\.gemini\antigravity\brain\c5958f10-b80d-4e38-8a15-b7a8ee887167\browser_evidence\e4dcc9a0-205d-46f4-9b31-5e19135e6c5f\final_step_36.png'
    src_tree = r'C:\Users\abc\.gemini\antigravity\brain\c5958f10-b80d-4e38-8a15-b7a8ee887167\browser_evidence\e4dcc9a0-205d-46f4-9b31-5e19135e6c5f\final_step_24.png'
    if os.path.exists(src_studio):
        shutil.copy2(src_studio, os.path.join(OUT_DIR, 'fig0_app_studio.png'))
        print('Copied app studio screenshot.')
    if os.path.exists(src_tree):
        shutil.copy2(src_tree, os.path.join(OUT_DIR, 'fig0_app_tree.png'))
        print('Copied app tree screenshot.')
