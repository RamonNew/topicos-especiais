"""Gera figuras/visao-geral-dsr.png: os três ciclos da DSR (Hevner, 2007) desta pesquisa."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(12, 6.2))
ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")

def caixa(x, y, w, h, titulo, texto, cor):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15", fc=cor, ec="0.3"))
    ax.text(x + w / 2, y + h - 0.25, titulo, ha="center", va="top", fontsize=10.5, weight="bold")
    ax.text(x + w / 2, y + h - 0.65, texto, ha="center", va="top", fontsize=8.3, linespacing=1.35)

caixa(0.1, 0.3, 3.0, 5.6, "Ambiente", "Problema: detectar múltiplos\noutliers em regressão linear\n(mascaramento e swamping)\n\n"
      "Θ-IPOD sem implementação\nem Python; versão em R lenta\nem alta dimensão\n\nUsuários: analistas de dados,\nbioinformática, quimiometria\n\n"
      "Requisitos R1–R4\nCritérios C1–C3", "#e8f0fb")
caixa(3.6, 0.3, 4.8, 5.6, "Design Science Research", "", "#fdf3e3")
caixa(8.9, 0.3, 3.0, 5.6, "Base de conhecimento", "She e Owen (2011): Θ-IPOD,\nlimiarização, BIC*\n\nEstatística robusta: Huber,\nLTS, MM; RANSAC\n\n"
      "Regularização: Lasso\n\nAvaliação: M, S, JD;\nFriedman, Nemenyi, Wilcoxon\n\nDSR: Hevner; Peffers;\nBarcellos et al. (LIs)", "#e9f6ea")
lis = [("LI1", "protótipo em notebook\n(dados simulados)"), ("LI2", "comparação inicial\n(p > n, House Prices,\nMonte Carlo)"),
       ("LI3", "benchmark com contaminação\ncontrolada (California)"), ("LI final", "reprodução de She e Owen,\nHBK, custo e explicabilidade")]
for i, (t, d) in enumerate(lis):
    y = 4.12 - i * 1.1
    ax.add_patch(FancyBboxPatch((3.85, y), 4.3, 0.88, boxstyle="round,pad=0.04,rounding_size=0.12", fc="white", ec="0.3"))
    ax.text(4.45, y + 0.44, t, ha="center", va="center", fontsize=10, weight="bold")
    ax.text(6.45, y + 0.44, d, ha="center", va="center", fontsize=8, linespacing=1.3)
    if i:
        ax.add_patch(FancyArrowPatch((6.0, y + 1.1), (6.0, y + 0.92), arrowstyle="-|>", mutation_scale=10, color="0.3"))
ax.text(6.0, 0.48, "Artefato: biblioteca Θ-IPOD em Python + benchmark ipodbench", ha="center", fontsize=8, style="italic")
for (x0, x1, y, txt) in [(3.1, 3.6, 3.6, "Ciclo de\nRelevância"), (8.4, 8.9, 3.6, "Ciclo de\nRigor")]:
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="<|-|>", mutation_scale=14, color="C3", lw=2))
    ax.text((x0 + x1) / 2, y - 0.25, txt, va="top", ha="center", fontsize=7.2, color="C3", weight="bold")
ax.text(6.0, 5.15, "Ciclo de Design (construir ⇄ avaliar)", ha="center", fontsize=9, color="C3", weight="bold")
fig.savefig("figuras/visao-geral-dsr.png", dpi=200, bbox_inches="tight")
