# QuadStudio — Adaptive Image Compression Using Region Quadtrees (DAA Project)

Complete Design and Analysis of Algorithms (DAA) course project implementing a visual **Region Quadtree Image Compressor** web application, a full **LaTeX academic report** (with Iteration, Substitution, and Recursion Tree complexity proofs), and a **15-slide formatted presentation**.

---

## Project Structure

```text
DAA_Project/
├── PROJECT_PLAN.md                         # Structured project blueprint & architecture
├── README.md                               # This guide
├── app/                                    # Interactive Web Application (QuadStudio)
│   ├── index.html                          # 3-tab Studio: Compressor, Tree Inspector, Benchmark Lab
│   ├── styles.css                          # Clean editorial UI styling
│   ├── server.js                           # Zero-dependency Node.js local web server
│   ├── package.json
│   └── js/
│       ├── quadtree.js                     # QuadNode, Standard Θ(n log n) & SAT Θ(n) engines, .qtree codec
│       ├── samples.js                      # 4 built-in procedural test images
│       ├── treeVisualizer.js               # Live 4-level Quadtree diagram & level-cost table
│       ├── benchmark.js                    # Worst-case (τ = 0) complexity profiler (N = 16..512)
│       └── main.js                         # UI state, split wipe, hover inspector, animations
├── report/
│   ├── DAA_Quadtree_Report.tex             # Full Overleaf / TeX Live LaTeX academic report
│   ├── DAA_Quadtree_Report.html            # KaTeX-rendered academic report (Print → Save as PDF)
│   └── figures/                            # 300-DPI figures & live application screenshots
├── presentation/
│   ├── DAA_Quadtree_Presentation.html      # 15-slide 16:9 interactive presentation (KaTeX math + Print PDF)
│   └── build_pptx.py                       # Script to generate DAA_Quadtree_Presentation.pptx (PowerPoint)
└── scripts/
    └── generate_figures.py                 # Reproducible Python figure generator (300 DPI)
```

---

## 1. Running the Web Application (`QuadStudio`)

No external dependencies or build steps are required:

```powershell
node app/server.js
```

Then open **http://127.0.0.1:3000** in your browser.

### Key Interactive Features
- **Compressor Studio:** Upload any PNG/JPG or pick from 4 procedural scenes (*Alpine Dusk*, *Bauhaus Poster*, *Orbital Eclipse*, *Koi Pond*), tune Error Threshold ($\tau$) and Max Depth ($D_{\max}$), toggle the quadtree grid, drag the Before/After wipe handle, hover over any quadrant for live metadata, animate level-by-level splitting, and export/re-import real compact binary `.qtree` files.
- **Quadtree & Recursion Tree Inspector:** Visualizes the live 4-ary tree topology (`d = 0..3`) and audits observed active nodes and operations per level against theoretical worst-case $4^i$ and $cn$.
- **Complexity Benchmark Lab:** Profiles worst-case ($\tau = 0$) builds across $N \in \{16, 32, 64, 128, 256, 512\}$, comparing **Standard Recursive $\Theta(n \log n)$** against **Summed-Area Table $\Theta(n)$**.

---

## 2. Academic Report (LaTeX + Printable HTML/PDF)

- **Overleaf / LaTeX:** Upload `report/DAA_Quadtree_Report.tex` along with `report/figures/` to Overleaf (or compile locally with `pdflatex DAA_Quadtree_Report.tex`). Update your names, roll numbers, university, and instructor macros at the top of the `.tex` file.
- **Instant Browser Preview & PDF Export:** Open `report/DAA_Quadtree_Report.html` in Chrome or Edge (with internet access for KaTeX math fonts) and click **Print / Save as PDF**.

### Analytical Methods Included
1. **Iteration (Unrolling / Expansion) Method** — $T(n) = 4^i T(n/4^i) + i \cdot cn \implies c_0 n + c n \log_4 n = \Theta(n \log n)$ (plus SAT geometric sum $\Theta(n)$).
2. **Substitution Method (Mathematical Induction)** — Full upper bound $O(n \log n)$ ($d = c_0 + c$), lower bound $\Omega(n \log n)$ ($d' = c$), and SAT lower-order subtraction ($dn - b$).
3. **Recursion Tree Method** — Full CLRS-style diagram + level-by-level summation table verifying $\sum_{i=0}^{\log_4 n - 1} cn + c_0 n = \Theta(n \log n)$.
4. **Space Complexity Analysis** — Worst-case $\Theta(n)$ vs. adaptive $\Theta(L)$ tree storage, $O(\log n)$ DFS call stack, and SAT auxiliary memory trade-off.

---

## 3. Presentation Deck (HTML + PowerPoint `.pptx`)

- **Interactive Browser Presentation (Ready Now):** Open `presentation/DAA_Quadtree_Presentation.html` in Chrome/Edge. Navigate with `←` / `→` or `Spacebar`, press `F` for fullscreen, or click **Print / Save PDF** for 16:9 PDF slides.
- **Generate Native PowerPoint (`.pptx`):**
  ```powershell
  pip install python-pptx
  python presentation/build_pptx.py
  ```
  *(Generates `presentation/DAA_Quadtree_Presentation.pptx` with 15 formatted 16:9 widescreen slides and 300-DPI rendered LaTeX equations.)*
- **Refresh High-DPI Report Figures (Optional):**
  ```powershell
  python scripts/generate_figures.py
  ```
