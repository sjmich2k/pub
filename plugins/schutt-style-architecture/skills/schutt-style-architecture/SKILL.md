---
name: "schutt-style-architecture"
description: "Draw a neural-network architecture figure in the style of the PaiNN paper's Fig. 2 (Schütt et al. 2021): a standalone HTML file with an inline SVG of lettered panels (whole model, then inner blocks), grey layer widths, italic math labels, PaiNN-style operators, a paper-style caption, and hover tooltips on every variable, block and operator. Use when the user asks for an architecture diagram or figure of a model, layer or operator, or for one 'like the PaiNN figure'."
---

# schutt-style-architecture: PaiNN-style architecture figures

Named after Kristof T. Schütt, first author of PaiNN ("Equivariant message passing for the
prediction of tensorial properties and molecular spectra", ICML 2021), whose Fig. 2 sets the look:
panel **a** the full model as a vertical stack, panels **b**, **c** the inner blocks in coloured
frames, layer widths in grey next to the arrows, `W • + b` boxes, ⊕ ⊙ Σ operators.

The output is one HTML file the user opens in a browser. `scripts/schutt.py` holds the
styles, tooltip script and drawing helpers; write a short figure script that imports it.
`examples/triangle_attention.py` is a complete worked figure.

## 1. Get the facts before drawing

The figure is only as good as its numbers. For every block, know its input and output width,
how many times it repeats, what is added to what, and what is not there.

1. **Paper first**: the architecture figure, the method section, equations, and any table of
   hyperparameters. Note page and equation numbers for the caption.
2. **Then the released code and configs**, when they exist, for widths, layer counts, head
   counts, activations, biases, dropout and residuals. Papers often leave these out or differ
   from the code. Pin the commit or revision you read.
3. **Weights, if public**: read tensor shapes without loading the model, e.g. a safetensors
   header via two HTTP range requests (8-byte length, then the JSON header). Never unpickle an
   untrusted checkpoint to get shapes.
4. **Cross-check**: compute the parameter count from the widths you found and compare it with
   the paper or model card. If it does not match, something is missing from the drawing.
5. Record **code-only facts** (no residual, no positional encoding, an unused branch, a
   discrepancy between paper and code). Draw what the code does and say so in the caption and the source note.

If the user only wants the general form of an operator (e.g. "triangle attention in general"),
take the original paper's algorithm and its reference implementation's defaults, and say which.

## 2. Plan the panels

- **a**: the whole model, top to bottom. Inputs as italic math labels at the top. Each repeated
  stage is shown once with a `×N` loop, or unrolled when the stages differ (as PaiNN does with message/update).
  Separately trained models side by side in dashed `frm` boxes, each titled with its name and
  parameter count. Analytic or non-learned terms in `phys` colour.
- **b, c, ...**: one panel per non-trivial block, inside a coloured frame (`pa`, `pb`, `pc`) with
  the block name as a bold title at the bottom right (or bottom left if a line passes there).
  Each panel's inputs at the top match the labels used in panel a.
- For a conceptual operator, a panel may instead be a small graph (nodes and edges) or a matrix
  view (cells coloured by role) with a legend.
- Typical size: viewBox 1450 wide, 900 to 1025 high; three panels of about 450 each. Leave
  80 units at the top for input labels, and room below the frames for output labels.

Colour by role and keep one meaning per colour within a figure: `emb` green (embedding,
LayerNorm), `msg` orange (message passing, attention, convolution), `upd` yellow (update, pair
blocks), `out` cyan (linear layers, MLP heads), `alt` pink (special readouts: Cholesky,
equilibration, gates), `phys` lilac (analytic terms), `drop` grey (dropout).

## 3. Draw

```python
import sys; sys.path.insert(0, r"<this skill>/scripts")
from schutt import Fig, S, P, B          # S = subscript, P = superscript, B = bold vector

f = Fig(1450, 900)
f.panel_letter(24, 44, "a")
f.label(150, 46, S("Z", "i", 14), tip=("Z_i — atomic number", "Input. ..."))
f.arrow("M150 54 V75")
f.box(100, 75, 100, 28, "emb", "embedding", tip=("Element embedding", "..."))
f.dim(158, 126, "16×16")
f.linear(95, 505, tip=("Energy head, layer 1", "256 → 128."))
f.oplus(150, 235, tip=("Residual add", "a ← a + Δa"))
f.residual(150, 112, 85, 235)            # skip line around a block into ⊕
f.loop(150, 280, 165, 70, "×8", tip=("8 layers", "..."))
f.frame(560, 80, 420, 780, "pa"); f.title(968, 846, "IPA")
f.write("model-architecture.html", title="X architecture", caption=CAPTION, source=SOURCE)
```

Rules that keep it readable:

- **Every** input, intermediate variable, block and operator gets a tooltip `(title, body)`.
  The body says what it is, its shape or width, and anything surprising (from code, not paper).
  Tooltips appear above the cursor; that is built in.
- Widths go in grey `dim` text just right of the arrow they describe, never on the line.
- Math labels: `m` / `ms` italic serif; vectors with `B(...)`; subscripts with `S(...)`, which
  resets the baseline. Words in blocks: `w`, `wb`, `ws`; `W • + b` via `linear()` or `lc="op"`.
- When a line must cross another, draw the first line, then `hop()` over the crossing, then the
  second line. When a line runs behind text, add `halo` to the text class.
- Lines are plain paths with `M`, `H`, `V` (and `L`); keep them orthogonal.
- Keep a dashed box (`dash=True`) for something that applies only sometimes (e.g. only at t ≥ 2).

## 4. Caption and source note

Caption in paper style, starting `<b>Fig.</b> The architecture of X with the full model (<b>a</b>)
as well as ...`, then one or two sentences per panel: what flows where, repeat counts, widths
that matter, and the code-only facts. The source note says exactly where the widths came from
(paper sections, repository and commit, config files, weight revision), and the parameter-count
check.

## 5. Check before handing over

1. Open the file in a browser and take a screenshot; zoom into each panel. Look for labels on
   lines, text overflowing boxes, arrows ending inside boxes, crossings without a hop.
2. Test one tooltip with JavaScript: dispatch `mouseenter` and `mousemove` on an element with
   `data-tip` and confirm `#tt` becomes visible and sits above the pointer.
3. Count tooltips (`write()` returns the number) and make sure no visible symbol lacks one.
4. If the user asks for more height, scale all y coordinates in the figure script (or multiply
   the numbers you pass) and the viewBox height. Do not stretch the SVG, which distorts text.

## Where to save

Follow the project's conventions. If the figure explains one paper and the project keeps notes per
paper, save it with that paper's notes and link it from them. Otherwise ask, or save next to the
code it describes. Keep the figure script only if the user wants to regenerate the figure later.
