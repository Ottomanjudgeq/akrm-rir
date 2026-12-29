import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np

BG = "#070d1a"; PANEL = "#0d1729"; GOLD = "#e5b85b"; RED = "#f0525f"; CYAN = "#4fd8e6"
TEAL = "#5eead4"; TXT = "#e8eef7"; MUT = "#94a3b8"; LINE = "#2a3a55"
import matplotlib.font_manager as fm
from pathlib import Path as _Path
_base = _Path(__file__).resolve().parents[1]
for _name in ["Inter-SemiBold.ttf", "Inter-Bold.ttf", "Inter-ExtraBold.ttf"]:
    _local = _base / "src" / "fonts" / _name
    if _local.exists():
        fm.fontManager.addfont(str(_local))
_names = {font.name for font in fm.fontManager.ttflist}
_inter = all(name in _names for name in ["Inter", "Inter SemiBold", "Inter Bold", "Inter ExtraBold"])
if not _inter:
    import warnings
    warnings.warn("Inter static fonts not found; falling back to DejaVu Sans.")
plt.rcParams["font.family"] = "Inter" if _inter else "DejaVu Sans"
BOLD = "Inter Bold"; SB = "Inter SemiBold"
if not _inter:
    BOLD = "DejaVu Sans"
    SB = "DejaVu Sans"

fig = plt.figure(figsize=(3200/72, 1800/72), dpi=72, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 3200); ax.set_ylim(0, 1800); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 3200, 1800, color=BG, zorder=0))
# subtle grid
for x in range(0, 3201, 80):
    ax.plot([x, x], [0, 1800], color="#8aa0c0", alpha=0.035, lw=1)
for y in range(0, 1801, 80):
    ax.plot([0, 3200], [y, y], color="#8aa0c0", alpha=0.035, lw=1)

def box(x, y, w, h, ec, fc=PANEL, lw=2.5, r=22, z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       ec=ec, fc=fc, lw=lw, zorder=z)
    ax.add_patch(p); return p

def arrow(x1, y1, x2, y2, color=GOLD, lw=4, z=3):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=34,
                                 color=color, lw=lw, zorder=z, shrinkA=0, shrinkB=0))

def T(x, y, s, size=30, color=TXT, ha="center", va="center", weight="normal", z=5, **kw):
    if weight == "bold":
        kw["fontfamily"] = BOLD
    return ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, zorder=z, **kw)

# Header
T(110, 1700, "X-NACHLASS  ·  AKRM  ·  KAVRAMSAL ÖNERİ v0.2", 24, GOLD, ha="left", weight="bold")
T(110, 1600, "NSA-ε  ·  Mühürlenemez İddia", 66, "#f8fafc", ha="left", weight="bold")
T(110, 1518, "İnsan anlık aklının zamansal ataması: hiçbir jeopolitik iddia kesin olarak mühürlenemez.", 30, MUT, ha="left")
T(3090, 1700, "Av. Enes Akın  ·  @NSA_TCRM", 24, MUT, ha="right")
T(3090, 1650, "29 Aralık 2026", 22, MUT, ha="right")
ax.plot([110, 3090], [1470, 1470], color=LINE, lw=2)

# ---- Row 1: pipeline ----
y0, h = 1010, 380
cols = [110, 720, 1330, 1940]
w = 530
# 1 assertion
box(cols[0], y0, w, h, CYAN)
T(cols[0]+w/2, y0+h-55, "1 · İDDİA  A", 30, CYAN, weight="bold")
T(cols[0]+w/2, y0+h-135, "t₀ anında ileri sürülen", 25, TXT)
T(cols[0]+w/2, y0+h-180, "jeopolitik iddia", 25, TXT)
T(cols[0]+w/2, y0+95, "İddianın güveni:  μ(A)", 27, GOLD, weight="bold")
T(cols[0]+w/2, y0+45, "beyan edilen ya da ölçülen", 21, MUT)

# 2 horizon
box(cols[1], y0, w, h, GOLD)
T(cols[1]+w/2, y0+h-55, "2 · UFUK  Δt", 30, GOLD, weight="bold")
T(cols[1]+w/2, y0+h-135, "İddianın hakkında", 25, TXT)
T(cols[1]+w/2, y0+h-180, "konuştuğu zaman aralığı", 25, TXT)
# mini timeline
tx1, tx2, ty = cols[1]+70, cols[1]+w-70, y0+105
ax.annotate("", (tx2, ty), (tx1, ty), arrowprops=dict(arrowstyle="-|>", color=MUT, lw=2.5), zorder=5)
ax.plot([tx1+10, tx1+10], [ty-16, ty+16], color=CYAN, lw=4, zorder=6)
ax.plot([tx2-60, tx2-60], [ty-16, ty+16], color=GOLD, lw=4, zorder=6)
T(tx1+10, ty-42, "t₀", 22, CYAN)
T(tx2-60, ty-42, "t₀+Δt", 22, GOLD)
T((tx1+tx2)/2-25, ty+40, "Δt", 24, TXT, weight="bold")

# 3 epsilon
box(cols[2], y0, w, h, RED)
T(cols[2]+w/2, y0+h-55, "3 · NSA-ε  KATSAYISI", 30, RED, weight="bold")
T(cols[2]+w/2, y0+215, r"$\varepsilon_{NSA}(\Delta t)=\varepsilon_0+(\frac{1}{2}-\varepsilon_0)(1-e^{-\Delta t/\tau})$", 27, TXT)
T(cols[2]+w/2, y0+125, "ε₀ : anlık akıl payı (taban)", 24, TXT)
T(cols[2]+w/2, y0+75, "τ : alanın karakteristik ufku", 24, TXT)
T(cols[2]+w/2, y0+30, "0 < ε < 1/2", 23, MUT)

# 4 ceiling
box(cols[3], y0, w, h, TEAL)
T(cols[3]+w/2, y0+h-55, "4 · μ ARALIĞI", 30, TEAL, weight="bold")
T(cols[3]+w/2, y0+225, r"$\mu_{max}(\Delta t)=1-\varepsilon_{NSA}(\Delta t)$", 30, TXT)
T(cols[3]+w/2, y0+140, r"$=\frac{1}{2}+(\frac{1}{2}-\varepsilon_0)\,e^{-\Delta t/\tau}$", 30, TXT)
T(cols[3]+w/2, y0+50, "Alt sınır: μ_min = 1 − μ_max", 23, MUT)

for i in range(3):
    arrow(cols[i]+w+8, y0+h/2, cols[i+1]-8, y0+h/2)
arrow(cols[3]+w+8, y0+h/2, 2562, y0+h/2)

# 5 AKRM gates panel
gx, gw = 2570, 520
box(gx, 560, gw, 830, GOLD, fc="#0b1424", lw=2.5)
T(gx+gw/2, 1335, "5 · AKRM KAPILARI", 30, GOLD, weight="bold")
T(gx+gw/2, 1290, "tavan kuralı burada uygulanır", 21, MUT)
gates = [
    (RED, "RED Gate", ["μ = 0 veya 1 ile ileri sürülen", "iddia: mutlaklık talebi sayılır", "→ reddedilir"]),
    (GOLD, "Fuzzy μ", ["μ, ufka göre derecelenir:", "μ ← aralığın en yakın değeri", "kesin evet/hayır yok"]),
    (TEAL, "Proper Exit · Mühür", ["Çıktı mühürlenir, ama", "asla mutlak değildir:", "0 < μ < 1  (Z3 · T4)"]),
]
gh, gap = 190, 36
gy = 1262 - gh
for c, name, lines in gates:
    box(gx+30, gy, gw-60, gh, c, fc=PANEL, lw=2, r=16, z=3)
    T(gx+gw/2, gy+gh-42, name, 29, c, weight="bold", z=6)
    for k, ln in enumerate(lines):
        T(gx+gw/2, gy+gh-92-k*38, ln, 22, TXT, z=6)
    arrow(gx+gw/2, gy-6, gx+gw/2, gy-gap+6, color=MUT, lw=2.5)
    gy -= gh + gap
# remove last arrow drawn below third gate (it points into empty space)
ax.patches[-1].remove()

# 6 citation tag
box(2570, 250, 520, 250, CYAN)
T(2830, 455, "6 · ATIF ETİKETİ", 28, CYAN, weight="bold")
T(2830, 395, "[NSA-ε: ε₀=0,05; τ=36 ay;", 22, TXT)
T(2830, 355, "Δt=12 ay; μ_max=0,82]", 22, TXT)
T(2830, 295, "okur, iddianın ne kadar emin", 20, MUT)
T(2830, 265, "söylendiğini tek bakışta görür", 20, MUT)
arrow(2830, 552, 2830, 508, color=GOLD)

# ---- Core statement panel ----
box(110, 560, 2360, 380, LINE, fc="#0b1424")
T(150, 895, "ÇEKİRDEK İFADE", 24, GOLD, ha="left", weight="bold")
T(150, 815, r"$\varepsilon_{NSA}(\Delta t)\;\leq\;\mu(A)\;\leq\;1-\varepsilon_{NSA}(\Delta t),\qquad 0<\varepsilon_{NSA}(\Delta t)<\frac{1}{2}$", 40, "#f8fafc", ha="left")
T(150, 725, "t₀ anında, Δt ufku için ileri sürülen A iddiasının güven derecesi, ufkun belirlediği aralıkta kalır; sınırlar 0,5'e yaklaşır.", 26, TXT, ha="left")
T(150, 670, "Δt = 0 için bile μ ≤ 1 − ε₀: bugüne dair bir iddiada da anlık aklın kaçınılmaz bir kesinlik açığı vardır.", 26, TXT, ha="left")
T(150, 605, "AKRM makinesinin Z3 ile ispatlanmış 0 < μ < 1 özelliğinin (T4 · Non-Absolute Sealed Output) dünyaya bakan yüzü.", 24, TEAL, ha="left")

# ---- Bottom: analogy + status ----
box(110, 250, 1150, 250, GOLD, fc="#0b1424")
T(150, 455, "PLANCK ANALOJİSİ  (yalnızca benzetme)", 24, GOLD, ha="left", weight="bold")
T(150, 390, r"$h$ : en küçük etki kuantumu", 27, TXT, ha="left")
T(150, 335, r"$\varepsilon_0$ : insan yargısındaki en küçük kesinlik açığı", 27, TXT, ha="left")
T(150, 285, "Fiziksel bir sabit değil; ölçülene kadar bir katsayı.", 22, MUT, ha="left")

box(1310, 250, 1160, 250, RED, fc="#0b1424")
T(1350, 455, "DURUM: ŞİMDİLİK KATSAYI", 24, RED, ha="left", weight="bold")
T(1350, 395, "ε₀ ve τ henüz ölçülmedi; görsellerdeki değerler örnektir.", 25, TXT, ha="left")
T(1350, 345, "Terfi kuralı: ε₀ bağımsız veri setlerinde dar bir bantta", 25, TXT, ha="left")
T(1350, 300, "kararlı kalırsa  katsayı → sabit.", 25, TXT, ha="left")

# footer
ax.plot([110, 3090], [190, 190], color=LINE, lw=2)
T(110, 140, "NSA-ε = Non-Sealable Assertion (Mühürlenemez İddia). ABD Ulusal Güvenlik Ajansı (NSA) ile ilgisi yoktur.", 22, MUT, ha="left")
T(110, 95, "github.com/Ottomanjudgeq/akrm-rir   ·   doi.org/10.5281/zenodo.19880482", 22, MUT, ha="left")
T(3090, 118, "Örnek parametreler · ölçüm bekliyor", 22, GOLD, ha="right")

fig.savefig(str(_base / "NSA_epsilon_kavram_diyagrami.png"), dpi=72, facecolor=BG)
print("ok")
