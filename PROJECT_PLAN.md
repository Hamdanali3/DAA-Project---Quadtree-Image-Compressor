# Project Plan: Quadtree Image Compressor — Design & Analysis of Algorithms (DAA)

## 1. Project Overview & Objectives
This project implements **QuadStudio**, an interactive web-based **Quadtree Image Compressor**, accompanied by a formal academic **LaTeX Report** and a **Presentation Deck**. The project demonstrates how a classical hierarchical spatial data structure (the **Region Quadtree**) and a recursive **Divide-and-Conquer** algorithm achieve adaptive lossy image compression, and rigorously proves its asymptotic time and space complexities using three fundamental DAA recurrence-solving techniques:
1. **Iteration (Unrolling / Expansion) Method**
2. **Substitution Method (Mathematical Induction — Upper $O$ and Lower $\Omega$ Bounds)**
3. **Recursion Tree Method**

---

## 2. Core Algorithmic & Mathematical Blueprint

### 2.1 Problem Input & Parameterization
- Input image is resized/padded to a square $N \times N$ pixel grid where $N = 2^k$ ($k \in \mathbb{Z}_{\ge 0}$).
- Total pixel count: $n = N^2 = 4^k$.
- User-controlled parameters:
  - **Error Threshold ($\tau$):** Maximum allowed color error (weighted RGB Mean Squared Error / standard deviation) before a quadrant subdivides.
  - **Maximum Depth ($D_{\max}$):** Upper bound on recursion depth ($1 \le D_{\max} \le \log_2 N = \log_4 n$).

### 2.2 Data Structure: Region Quadtree
Each `QuadNode` represents a square region $(x, y, \text{size})$:
- `x, y, size`: Region origin and side length ($\text{size}^2$ pixels).
- `depth`: Level in the tree (root at depth $0$).
- `r, g, b`: Mean RGB color of pixels in the region.
- `error`: Root Mean Squared Error (RMSE) / variance of pixels in the region.
- `isLeaf`: Boolean flag.
- `children[4]`: Pointers to `NW`, `NE`, `SW`, `SE` quadrants (or `null` if leaf).

**Key Structural Properties (for $n = 4^k$ pixels):**
- Maximum tree height: $h = \log_4 n = \log_2 N$.
- Maximum number of leaves: $n$.
- Maximum total nodes (full 4-ary tree):
  $$M_{\max}(n) = \sum_{i=0}^{\log_4 n} 4^i = \frac{4n - 1}{3} = \Theta(n)$$

### 2.3 Core Algorithms & Recurrence Relations

| Mode | Per-Node Region Stats Cost | Worst-Case Recurrence ($\tau = 0$) | Tight Time Complexity | Auxiliary Space |
| :--- | :--- | :--- | :--- | :--- |
| **Standard Recursive Quadtree** *(Primary)* | Direct pixel scan: $\Theta(m)$ for block of $m$ pixels | $T(n) = 4T(n/4) + cn,\; T(1) = c_0$ | $\Theta(n \log n)$ | $\Theta(n)$ tree + $O(\log n)$ stack |
| **Summed-Area Table (SAT) Quadtree** *(Optimization)* | $O(1)$ via 2D prefix sums (after $\Theta(n)$ build) | $T_{\text{opt}}(n) = 4T_{\text{opt}}(n/4) + c,\; T_{\text{opt}}(1) = c_0$ | $\Theta(n)$ | $\Theta(n)$ SAT + $\Theta(n)$ tree + $O(\log n)$ stack |

---

## 3. Repository Architecture

```text
DAA_Project/
├── PROJECT_PLAN.md                        # This master blueprint
├── README.md                              # Setup, usage, and presentation guide
├── app/                                   # Interactive Web Application
│   ├── index.html                         # Main workspace UI (Compressor, Tree Explorer, Benchmark)
│   ├── styles.css                         # Clean technical studio UI design system
│   ├── server.js                          # Zero-dependency Node.js static server
│   ├── package.json                       # Convenience npm scripts
│   └── js/
│       ├── quadtree.js                    # QuadNode, Standard O(n log n) & SAT O(n) builders, PSNR, .qtree codec
│       ├── samples.js                     # High-detail procedural sample images (works offline immediately)
│       ├── treeVisualizer.js              # Interactive Quadtree & Recursion Tree level/node explorer + build animation
│       ├── benchmark.js                   # Empirical timing & operation-count benchmarker (N = 16..512)
│       └── main.js                        # App controller, drag-drop upload, before/after wipe, node hover inspector
├── report/                                # Formal Academic Report
│   ├── DAA_Quadtree_Report.tex            # Publication-ready LaTeX source (Overleaf / TeX Live compatible)
│   ├── DAA_Quadtree_Report.html           # Self-contained KaTeX-rendered HTML academic report
│   ├── DAA_Quadtree_Report.pdf            # Print-ready PDF compiled cleanly from the academic report
│   └── figures/                           # High-DPI diagrams & benchmark charts (300 DPI PNG)
└── presentation/                          # Well-Formatted Slide Deck
    ├── DAA_Quadtree_Presentation.pptx     # 15-slide 16:9 PowerPoint presentation with rendered LaTeX equations
    ├── DAA_Quadtree_Presentation.html     # Interactive browser-based 16:9 presentation with live KaTeX math
    └── build_presentation.py              # Reproducible Python generator script
```

---

## 4. Implementation Milestones

### Phase 1: Interactive Web Application (`app/`)
1. **Core Engine (`quadtree.js`):**
   - Implement `QuadNode` and recursive `buildQuadtreeStandard` ($T(n) = 4T(n/4) + cn$) with exact pixel-visit & node-visit instrumentation counters.
   - Implement `buildQuadtreeSAT` ($T(n) = 4T(n/4) + c$) using 6 2D integral tables ($R, G, B, R^2, G^2, B^2$) for $O(1)$ mean & variance evaluation.
   - Implement compact binary `.qtree` serialization/deserialization (1-bit internal/leaf flag + 3-byte RGB per leaf) to demonstrate real byte-level compression ratio alongside PSNR (dB) quality measurement.
2. **Visual Studio UI (`index.html`, `styles.css`, `main.js`):**
   - Built-in procedural gallery (Geometric Sunset, Radial Mandala, Mondrian Blocks, Nebula Swirl) + drag-and-drop user image upload.
   - Interactive controls: Error Threshold slider ($\tau$), Max Depth slider ($D_{\max}$), Algorithm Mode toggle (Standard vs. SAT), Grid Overlay toggle, and Before/After interactive comparison wipe slider.
   - Hover-to-Inspect Quadrant Lens showing `(x, y, size, depth, RMSE, mean RGB)` live on the canvas.
   - Step-by-step animated build playback (level-by-level or DFS traversal animation).
   - Export compressed image as PNG or serialized `.qtree` binary file (and re-import `.qtree` to verify lossless quadtree reconstruction!).
3. **Tree & Complexity Lab (`treeVisualizer.js`, `benchmark.js`):**
   - Interactive **Depth Distribution & Recursion Tree Breakdown** showing actual nodes, leaves, and pixel operations at every level $i = 0 \dots \log_4 n$ compared against theoretical worst-case $4^i$.
   - Live **Empirical Complexity Benchmarker** running $N \in \{16, 32, 64, 128, 256, 512\}$ ($n = 256$ to $262{,}144$ pixels) at $\tau = 0$, plotting real execution time and operation counts against theoretical $n \log_4 n$ and $n$ curves.

### Phase 2: Verification & Empirical Assets (`report/figures/`)
1. Launch the web app locally and test every feature in a real browser (image upload/presets, threshold/depth controls, wipe comparison, grid overlay, tree animation, `.qtree` export, and benchmark tab).
2. Capture crisp screenshots of the running application for the report and presentation.
3. Run a Python verification script (`matplotlib` + `PIL` + `numpy`) to generate 300-DPI publication figures:
   - `fig1_quadtree_decomposition.png`: Original vs. compressed quadtree grid across 4 thresholds ($\tau = 5, 15, 30, 55$) with PSNR & node counts.
   - `fig2_recursion_tree.png`: Crisp vector-style Recursion Tree diagram for $T(n) = 4T(n/4) + cn$ showing level costs summing to $cn$.
   - `fig3_complexity_comparison.png`: Empirical runtime & pixel-operation counts comparing Standard $\Theta(n \log n)$ vs. SAT $\Theta(n)$ across $n = 16^2 \dots 512^2$.
   - `fig4_rate_distortion.png`: Trade-off plot of Compression Ratio & Leaf Count vs. PSNR (dB) as threshold $\tau$ varies.

### Phase 3: Formal Academic Report (`report/`)
1. Write `DAA_Quadtree_Report.tex` containing complete LaTeX math, pseudocode (`algorithm`/`algpseudocode`), TikZ diagrams, tables, and figures covering:
   - Introduction & Web Application Overview
   - Region Quadtree Data Structure (Formal definitions, node layout, 4-ary tree proofs)
   - Compression, Decompression & `.qtree` Serialization Algorithms (Standard & SAT)
   - Recurrence Formulation ($T(n) = 4T(n/4) + cn$ and $T_{\text{opt}}(n) = 4T_{\text{opt}}(n/4) + c$)
   - **Time Complexity Analysis — 3 Full Methods:**
     1. Iteration (Expansion) Method
     2. Substitution Method (Upper Bound $O$ + Lower Bound $\Omega$ + Tight $\Theta$; plus lower-order subtraction for SAT)
     3. Recursion Tree Method (Diagram + Level Table + Summation)
   - Space Complexity Analysis (Tree nodes, call stack, compressed storage, SAT trade-off)
   - Experimental Evaluation & Conclusion
2. Build matching `DAA_Quadtree_Report.html` (KaTeX math + print styling) and compile `DAA_Quadtree_Report.pdf`.

### Phase 4: Formatted Presentation (`presentation/`)
1. Generate `DAA_Quadtree_Presentation.pptx` (15 slides, 16:9 widescreen, high-DPI LaTeX math images, clean typography, app screenshots, recursion tree, and empirical plots) covering:
   - Title & Agenda
   - Topic Introduction & Problem Motivation
   - Web Application Showcase (`QuadStudio`)
   - Region Quadtree Data Structure
   - Divide-and-Conquer Compression Algorithm & Pseudocode
   - Recurrence Relation Setup
   - Time Complexity — Iteration Method
   - Time Complexity — Substitution Method (Upper & Lower Bounds)
   - Time Complexity — Recursion Tree Method
   - Space Complexity & SAT Optimization Comparison
   - Experimental Results & Live Demo Takeaways
2. Build matching interactive `DAA_Quadtree_Presentation.html` for browser-based presenting.
3. Visually verify the web app, PDF report pages, and PowerPoint slide renders to guarantee polished formatting.
