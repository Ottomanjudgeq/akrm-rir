import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np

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
plt.rcParams["mathtext.fontset"] = "dejavusans"
BOLD = "Inter Bold"
if not _inter:
    BOLD = "DejaVu Sans"

BG = "#070d1a"; PANEL = "#0d1729"; GOLD = "#e5b85b"; RED = "#f0525f"; CYAN = "#4fd8e6"
TEAL = "#5eead4"; TXT = "#e8eef7"; MUT = "#94a3b8"; LINE = "#2a3a55"

fig = plt.figure(figsize=(3200/72, 1800/72), dpi=72, facecolor=BG)
bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, 3200); bg.set_ylim(0, 1800); bg.axis("off")
bg.add_patch(Rectangle((0, 0), 3200, 1800, color=BG))
for x in range(0, 3201, 80):
    bg.plot([x, x], [0, 1800], color="#8aa0c0", alpha=0.035, lw=1)
for y in range(0, 1801, 80):
    bg.plot([0, 3200], [y, y], color="#8aa0c0", alpha=0.035, lw=1)

def T(x, y, s, size=30, color=TXT, ha="left", va="center", bold=False, z=5, **kw):
    if bold: kw["fontfamily"] = BOLD
    return bg.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, zorder=z, **kw)

T(110, 1700, "X-NACHLASS  ·  AKRM  ·  KAVRAMSAL ÖNERİ v0.2", 24, GOLD, bold=True)
T(110, 1600, "NSA-ε  ·  Zamansal atama: ufuk uzadıkça güven aralığı daralır", 60, "#f8fafc", bold=True)
T(110, 1518, r"$\mu_{max}(\Delta t) = \frac{1}{2}+(\frac{1}{2}-\varepsilon_0)\,e^{-\Delta t/\tau}$" + "      ·      örnek parametreler, ölçüm bekliyor", 30, MUT)
T(3090, 1700, "Av. Enes Akın  ·  @NSA_TCRM", 24, MUT, ha="right")
T(3090, 1650, "29 Aralık 2026", 22, MUT, ha="right")
bg.plot([110, 3090], [1470, 1470], color=LINE, lw=2)

# plot axes
ax = fig.add_axes([0.075, 0.13, 0.60, 0.63], facecolor="#0a1222")
e0 = 0.05
dt = np.linspace(0, 120, 600)
curves = [
    (12, "Kısa vadeli kriz", RED),
    (36, "Orta vadeli gelişme", GOLD),
    (120, "Uzun vadeli yapısal süreç", CYAN),
]
def mumax(dt, tau, e0=e0):
    return 0.5 + (0.5 - e0) * np.exp(-dt / tau)

# mühürlenemez bölge: above the highest ceiling (long-run curve) is unsealable in every illustrative domain
top = mumax(dt, 120)
ax.fill_between(dt, top, 1.0, color=RED, alpha=0.20, lw=0, zorder=1)
ax.fill_between(dt, mumax(dt, 12), top, color=RED, alpha=0.07, lw=0, zorder=1)

for tau, name, c in curves:
    ax.plot(dt, 1-mumax(dt, tau), color=c, lw=4, ls=(0,(10,5)), zorder=3)
    ax.plot(dt, mumax(dt, tau), color=c, lw=5, label=f"{name}  ·  τ = {tau} ay", zorder=3)

ax.fill_between(dt, 0, 1-top, color=RED, alpha=0.20, lw=0, zorder=1)
ax.fill_between(dt, 1-top, 1-mumax(dt,12), color=RED, alpha=0.07, lw=0, zorder=1)
ax.axhline(0.5,color=TEAL,lw=1.8,ls=(0,(3,5)),zorder=2)
# eps0 floor line
ax.axhline(1 - e0, color=TEAL, lw=2.5, ls=(0, (8, 6)), zorder=2)
ax.text(118, 1 - e0 + 0.012, r"anlık akıl tavanı:  $1-\varepsilon_0 = 0{,}95$   (Δt = 0)", color=TEAL, fontsize=24, ha="right", va="bottom")
ax.axhline(1.0, color=MUT, lw=1.5, ls=":", zorder=2)
ax.text(2, 1.006, "μ = 1  ·  mutlak kesinlik: hiçbir ufukta ulaşılamaz", color=MUT, fontsize=22, va="bottom")

# region label
ax.text(85, 0.905, "ALT VE ÜST SINIRIN DIŞI MÜHÜRLENEMEZ", color="#ff8a94", fontsize=29, fontfamily=BOLD, ha="center")
ax.text(98, 0.5, "tam belirsizlik: μ = 0,5", color=TEAL, fontsize=22, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.3",fc="#0a1222",ec="none"))

# example point: tau=36, dt=12 -> 0.681
v = mumax(12, 36)
ax.plot([12, 12], [0, v], color=GOLD, lw=2, ls=(0, (4, 5)), zorder=2)
ax.plot([0, 12], [v, v], color=GOLD, lw=2, ls=(0, (4, 5)), zorder=2)
ax.scatter([12], [v], s=260, color=GOLD, edgecolor="#070d1a", lw=3, zorder=6)
ax.text(60, 0.675, "atıf örneği:  " + r"$\tau=36$ ay, $\Delta t=12$ ay" + "\n" + r"$\mu_{max}\approx 0{,}82$",
        color=TXT, fontsize=22, ha="center", va="center", zorder=7,
        bbox=dict(boxstyle="round,pad=0.4", fc="#0d1729", ec=GOLD, lw=1.5))

ax.set_xlim(0, 120); ax.set_ylim(0, 1.04)
ax.set_xticks([0, 12, 24, 36, 48, 60, 72, 84, 96, 108, 120])
ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
ax.set_yticklabels(["0", "0,1", "0,2", "0,3", "0,4", "0,5", "0,6", "0,7", "0,8", "0,9", "1,0"])
ax.tick_params(colors=MUT, labelsize=22, length=6)
for s in ax.spines.values():
    s.set_color(LINE)
ax.grid(color="#8aa0c0", alpha=0.10, lw=1)
ax.set_xlabel("Ufuk  Δt  (ay)", color=TXT, fontsize=28, labelpad=14)
ax.set_ylabel(r"Güven derecesi   $\mu$", color=TXT, fontsize=28, labelpad=14)
leg = ax.legend(loc="lower right", fontsize=23, frameon=True, facecolor="#0d1729", edgecolor=LINE, labelcolor=TXT, borderpad=0.9, labelspacing=0.7)

# right panel
px, pw = 2240, 850
bg.add_patch(FancyBboxPatch((px, 1010), pw, 400, boxstyle="round,pad=0,rounding_size=22", ec=GOLD, fc="#0b1424", lw=2.5))
T(px+40, 1365, "MODEL", 24, GOLD, bold=True)
T(px+40, 1295, r"$\varepsilon_{NSA}(\Delta t)=\varepsilon_0+(\frac{1}{2}-\varepsilon_0)\left(1-e^{-\Delta t/\tau}\right)$", 30, TXT)
T(px+40, 1215, r"$\varepsilon_0 = 0{,}05$   anlık akıl payı (taban)", 25, TXT)
T(px+40, 1160, r"$\tau$   alanın karakteristik ufku (ay)", 25, TXT)
T(px+40, 1105, "Ufuk sıfırken bile açık ε₀ kadar kalır;", 23, MUT)
T(px+40, 1062, "ufuk uzadıkça iki sınır 0,5'e yaklaşır.", 23, MUT)

bg.add_patch(FancyBboxPatch((px, 560), pw, 400, boxstyle="round,pad=0,rounding_size=22", ec=CYAN, fc="#0b1424", lw=2.5))
T(px+40, 915, "OKUMA  ·  Δt = 12 ay için μ_max", 24, CYAN, bold=True)
rows = [(12, RED, "Kısa vadeli kriz"), (36, GOLD, "Orta vadeli gelişme"), (120, CYAN, "Uzun vadeli yapısal süreç")]
yy = 840
for tau, c, name in rows:
    T(px+40, yy, f"τ = {tau} ay", 26, c, bold=True)
    T(px+230, yy, name, 24, TXT)
    T(px+pw-40, yy, f"{mumax(12, tau):.3f}".replace(".", ","), 28, c, ha="right", bold=True)
    yy -= 70
T(px+40, 610, "Aynı ufuk, farklı alan: krizlerde tavan daha hızlı düşer.", 22, MUT)

bg.add_patch(FancyBboxPatch((px, 190), pw, 320, boxstyle="round,pad=0,rounding_size=22", ec=RED, fc="#0b1424", lw=2.5))
T(px+40, 465, "DÜRÜST NOT", 24, RED, bold=True)
T(px+40, 400, "Eğriler birer öneridir; ε₀ ve τ değerleri", 24, TXT)
T(px+40, 355, "örnek olarak seçilmiştir, ölçülmemiştir.", 24, TXT)
T(px+40, 295, "Düz çizgiler üst, kesikli çizgiler alt sınırdır.", 23, MUT)
T(px+40, 252, "Koyu kırmızı: üç alanda da mühürlenemez.", 23, MUT)

T(110, 70, "NSA-ε = Non-Sealable Assertion (Mühürlenemez İddia) · kavramsal öneri · şimdilik katsayı, sabit değil", 22, MUT)
T(3090, 70, "github.com/Ottomanjudgeq/akrm-rir", 22, MUT, ha="right")

fig.savefig(str(_base / "NSA_epsilon_zaman_egrisi.png"), dpi=72, facecolor=BG)
print("ok")
