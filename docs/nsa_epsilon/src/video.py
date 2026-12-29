import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import Rectangle, FancyBboxPatch
from matplotlib.animation import FFMpegWriter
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

BG = "#070d1a"; GOLD = "#e5b85b"; RED = "#f0525f"; CYAN = "#4fd8e6"
TEAL = "#5eead4"; TXT = "#e8eef7"; MUT = "#94a3b8"; LINE = "#2a3a55"

FPS = 30
DUR = 18.0
N = int(FPS * DUR)
e0, tau = 0.05, 36.0
DMAX = 120.0
def mumax(dt):
    return 0.5 + (0.5 - e0) * np.exp(-dt / tau)

fig = plt.figure(figsize=(1920/72, 1080/72), dpi=72, facecolor=BG)
bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, 1920); bg.set_ylim(0, 1080); bg.axis("off")

def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)

def backdrop():
    bg.add_patch(Rectangle((0, 0), 1920, 1080, color=BG))
    for x in range(0, 1921, 60):
        bg.plot([x, x], [0, 1080], color="#8aa0c0", alpha=0.035, lw=1)
    for y in range(0, 1081, 60):
        bg.plot([0, 1920], [y, y], color="#8aa0c0", alpha=0.035, lw=1)

dots = [(6, 0.97), (18, 0.90), (30, 0.86), (48, 0.78), (66, 0.72), (90, 0.62), (24, 0.36), (54, 0.14), (84, 0.05), (108, 0.025)]

writer = FFMpegWriter(fps=FPS, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart"])

with writer.saving(fig, str(_base / "NSA_epsilon_animasyon.mp4"), dpi=72):
    for i in range(N):
        t = i / FPS
        bg.clear(); bg.set_xlim(0, 1920); bg.set_ylim(0, 1080); bg.axis("off")
        for a in list(fig.axes):
            if a is not bg:
                a.remove()
        backdrop()

        intro = 1.0 if t < 2.4 else max(0.0, 1 - (t - 2.4) / 0.6)
        main = ease((t - 2.6) / 0.8) * (1 - ease((t - 14.2) / 0.7))
        end = ease((t - 14.6) / 0.8)

        if intro > 0:
            a = intro * ease(t / 0.6)
            bg.text(960, 640, "NSA-ε", fontsize=120, color=GOLD, ha="center", va="center", fontfamily=BOLD, alpha=a)
            bg.text(960, 520, "Mühürlenemez İddia", fontsize=60, color="#f8fafc", ha="center", va="center", fontfamily=BOLD, alpha=a)
            bg.text(960, 440, "İnsan anlık aklının zamansal ataması", fontsize=34, color=MUT, ha="center", va="center", alpha=a)
            bg.text(960, 330, r"$\varepsilon_{NSA}(\Delta t)\ \leq\ \mu(A)\ \leq\ 1-\varepsilon_{NSA}(\Delta t)$", fontsize=44, color=CYAN, ha="center", va="center", alpha=a)
            bg.text(960, 120, "Kavramsal öneri · v0.2", fontsize=24, color=MUT, ha="center", va="center", alpha=a)

        if main > 0:
            m = main
            bg.text(80, 1010, "NSA-ε  ·  Ufuk uzadıkça kesinlik tavanı düşer", fontsize=40, color="#f8fafc", ha="left", va="center", fontfamily=BOLD, alpha=m)
            bg.text(80, 955, r"$\mu_{max}(\Delta t) = \frac{1}{2}+(\frac{1}{2}-\varepsilon_0)\,e^{-\Delta t/\tau}$" + "      örnek parametreler:  ε₀ = 0,05 · τ = 36 ay", fontsize=25, color=MUT, ha="left", va="center", alpha=m)
            bg.plot([80, 1840], [920, 920], color=LINE, lw=2, alpha=m)

            ax = fig.add_axes([0.10, 0.13, 0.64, 0.68], facecolor="#0a1222")
            ax.patch.set_alpha(m)
            prog = ease((t - 3.4) / 8.0)
            H = DMAX * prog
            dts = np.linspace(0, max(H, 1e-6), 300)
            ceil = mumax(dts)
            ax.fill_between(dts, ceil, 1.0, color=RED, alpha=0.22 * m, lw=0)
            ax.plot(dts, ceil, color=GOLD, lw=5, alpha=m)
            ax.fill_between(dts, 0.0, 1-ceil, color=RED, alpha=0.22*m, lw=0)
            ax.plot(dts, 1-ceil, color=GOLD, lw=5, alpha=m)
            ax.axhline(0.5, color=CYAN, lw=1.5, ls=(0,(3,5)), alpha=0.65*m)
            ax.axhline(1 - e0, color=TEAL, lw=2, ls=(0, (8, 6)), alpha=0.9 * m)
            ax.axhline(1.0, color=MUT, lw=1.2, ls=":", alpha=0.8 * m)
            if prog > 0:
                ax.plot([H, H], [0, mumax(H)], color=CYAN, lw=2, ls=(0, (4, 5)), alpha=0.9 * m)
                ax.scatter([H], [mumax(H)], s=200, color=CYAN, edgecolor=BG, lw=2.5, zorder=6, alpha=m)
                if H < 112:
                    xb = H + 2.5
                    yb = mumax(H)
                    ax.plot([xb, xb], [yb, 1.0], color=RED, lw=3, alpha=m, solid_capstyle="butt", zorder=5)
                    for yy in (yb, 1.0):
                        ax.plot([xb - 1.2, xb + 1.2], [yy, yy], color=RED, lw=3, alpha=m, zorder=5)
            ax.text(3, 1.012, "μ = 1 · mutlak kesinlik", color=MUT, fontsize=18, va="bottom", alpha=m)
            ax.text(119, 0.935, r"$1-\varepsilon_0 = 0{,}95$ · anlık akıl tavanı", color=TEAL, fontsize=19, ha="right", va="top", alpha=m,
                    bbox=dict(boxstyle="round,pad=0.25", fc="#0a1222", ec="none", alpha=0.85 * m))
            if prog > 0.25:
                la = m * ease((prog - 0.25) / 0.2)
                lx = min(max(H * 0.55, 30), 78)
                ax.text(lx, 0.90, "MÜHÜRLENEMEZ BÖLGE", color="#ff8a94", fontsize=26, fontfamily=BOLD, ha="center", alpha=la)
                ax.text(lx, 0.855, r"açılan kesinlik açığı  $\varepsilon_{NSA}(\Delta t)$", color="#f3b4ba", fontsize=20, ha="center", va="top", alpha=la)

            for k, (dx, mu0) in enumerate(dots):
                t_app = 5.6 + k * 0.55
                if t < t_app or dx > H + 1e-6:
                    continue
                a = m * ease((t - t_app) / 0.4)
                c = mumax(dx)
                target = min(max(mu0, 1-c), c)
                capped = target != mu0
                fall = ease((t - t_app - 0.5) / 0.9) if capped else 0.0
                y = mu0 + (target - mu0) * fall if capped else mu0
                if capped and fall < 1:
                    ax.scatter([dx], [mu0], s=120, facecolor="none", edgecolor=RED, lw=2, alpha=0.6 * a, zorder=5)
                    ax.plot([dx, dx], [y, mu0], color=RED, lw=2, alpha=0.6 * a, zorder=4)
                col = GOLD if capped else TEAL
                ax.scatter([dx], [y], s=190, color=col, edgecolor=BG, lw=2.5, zorder=7, alpha=a)

            ax.set_xlim(0, DMAX); ax.set_ylim(0, 1.06)
            ax.set_xticks([0, 12, 24, 36, 48, 60, 72, 84, 96, 108, 120])
            ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
            ax.set_yticklabels(["0", "0,2", "0,4", "0,6", "0,8", "1,0"])
            ax.tick_params(colors=MUT, labelsize=18, labelcolor=MUT)
            for s in ax.spines.values():
                s.set_color(LINE); s.set_alpha(m)
            ax.grid(color="#8aa0c0", alpha=0.10 * m, lw=1)
            ax.set_xlabel("Ufuk  Δt  (ay)", color=TXT, fontsize=22, labelpad=10)
            ax.set_ylabel(r"Güven derecesi  $\mu$", color=TXT, fontsize=22, labelpad=10)
            ax.xaxis.label.set_alpha(m); ax.yaxis.label.set_alpha(m)
            for lab in ax.get_xticklabels() + ax.get_yticklabels():
                lab.set_alpha(m)

            px = 1470
            bg.add_patch(FancyBboxPatch((px, 560), 370, 330, boxstyle="round,pad=0,rounding_size=18", ec=CYAN, fc="#0b1424", lw=2, alpha=m))
            bg.text(px + 30, 850, "ŞU ANKİ UFUK", fontsize=19, color=CYAN, fontfamily=BOLD, alpha=m)
            bg.text(px + 30, 790, f"Δt = {H:5.1f} ay".replace(".", ","), fontsize=30, color=TXT, alpha=m)
            bg.text(px + 30, 725, r"$\mu_{max}$ = " + f"{mumax(H):.3f}".replace(".", ","), fontsize=30, color=GOLD, alpha=m)
            bg.text(px + 30, 660, r"$\varepsilon_{NSA}$ = " + f"{1 - mumax(H):.3f}".replace(".", ","), fontsize=30, color=RED, alpha=m)
            bg.text(px + 30, 600, "tavan düşer, açık büyür", fontsize=18, color=MUT, alpha=m)

            bg.add_patch(FancyBboxPatch((px, 140), 370, 380, boxstyle="round,pad=0,rounding_size=18", ec=GOLD, fc="#0b1424", lw=2, alpha=m))
            bg.text(px + 30, 480, "İDDİA NOKTALARI", fontsize=19, color=GOLD, fontfamily=BOLD, alpha=m)
            bg.scatter([px + 45], [425], s=170, color=GOLD, alpha=m, zorder=5)
            bg.text(px + 75, 425, "sınırı aşan iddia\nen yakın sınıra çekilir", fontsize=18, color=TXT, va="center", alpha=m)
            bg.scatter([px + 45], [330], s=170, color=TEAL, alpha=m, zorder=5)
            bg.text(px + 75, 330, "aralıktaki iddia\nolduğu gibi kalır", fontsize=18, color=TXT, va="center", alpha=m)
            bg.text(px + 30, 250, "Hiçbir iddia μ = 0 veya", fontsize=18, color=MUT, alpha=m)
            bg.text(px + 30, 215, "μ = 1 ile mühürlenemez.", fontsize=18, color=MUT, alpha=m)
            bg.text(px + 30, 170, "Şimdilik katsayı, sabit değil.", fontsize=17, color=RED, alpha=m)

        if end > 0:
            a = end
            bg.text(960, 700, "NSA-ε", fontsize=110, color=GOLD, ha="center", va="center", fontfamily=BOLD, alpha=a)
            bg.text(960, 585, "Mühürlenemez İddia", fontsize=58, color="#f8fafc", ha="center", va="center", fontfamily=BOLD, alpha=a)
            bg.text(960, 480, r"$\varepsilon(\Delta t)\ \leq\ \mu\ \leq\ 1-\varepsilon(\Delta t)$", fontsize=60, color=CYAN, ha="center", va="center", alpha=a)
            bg.text(960, 370, "0 < ε < 1/2   ·   ufuk uzadıkça ε büyür", fontsize=30, color=MUT, ha="center", va="center", alpha=a)
            bg.text(960, 250, "@NSA_TCRM", fontsize=40, color=TEAL, ha="center", va="center", fontfamily=BOLD, alpha=a)
            bg.text(960, 180, "github.com/Ottomanjudgeq/akrm-rir", fontsize=26, color=MUT, ha="center", va="center", alpha=a)
            bg.text(960, 110, "Kavramsal öneri · şimdilik katsayı", fontsize=22, color=MUT, ha="center", va="center", alpha=a)

        writer.grab_frame(facecolor=BG)
print("done", N)
