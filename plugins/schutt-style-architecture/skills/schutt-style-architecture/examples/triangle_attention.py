"""Worked example: triangle attention (AlphaFold2 supplement Algorithms 13-14), three panels.

    python triangle_attention.py out.html

a: the triangle picture (graph panel), b: one starting-node layer (block diagram),
c: matrix view of which pair entries enter (matrix panel). Widths from OpenFold.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from schutt import Fig, S, B

f = Fig(1450, 900)

T_U = ("Edge being updated: z_ij", "Its own projection gives the query q_ij and the gate g_ij.")
T_LN = ("LayerNorm", "Normalizes each z_ij over its c_z channels; all projections read the normalized tensor.")
T_Q = ("Query projection", "Linear c_z → H·c without bias (H = 4 heads, c = 32 in the Evoformer).")
T_KV = ("Key and value projections", "Two linear maps c_z → H·c without bias: k_ik and v_ik.")
T_B = ("Bias projection", "Linear c_z → H without bias: one scalar b_jk per head, read from pair (j, k).")
T_G = ("Gate projection", "Linear c_z → H·c with bias, then a sigmoid: an element-wise gate g_ij.")
T_SM = ("softmax over k", "For each pair (i, j) and head, a distribution over the third node k. Memory grows as N³ per head.")

# ---------------------------------------------------------------- a: graph panel
f.panel_letter(24, 44, "a")
for oy, name, start in ((70, "around the starting node", True), (450, "around the ending node", False)):
    f.label(245, oy + 28, name, "sub", tip=(name.capitalize(),
            "Edge i → j attends to the edges leaving i." if start else "Edge i → j attends to the edges entering j."))
    I, J, K = (110, oy + 300), (380, oy + 300), (245, oy + 100)
    f.edge(I, J, T_U, color="#d6336c", width=4.5)
    if start:
        f.edge(I, K, ("Edges i → k", "Keys and values; attention runs over all k along row i."), color="#e8590c")
        f.edge(J, K, ("Edge j → k (bias)", "Third side of the triangle: bias b_jk added to the logit for k."), color="#1c7ed6", dash=True)
        f.label(150, oy + 175, S(B("z"), "ik") + " → keys, values", "ms halo", "end")
        f.label(330, oy + 220, S("b", "jk") + " → bias", "ms halo", "start")
    else:
        f.edge(K, J, ("Edges k → j", "Keys and values; attention runs over all k along column j."), color="#e8590c")
        f.edge(K, I, ("Edge k → i (bias)", "Bias b_ki from z_ki."), color="#1c7ed6", dash=True)
        f.label(340, oy + 175, S(B("z"), "kj") + " → keys, values", "ms halo", "start")
        f.label(160, oy + 220, S("b", "ki") + " → bias", "ms halo", "end")
    f.label(245, oy + 330, S(B("z"), "ij"), "ms halo", tip=T_U)
    for p, n in ((I, "i"), (J, "j"), (K, "k")):
        f.node(*p, n)

# ---------------------------------------------------------------- b: block diagram
f.panel_letter(476, 44, "b")
f.label(725, 46, S(B("z"), "ij", 14), tip=("z_ij — pair representation", "c_z = 128 features per ordered pair (i, j)."))
f.frame(490, 80, 470, 740, "pb")
f.arrow("M725 54 V95")
f.arrow("M725 70 H940 V690 H741")                     # residual skip
f.box(660, 95, 130, 30, "emb", "LayerNorm", T_LN)
f.line("M725 125 V150"); f.line("M530 150 H880")
for x in (530, 640, 720, 880):
    f.arrow("M%d 150 V175" % x)
f.linear(495, 175, 70, 30, T_B, bias=False); f.dim(536, 225, "H")
f.linear(605, 175, 70, 30, T_Q, bias=False); f.dim(646, 225, "H·c")
f.linear(685, 175, 70, 30, T_KV, bias=False); f.dim(758, 222, "H·c (×2)")
f.linear(840, 175, 80, 30, T_G)
f.arrow("M640 205 V250"); f.arrow("M720 205 V250")
f.line("M720 228 H800"); f.hop("M800 236 V244"); f.arrow("M800 228 V440")
f.box(600, 250, 140, 32, "msg", S("q", "ij", 11) + "·" + S("k", "ik", 11) + " / √c",
      ("Scaled dot product", "q_ij · k_ik / √c for every k."), lc="ms")
f.arrow("M670 282 V314")
f.arrow("M530 205 V330 H654")
f.label(538, 300, S("b", "jk", 12), "ms", "start", ("b_jk", "Bias read from pair (j, k)."))
f.oplus(670, 330, ("Add triangle bias", "logit = q·k/√c + b_jk (+ mask)."))
f.arrow("M670 346 V365")
f.box(620, 365, 100, 30, "msg", "softmax", T_SM, lc="ws"); f.dim(728, 386, "over k")
f.arrow("M670 395 V440")
f.box(620, 440, 210, 32, "msg", "Σ" + S("", "k", 11) + " " + S("a", "ijk", 11) + S("v", "ik", 11),
      ("Weighted sum of values", "o_ij = Σ_k a_ijk v_ik."), lc="ms")
f.arrow("M725 472 V504")
f.arrow("M880 205 V229")
f.op(880, 245, "σ", ("Sigmoid", "σ(x) = 1 / (1 + e^−x)."))
f.arrow("M880 261 V520 H741")
f.odot(725, 520, ("Gating", "o_ij ⊙ g_ij, element-wise."))
f.arrow("M725 536 V565"); f.dim(733, 556, "H·c = 128")
f.linear(665, 565, 120, 30, ("Output projection", "Concatenate heads and map back to c_z."))
f.arrow("M725 595 V625"); f.dim(733, 616, "c_z")
f.box(675, 625, 100, 26, "drop", "Dropout", ("Row-wise dropout (0.25)", "One mask per row (starting node) or column (ending node)."), lc="ws", dash=True)
f.arrow("M725 651 V674")
f.oplus(725, 690, ("Residual add", "z_ij ← z_ij + update."))
f.arrow("M725 706 V850")
f.label(725, 875, S(B("z"), "ij", 14) + " (updated)", tip=("Updated pair representation", "N × N × c_z."))
f.title(505, 806, "triangle attention", anchor="start", size=24)

# ---------------------------------------------------------------- c: matrix panel
f.panel_letter(976, 44, "c")
n, cs, ii, jj, kk = 8, 32, 2, 5, 6
ROLE = {"u": "#f783ac", "k": "#ffc078", "b": "#a5d8ff"}
for oy, start in ((125, True), (505, False)):
    x0 = 1085
    f.label(1215, oy - 27, "starting node" if start else "ending node", "sub")
    for r in range(n):
        for c in range(n):
            role = None
            if (r, c) == (ii, jj): role = "u"
            elif start and r == ii or not start and c == jj: role = "k"
            elif start and r == jj or not start and c == ii: role = "b"
            tips = {"u": T_U, "k": ("Keys and values", "Row i (starting) or column j (ending)."),
                    "b": ("Bias source", "Row j (starting) or column i (ending).")}
            f.cell(x0 + c * cs, oy + r * cs, cs, cs, ROLE.get(role, "#fff"), tips.get(role))
    f.raw('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#111" stroke-width="2"/>' % (x0, oy, n * cs, n * cs))
    for idx, lab in ((ii, "i"), (jj, "j")):
        f.label(x0 - 10, oy + idx * cs + 22, lab, "ms", "end")
        f.label(x0 + idx * cs + 16, oy - 8, lab, "ms")
    for r, c in ([(ii, kk), (jj, kk)] if start else [(kk, jj), (kk, ii)]):
        f.raw('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="#111" stroke-width="2.6"/>' % (x0 + c * cs, oy + r * cs, cs, cs))
    if start: f.label(x0 + kk * cs + 16, oy - 8, "k", "ms")
    else: f.label(x0 - 10, oy + kk * cs + 22, "k", "ms", "end")
for k, (role, text) in enumerate((("u", "updated pair (i, j)"), ("k", "keys and values"), ("b", "bias source"))):
    f.raw('<rect x="1085" y="%s" width="16" height="16" fill="%s" stroke="#bbb"/>' % (807 + k * 24, ROLE[role]))
    f.dim(1110, 820 + k * 24, text)

n_tips = f.write(sys.argv[1] if len(sys.argv) > 1 else "triangle-attention.html", title="Triangle attention",
    caption="<b>Fig.</b> Triangle attention as introduced in the AlphaFold2 Evoformer. <b>a</b>: edge <i>i</i> → <i>j</i> "
            "attends over the edges sharing its starting (or ending) node; the third side of each triangle adds a bias. "
            "<b>b</b>: one starting-node layer. <b>c</b>: the entries of the <i>N</i> × <i>N</i> pair matrix each variant reads.",
    source="Widths from OpenFold (<code>openfold/model/triangular_attention.py</code>, <code>config.py</code>).")
print("tooltips:", n_tips)
