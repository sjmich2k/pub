"""schutt.py (schutt-style-architecture skill): draw neural-network architecture figures in the style of the PaiNN paper's Fig. 2.

A figure is one standalone HTML file: an inline SVG (panels a, b, c ...), a caption in
paper style, a source note, and hover tooltips on every variable, block and operator.

Usage (from a figure script):

    import sys; sys.path.insert(0, r"<path to this scripts folder>")
    from schutt import Fig, S, P, B

    f = Fig(width=1450, height=900)
    f.panel_letter(24, 44, "a")
    f.label(150, 46, S("Z", "i"), tip=("Z_i — atomic number", "Input ..."))
    f.arrow("M150 54 V75")
    f.box(100, 75, 100, 28, "emb", "embedding", tip=("Embedding", "..."))
    ...
    f.write("out.html", title="X architecture", caption="<b>Fig.</b> ...", source="Widths from ...")

Coordinates are SVG user units in a viewBox of width x height. Lines are drawn in the
order they are added, so add a `hop` after the line that should look interrupted and
before the line that passes over it.
"""
import html as _html
import math as _math

# ------------------------------------------------------------------ text helpers

def S(base, sub, size=13, dy=5):
    """base with a subscript; the zero-width tspan resets the baseline for what follows."""
    return '%s<tspan font-size="%d" dy="%d">%s</tspan><tspan dy="-%d">&#8203;</tspan>' % (base, size, dy, sub, dy)


def P(base, sup, size=13, dy=8):
    """base with a superscript."""
    return '%s<tspan font-size="%d" dy="-%d">%s</tspan><tspan dy="%d">&#8203;</tspan>' % (base, size, dy, sup, dy)


def B(t):
    """Bold upright (vectors and matrices) inside an italic math label."""
    return '<tspan class="bv">%s</tspan>' % t


# ------------------------------------------------------------------ styles and script

CSS = """
  body { margin: 0; padding: 24px 32px; background: #fff; color: #111;
         font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }
  figure { margin: 0 auto; max-width: 1450px; }
  svg { width: 100%; height: auto; display: block; }
  figcaption { font-family: "Times New Roman", Times, serif; font-size: 19px; line-height: 1.45; margin-top: 10px; }
  figcaption b { font-variant: small-caps; }
  .src { font-size: 13px; color: #666; margin-top: 14px; }
  .hint { font-size: 13px; color: #888; margin: 0 0 6px; }

  .ln  { stroke: #111; stroke-width: 2.4; fill: none; }
  .ar  { marker-end: url(#tip); }
  .hop { stroke: #fff; stroke-width: 10; fill: none; }
  .bx  { stroke: #111; stroke-width: 2; fill: #fff; }
  .dash { stroke-dasharray: 6 4; }
  .frm { fill: none; stroke: #777; stroke-width: 1.6; stroke-dasharray: 7 5; }

  /* block fills: pick by role, keep one meaning per colour within a figure */
  .emb  { fill: #b6e3a3; }   /* embeddings, normalisation */
  .msg  { fill: #f6a679; }   /* message passing, attention, convolution */
  .upd  { fill: #fbe08a; }   /* update / pair blocks */
  .out  { fill: #8fd8f2; }   /* linear layers, readout MLPs */
  .alt  { fill: #f4b6cc; }   /* special readouts (Cholesky, charge equilibration, gates) */
  .phys { fill: #d9ccf2; }   /* analytic / non-learned terms */
  .drop { fill: #eeeeee; }   /* dropout and other training-only ops */
  .pa { fill: #fcc8a4; stroke: #111; stroke-width: 2.4; }  /* panel frame, orange */
  .pb { fill: #fdeeb2; stroke: #111; stroke-width: 2.4; }  /* panel frame, yellow */
  .pc { fill: #dff3fb; stroke: #111; stroke-width: 2.4; }  /* panel frame, blue */

  text { fill: #111; }
  .w   { font: 600 16px "Helvetica Neue", Helvetica, Arial, sans-serif; }
  .wb  { font: 700 17px "Helvetica Neue", Helvetica, Arial, sans-serif; }
  .ws  { font: 600 14px "Helvetica Neue", Helvetica, Arial, sans-serif; }
  .op  { font: 700 21px "Times New Roman", Times, serif; }
  .opsm { font: 700 17px "Times New Roman", Times, serif; }
  .m   { font: italic 21px "Times New Roman", Times, serif; }
  .ms  { font: italic 17px "Times New Roman", Times, serif; }
  .bv  { font-weight: 700; font-style: normal; }
  .d   { font: 13.5px "Helvetica Neue", Helvetica, Arial, sans-serif; fill: #8a8a8a; }
  .mt  { font: 700 15px "Helvetica Neue", Helvetica, Arial, sans-serif; fill: #555; }
  .sub { font: 700 17px "Helvetica Neue", Helvetica, Arial, sans-serif; fill: #444; }
  .pl  { font: 700 30px "Helvetica Neue", Helvetica, Arial, sans-serif; }
  .ttl { font: 700 27px "Helvetica Neue", Helvetica, Arial, sans-serif; }
  .halo { paint-order: stroke; stroke: #fff; stroke-width: 7px; stroke-linejoin: round; }

  [data-tip] { cursor: help; pointer-events: bounding-box; }
  g.tip:hover rect, g.tip:hover circle, use[data-tip]:hover, rect[data-tip]:hover { filter: brightness(0.88); }
  text[data-tip]:hover, text[data-tip]:hover tspan { fill: #b4441a; }
  #tt { position: fixed; z-index: 10; max-width: 340px; padding: 9px 12px; border-radius: 6px;
        background: #1d1d1f; color: #f5f5f7; font: 13.5px/1.45 "Helvetica Neue", Helvetica, Arial, sans-serif;
        box-shadow: 0 4px 16px rgba(0,0,0,.25); pointer-events: none; opacity: 0; transition: opacity .08s; }
  #tt b { display: block; font-size: 14.5px; margin-bottom: 3px; color: #fff; }
"""

SCRIPT = """<div id="tt"></div>
<script>
(() => {
  const tt = document.getElementById("tt");
  const esc = t => t.replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
  document.querySelectorAll("[data-tip]").forEach(el => {
    el.addEventListener("mouseenter", () => {
      const [t, b] = el.dataset.tip.split("||");
      tt.innerHTML = "<b>" + esc(t) + "</b>" + esc(b || "");
      tt.style.opacity = 1;
    });
    el.addEventListener("mouseleave", () => { tt.style.opacity = 0; });
    el.addEventListener("mousemove", e => {   // always above the cursor, centred, kept on screen
      const pad = 14, w = tt.offsetWidth, h = tt.offsetHeight;
      const x = Math.min(Math.max(e.clientX - w / 2, 8), innerWidth - w - 8);
      const y = Math.max(e.clientY - h - pad, 8);
      tt.style.left = x + "px"; tt.style.top = y + "px";
    });
  });
})();
</script>"""

DEFS = """<defs>
  <marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
    <path d="M0 0 L10 5 L0 10 z" fill="#111"/>
  </marker>
  <g id="oplus"><circle r="16" class="bx"/><path d="M-8 0 H8 M0 -8 V8" class="ln" style="stroke-width:2"/></g>
  <g id="odot"><circle r="16" class="bx"/><circle r="4.5" fill="none" stroke="#111" stroke-width="2"/></g>
  <g id="otimes"><circle r="16" class="bx"/><path d="M-6 -6 L6 6 M6 -6 L-6 6" class="ln" style="stroke-width:2"/></g>
</defs>"""


def _tip(t):
    """t = (title, body). Returned as a data-tip attribute; '||' separates title and body."""
    if not t:
        return ""
    return ' data-tip="%s"' % _html.escape(t[0] + "||" + t[1], quote=True)


class Fig:
    def __init__(self, width=1450, height=900, extra_css=""):
        self.width, self.height = width, height
        self.extra_css = extra_css
        self.el = []

    # ---------------------------------------------------------------- lines
    def line(self, d, arrow=False, cls="ln"):
        """SVG path data with M/H/V/L commands. arrow=True puts an arrowhead at the end."""
        self.el.append('<path class="%s%s" d="%s"/>' % (cls, " ar" if arrow else "", d))

    def arrow(self, d, cls="ln"):
        self.line(d, True, cls)

    def hop(self, d):
        """White gap drawn over an earlier line, so a later line seems to pass over it."""
        self.el.append('<path class="hop" d="%s"/>' % d)

    # ---------------------------------------------------------------- text
    def label(self, x, y, inner, cls="m", anchor="middle", tip=None, extra=""):
        """Math or word label. cls: m / ms (italic serif), w / wb / ws (sans), d (grey dims), ttl, pl, sub, mt.
        Add ' halo' to cls when a line passes behind the text."""
        self.el.append('<text class="%s" x="%s" y="%s" text-anchor="%s"%s%s>%s</text>'
                       % (cls, x, y, anchor, _tip(tip), extra, inner))

    def dim(self, x, y, text, anchor="start"):
        """Grey layer-size annotation; place it right of the line it describes, never on it."""
        self.label(x, y, text, "d", anchor)

    def panel_letter(self, x, y, letter):
        self.label(x, y, letter, "pl", "start")

    def title(self, x, y, text, anchor="end", size=None):
        """Bold block name inside a panel frame (bottom right in PaiNN)."""
        self.label(x, y, text, "ttl", anchor, extra=' font-size="%s"' % size if size else "")

    # ---------------------------------------------------------------- shapes
    def frame(self, x, y, w, h, cls="pa"):
        """Coloured panel background (pa orange, pb yellow, pc blue) or dashed grouping box (frm)."""
        self.el.append('<rect class="%s" x="%s" y="%s" width="%s" height="%s"%s/>'
                       % (cls, x, y, w, h, ' rx="6"' if cls == "frm" else ""))

    def box(self, x, y, w, h, fill, text, tip=None, lc="w", dash=False, dy=6):
        """Block with a centred label. fill: emb msg upd out alt phys drop or '' (white).
        lc: label class (w, wb, ws, op for 'W • + b', opsm, ms)."""
        self.el.append('<g class="tip"%s><rect class="bx %s%s" x="%s" y="%s" width="%s" height="%s" rx="2"/>'
                       '<text class="%s" x="%s" y="%s" text-anchor="middle">%s</text></g>'
                       % (_tip(tip), fill, " dash" if dash else "", x, y, w, h, lc, x + w / 2, y + h / 2 + dy, text))

    def linear(self, x, y, w=110, h=28, tip=None, bias=True, fill="out"):
        """The PaiNN-style 'W • + b' block."""
        self.box(x, y, w, h, fill, "W • + b" if bias else "W •",
                 tip or ("W • + b — linear layer" if bias else "W • — linear map without bias",
                         "Affine map with learned weights. Grey numbers give the output width."), lc="op")

    def op(self, cx, cy, text, tip=None, r=16, size=None):
        """Circle operator with a text symbol (Σ_j, ‖•‖, √Tr, σ ...)."""
        self.el.append('<g class="tip"%s><circle class="bx" cx="%s" cy="%s" r="%s"/>'
                       '<text class="ms" x="%s" y="%s" text-anchor="middle"%s>%s</text></g>'
                       % (_tip(tip), cx, cy, r, cx, cy + 6, ' font-size="%s"' % size if size else "", text))

    def oplus(self, cx, cy, tip=("Add", "Element-wise sum.")):
        self.el.append('<use href="#oplus" x="%s" y="%s"%s/>' % (cx, cy, _tip(tip)))

    def odot(self, cx, cy, tip=("Element-wise product", "Hadamard product of the two inputs.")):
        self.el.append('<use href="#odot" x="%s" y="%s"%s/>' % (cx, cy, _tip(tip)))

    def otimes(self, cx, cy, tip=("Outer / tensor product", "")):
        self.el.append('<use href="#otimes" x="%s" y="%s"%s/>' % (cx, cy, _tip(tip)))

    def node(self, cx, cy, text, r=22):
        """Graph node (white circle with an italic letter) for conceptual panels."""
        self.el.append('<circle cx="%s" cy="%s" r="%s" fill="#fff" stroke="#111" stroke-width="2.2"/>' % (cx, cy, r))
        self.label(cx, cy + 7, text, "m")

    def edge(self, p, q, tip=None, color="#111", width=3, dash=False, gap=26):
        """Arrow between two graph nodes, shortened so it stops at the node circles; wide invisible hover target."""
        (x1, y1), (x2, y2) = p, q
        d = _math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / d, (y2 - y1) / d
        a = (x1 + ux * gap, y1 + uy * gap); b = (x2 - ux * (gap + 4), y2 - uy * (gap + 4))
        self.el.append('<g class="tip"%s><path d="M%.1f %.1f L%.1f %.1f" stroke="%s" stroke-width="%s" fill="none"%s style="marker-end:url(#tip)"/>'
                       '<path d="M%.1f %.1f L%.1f %.1f" stroke="transparent" stroke-width="16"/></g>'
                       % (_tip(tip), *a, *b, color, width, ' stroke-dasharray="8 5"' if dash else "", *a, *b))

    def cell(self, x, y, w, h, fill="#fff", tip=None):
        """Matrix cell for matrix-view panels."""
        self.el.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="#bbb" stroke-width="1"%s/>'
                       % (x, y, w, h, fill, _tip(tip)))

    def raw(self, svg):
        self.el.append(svg)

    # ---------------------------------------------------------------- repeat and residual idioms
    def loop(self, x_main, y_from, y_to, x_side, label, tip=None, label_side="left"):
        """'×N' repeat: a line from y_from on the main line, out to x_side, back up to y_to, arrow into the main line."""
        self.line("M%s %s H%s V%s" % (x_main, y_from, x_side, y_to))
        self.arrow("M%s %s H%s" % (x_side, y_to, x_main - 2 if x_side < x_main else x_main + 2))
        lx = x_side - 4 if label_side == "left" else x_side + 4
        self.label(lx, (y_from + y_to) / 2 + 6, label, "wb", "end" if label_side == "left" else "start", tip)

    def residual(self, x_main, y_branch, x_side, cy_plus, tip=("Residual add", "Output added to the block input.")):
        """Skip line from the main line at y_branch, around the block at x_side, into ⊕ centred at (x_main, cy_plus)."""
        self.arrow("M%s %s H%s V%s H%s" % (x_main, y_branch, x_side, cy_plus, x_main - 16 if x_side < x_main else x_main + 16))
        self.oplus(x_main, cy_plus, tip)

    # ---------------------------------------------------------------- output
    def svg(self):
        return '<svg viewBox="0 0 %s %s" xmlns="http://www.w3.org/2000/svg">\n%s\n%s\n</svg>' % (
            self.width, self.height, DEFS, "\n".join(self.el))

    def write(self, path, title, caption, source, hint="Hover over a variable, block or operator for its meaning."):
        page = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<style>%s%s</style>
</head>
<body>
<figure>
<p class="hint">%s</p>
%s
<figcaption>%s</figcaption>
<p class="src">%s</p>
</figure>
%s
</body>
</html>
""" % (_html.escape(title), CSS, self.extra_css, hint, self.svg(), caption, source, SCRIPT)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(page)
        return page.count("data-tip")
