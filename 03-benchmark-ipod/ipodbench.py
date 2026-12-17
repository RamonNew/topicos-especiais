"""ipodbench — benchmark de detecção de outliers em regressão linear (Θ-IPOD e comparadores).

Estrutura inspirada no `imputebench` (benchmark de imputação do colega Rodrigo): uma base completa, mecanismos
de contaminação controlados (com o conjunto verdadeiro de outliers conhecido), várias rodadas com sementes
registradas, métricas por rodada, rankings, testes estatísticos e arquivos prontos para a dissertação.

Uso mínimo:
    from ipodbench import carregar_california, run_benchmark
    df = carregar_california()
    res = run_benchmark(df, alvo="log_MedHouseVal", rounds=30)
    res.save("resultados")

Métodos registrados (ver METODOS): MQO, Huber, Lasso, RANSAC, LTS, Soft-IPOD, Hard-IPOD, Hard-IPOD (LTS).

Referência do método: She, Y.; Owen, A. B. Outlier detection using nonconvex penalized regression. JASA,
106(494), 626-639, 2011.
"""
from __future__ import annotations

import hashlib
import json
import platform
import time
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

__version__ = "0.1.0"

CORTE_RESIDUO = 2.5  # |resíduo padronizado| acima disso => outlier (métodos sem regra própria)
MAD_K = 1.4826       # consistência da MAD com o desvio padrão na normal


# =============================================================================
# Bases de dados
# =============================================================================
def carregar_california(aparar=True) -> pd.DataFrame:
    """California Housing (censo dos EUA de 1990, 20.640 quarteirões, 8 preditores numéricos).

    Pré-processamento documentado, para que a base "limpa" de referência seja razoável para um modelo linear:
    - alvo em escala logarítmica (`log_MedHouseVal`);
    - remove os quarteirões com valor censurado no teto (MedHouseVal >= 5,0);
    - com `aparar=True`, remove os quarteirões fora dos percentis 0,5-99,5 em AveRooms, AveBedrms, Population e
      AveOccup (há valores como 1.243 moradores por domicílio, que já são outliers naturais).
    """
    from sklearn.datasets import fetch_california_housing

    df = fetch_california_housing(as_frame=True).frame
    df = df[df["MedHouseVal"] < 5.0].copy()
    if aparar:
        for c in ["AveRooms", "AveBedrms", "Population", "AveOccup"]:
            lo, hi = df[c].quantile([0.005, 0.995])
            df = df[(df[c] >= lo) & (df[c] <= hi)]
    df["log_MedHouseVal"] = np.log(df.pop("MedHouseVal"))
    return df.reset_index(drop=True)


def dataframe_sha256(df: pd.DataFrame) -> str:
    return hashlib.sha256(pd.util.hash_pandas_object(df, index=True).values.tobytes()).hexdigest()


# =============================================================================
# Mecanismos de contaminação (o conjunto verdadeiro de outliers é conhecido)
# =============================================================================
MECANISMOS = {
    "VERTICAL": "outliers só em y: deslocamento de +3σ a +8σ em linhas sorteadas ao acaso",
    "ALAVANCAGEM": "outliers agrupados num ponto de alta alavancagem (x = média + L·DP) e fora do plano em y "
                   "(cenário de mascaramento de She e Owen)",
    "CONDICIONAL": "outliers em y que dependem de x: deslocamento de -3σ a -8σ só entre as linhas de maior renda "
                   "(MedInc no terço superior)",
}


def contaminar(X, y, mecanismo, taxa, rng, sigma, beta_ref, alavancagem=5.0, col_condicional=0):
    """Devolve (X_c, y_c, mascara_outlier). X e y são da amostra de treino limpa; sigma é a escala dos resíduos."""
    n, p = X.shape
    k = int(round(taxa * n))
    X_c, y_c = X.copy(), y.copy()
    if mecanismo == "VERTICAL":
        idx = rng.choice(n, k, replace=False)
        y_c[idx] += rng.uniform(3, 8, k) * sigma
    elif mecanismo == "ALAVANCAGEM":
        idx = rng.choice(n, k, replace=False)
        media, dp = X.mean(0), X.std(0)
        X_c[idx] = media + alavancagem * dp + rng.normal(0, 0.05, (k, p)) * dp
        x1 = np.column_stack([np.ones(k), X_c[idx]])
        y_c[idx] = x1 @ beta_ref - rng.uniform(3, 8, k) * sigma * 2  # longe do plano verdadeiro
    elif mecanismo == "CONDICIONAL":
        alto = np.flatnonzero(X[:, col_condicional] >= np.quantile(X[:, col_condicional], 2 / 3))
        idx = rng.choice(alto, min(k, len(alto)), replace=False)
        y_c[idx] -= rng.uniform(3, 8, len(idx)) * sigma
    else:
        raise ValueError(f"mecanismo desconhecido: {mecanismo}")
    mask = np.zeros(n, bool)
    mask[idx] = True
    return X_c, y_c, mask


# =============================================================================
# Θ-IPOD
# =============================================================================
def limiar_rigido(z, lam):
    return np.where(np.abs(z) <= lam, 0.0, z)


def limiar_suave(z, lam):
    return np.sign(z) * np.maximum(np.abs(z) - lam, 0.0)


@dataclass
class ResultadoIPOD:
    beta: np.ndarray            # coeficientes (com intercepto na posição 0)
    gamma: np.ndarray           # deslocamentos estimados (0 = observação normal)
    lam: float                  # λ escolhido pelo BIC*
    caminho: pd.DataFrame       # λ, DF, RSS, BIC*, iterações
    gammas: np.ndarray          # γ ao longo do caminho (n_lambdas × n), para os gráficos de explicabilidade

    @property
    def outliers(self):
        return self.gamma != 0


def theta_ipod(X1, y, limiar="hard", n_lambdas=100, razao_min=1e-3, gamma0=None, max_iter=500, tol=1e-7,
               guardar_caminho=False) -> ResultadoIPOD:
    """Θ-IPOD simplificado (Algoritmo 2 de She e Owen, 2011) com caminho de soluções e escolha de λ pelo BIC*.

    X1: matriz de preditores já com a coluna de uns. Uma única decomposição QR; cada iteração custa O(np):
        γ ← Θ(Hγ + (I − H)y ; λ·sqrt(1 − h_ii))
    O caminho vai de λ_max (nenhum outlier) até λ_max·razao_min, com partida a quente (warm start), e é
    interrompido quando mais da metade das observações vira outlier (DF > n/2).
    gamma0: estimativa inicial de γ (por exemplo, resíduos de um ajuste robusto). Se dada, cada λ parte de Θ(γ0; λ).
    """
    theta = limiar_rigido if limiar == "hard" else limiar_suave
    n, p = X1.shape
    Q, R = np.linalg.qr(X1, mode="reduced")
    h = np.einsum("ij,ij->i", Q, Q)
    raiz = np.sqrt(np.clip(1 - h, 1e-12, None))
    r = y - Q @ (Q.T @ y)
    lam_max = np.max(np.abs(r) / raiz)
    lambdas = lam_max * np.geomspace(1, razao_min, n_lambdas)
    m = n - p
    escala = np.std(r) + 1e-12

    linhas, gammas = [], []
    melhor = (np.inf, None, None)
    gamma = np.zeros(n)
    for lam in lambdas:
        lam_i = lam * raiz
        if gamma0 is not None:
            gamma = theta(gamma0, lam_i)
        it = 0
        for it in range(1, max_iter + 1):
            novo = theta(Q @ (Q.T @ gamma) + r, lam_i)
            delta = np.max(np.abs(novo - gamma))
            gamma = novo
            if delta < tol * escala:
                break
        df_ = int(np.count_nonzero(gamma))
        if df_ > n / 2:
            break
        res = r - (gamma - Q @ (Q.T @ gamma))  # (I − H)(y − γ)
        rss = float(res @ res)
        bic = m * np.log(rss / m) + (df_ + 1) * (np.log(m) + 1) if rss > 0 else np.inf
        linhas.append((lam, df_, rss, bic, it))
        if guardar_caminho:
            gammas.append(gamma.copy())
        if bic < melhor[0]:
            melhor = (bic, lam, gamma.copy())
    _, lam_ot, g = melhor
    beta = np.linalg.solve(R, Q.T @ (y - g))
    caminho = pd.DataFrame(linhas, columns=["lambda", "DF", "RSS", "BIC*", "iteracoes"])
    return ResultadoIPOD(beta, g, lam_ot, caminho, np.array(gammas))


# =============================================================================
# LTS (FAST-LTS simplificado: subconjuntos elementares + passos de concentração)
# =============================================================================
def lts(X1, y, rng, n_sub=500, frac=None):
    n, p = X1.shape
    hh = int((n + p + 1) // 2) if frac is None else int(frac * n)

    def c_steps(idx, passos):
        obj = np.inf
        for _ in range(passos):
            b = np.linalg.lstsq(X1[idx], y[idx], rcond=None)[0]
            r2 = (y - X1 @ b) ** 2
            idx = np.argpartition(r2, hh)[:hh]
            novo = r2[idx].sum()
            if novo >= obj - 1e-12:
                break
            obj = novo
        return obj, idx

    cand = []
    for _ in range(n_sub):
        s = rng.choice(n, p, replace=False)
        cand.append(c_steps(s, 2))
    cand.sort(key=lambda t: t[0])
    obj, idx = min((c_steps(i, 100) for _, i in cand[:10]), key=lambda t: t[0])
    b = np.linalg.lstsq(X1[idx], y[idx], rcond=None)[0]
    res = y - X1 @ b
    s = MAD_K * np.median(np.abs(res - np.median(res)))
    inl = np.abs(res) / s <= CORTE_RESIDUO
    b_rw = np.linalg.lstsq(X1[inl], y[inl], rcond=None)[0]  # reponderação (passo de eficiência)
    res_rw = y - X1 @ b_rw
    s_rw = MAD_K * np.median(np.abs(res_rw[inl] - np.median(res_rw[inl])))
    return b_rw, res_rw, s_rw


# =============================================================================
# Métodos (todos recebem X padronizado sem intercepto e devolvem beta com intercepto e a máscara de outliers)
# =============================================================================
def _x1(X):
    return np.column_stack([np.ones(len(X)), X])


def _mad(r):
    return MAD_K * np.median(np.abs(r - np.median(r)))


def m_mqo(X, y, rng):
    X1 = _x1(X)
    b = np.linalg.lstsq(X1, y, rcond=None)[0]
    n, p = X1.shape
    e = y - X1 @ b
    h = np.einsum("ij,ij->i", *(2 * [np.linalg.qr(X1)[0]]))
    s2 = (e @ e - e ** 2 / (1 - h)) / (n - p - 1)  # variância sem a observação i (leave-one-out)
    t = e / np.sqrt(s2 * (1 - h))                # resíduo estudentizado externamente
    return b, np.abs(t) > CORTE_RESIDUO, {}


def m_huber(X, y, rng):
    from sklearn.linear_model import HuberRegressor
    m = HuberRegressor(epsilon=1.345, max_iter=1000, alpha=0.0).fit(X, y)
    b = np.r_[m.intercept_, m.coef_]
    return b, np.abs(y - _x1(X) @ b) / m.scale_ > CORTE_RESIDUO, {}


def m_lasso(X, y, rng):
    from sklearn.linear_model import LassoCV
    m = LassoCV(cv=5, random_state=int(rng.integers(1 << 31))).fit(X, y)
    b = np.r_[m.intercept_, m.coef_]
    e = y - _x1(X) @ b
    return b, np.abs(e) / _mad(e) > CORTE_RESIDUO, {"alpha": float(m.alpha_)}


def m_ransac(X, y, rng):
    from sklearn.linear_model import LinearRegression, RANSACRegressor
    m = RANSACRegressor(LinearRegression(), max_trials=1000, random_state=int(rng.integers(1 << 31))).fit(X, y)
    b = np.r_[m.estimator_.intercept_, m.estimator_.coef_]
    return b, ~m.inlier_mask_, {}


def m_lts(X, y, rng):
    b, e, s = lts(_x1(X), y, rng)
    return b, np.abs(e) / s > CORTE_RESIDUO, {}


def m_soft_ipod(X, y, rng):
    r = theta_ipod(_x1(X), y, "soft")
    return r.beta, r.outliers, {"lambda": r.lam}


def m_hard_ipod(X, y, rng):
    r = theta_ipod(_x1(X), y, "hard")
    return r.beta, r.outliers, {"lambda": r.lam}


def m_hard_ipod_lts(X, y, rng):
    X1 = _x1(X)
    b0, _, _ = lts(X1, y, rng)
    r = theta_ipod(X1, y, "hard", gamma0=y - X1 @ b0)
    return r.beta, r.outliers, {"lambda": r.lam}


METODOS = {
    "MQO": m_mqo,
    "Huber": m_huber,
    "Lasso": m_lasso,
    "RANSAC": m_ransac,
    "LTS": m_lts,
    "Soft-IPOD": m_soft_ipod,
    "Hard-IPOD": m_hard_ipod,
    "Hard-IPOD (LTS)": m_hard_ipod_lts,
}
METODOS_IPOD = ["Soft-IPOD", "Hard-IPOD", "Hard-IPOD (LTS)"]

# métrica: (descrição, menor é melhor?)
METRICAS = {
    "M": ("mascaramento: fração dos outliers verdadeiros não detectados", True),
    "S": ("swamping: fração das observações normais marcadas como outlier", True),
    "JD": ("detecção conjunta: 1 se todos os outliers foram detectados", False),
    "F1": ("média harmônica de precisão e revocação da detecção", False),
    "erro_beta": ("||β̂ − β_ref|| / ||β_ref||, β_ref = MQO na amostra antes da contaminação", True),
    "RMSE": ("raiz do erro quadrático médio no teste limpo", True),
    "MAE": ("erro absoluto médio no teste limpo", True),
    "R2": ("coeficiente de determinação no teste limpo", False),
    "tempo_s": ("tempo de ajuste em segundos", True),
}


def metricas_rodada(mask_v, mask_d, b, b_ref, X_te, y_te):
    o, d = mask_v, mask_d
    vp = int((o & d).sum())
    prec = vp / d.sum() if d.sum() else 0.0
    rev = vp / o.sum()
    pred = _x1(X_te) @ b
    e = y_te - pred
    return {
        "M": 1 - rev,
        "S": float((d & ~o).sum() / (~o).sum()),
        "JD": float(vp == o.sum()),
        "F1": 2 * prec * rev / (prec + rev) if prec + rev else 0.0,
        "n_detectados": int(d.sum()),
        "erro_beta": float(np.linalg.norm(b - b_ref) / np.linalg.norm(b_ref)),
        "RMSE": float(np.sqrt(np.mean(e ** 2))),
        "MAE": float(np.mean(np.abs(e))),
        "R2": float(1 - np.sum(e ** 2) / np.sum((y_te - y_te.mean()) ** 2)),
    }


# =============================================================================
# Execução
# =============================================================================
@dataclass
class Resultado:
    por_rodada: pd.DataFrame
    settings: dict
    errors: pd.DataFrame
    exemplo: dict = field(default_factory=dict)  # dados da rodada 1 (para os gráficos de explicabilidade)

    # ---- resumos -------------------------------------------------------------
    def resumo(self, estat="median"):
        cols = [c for c in [*METRICAS, "n_detectados"] if c in self.por_rodada]
        return self.por_rodada.groupby(["mecanismo", "metodo"])[cols].agg(estat).round(4)

    @property
    def ranking(self):
        """Posto médio por cenário: média dos postos em F1 e RMSE (1 = melhor), calculados em cada rodada."""
        d = self.por_rodada.copy()
        d["posto_F1"] = d.groupby(["mecanismo", "rodada"])["F1"].rank(ascending=False)
        d["posto_RMSE"] = d.groupby(["mecanismo", "rodada"])["RMSE"].rank(ascending=True)
        d["posto"] = (d["posto_F1"] + d["posto_RMSE"]) / 2
        t = d.pivot_table(index="metodo", columns="mecanismo", values="posto", aggfunc="mean")
        t["Geral"] = t.mean(axis=1)
        return t.sort_values("Geral")

    def metric_ranking(self, metrica):
        menor = METRICAS[metrica][1]
        d = self.por_rodada.copy()
        d["posto"] = d.groupby(["mecanismo", "rodada"])[metrica].rank(ascending=menor)
        return d.pivot_table(index="metodo", columns="mecanismo", values="posto", aggfunc="mean")

    def friedman(self, metrica="F1"):
        linhas = []
        for mec, g in self.por_rodada.groupby("mecanismo"):
            w = g.pivot(index="rodada", columns="metodo", values=metrica)
            if w.nunique().max() <= 1 or len(w) < 2:
                continue
            est, p = stats.friedmanchisquare(*[w[c] for c in w])
            linhas.append({"mecanismo": mec, "metrica": metrica, "qui2": est, "p": p, "n_rodadas": len(w)})
        return pd.DataFrame(linhas)

    def nemenyi(self, metrica="F1", alpha=0.05):
        """Postos médios e diferença crítica de Nemenyi (Demšar, 2006)."""
        menor = METRICAS[metrica][1]
        linhas = []
        for mec, g in self.por_rodada.groupby("mecanismo"):
            w = g.pivot(index="rodada", columns="metodo", values=metrica)
            postos = w.rank(axis=1, ascending=menor).mean()
            k, N = w.shape[1], w.shape[0]
            q = stats.studentized_range.ppf(1 - alpha, k, np.inf) / np.sqrt(2)
            cd = q * np.sqrt(k * (k + 1) / (6 * N))
            for met, pm in postos.items():
                linhas.append({"mecanismo": mec, "metrica": metrica, "metodo": met, "posto_medio": pm, "CD": cd})
        return pd.DataFrame(linhas)

    def wilcoxon(self, metrica="F1", referencia="Hard-IPOD (LTS)", alpha=0.05):
        """Wilcoxon pareado da referência contra cada método, com correção de Holm dentro do mecanismo."""
        menor = METRICAS[metrica][1]
        linhas = []
        for mec, g in self.por_rodada.groupby("mecanismo"):
            w = g.pivot(index="rodada", columns="metodo", values=metrica)
            if referencia not in w:
                continue
            bloco = []
            for met in w.columns.drop(referencia):
                dif = w[referencia] - w[met]
                p = 1.0 if np.allclose(dif, 0) else stats.wilcoxon(w[referencia], w[met], zero_method="zsplit").pvalue
                bloco.append({"mecanismo": mec, "metrica": metrica, "referencia": referencia, "metodo": met,
                              "mediana_dif": float(np.median(dif)), "p": p})
            ordem = np.argsort([b["p"] for b in bloco])
            m_ = len(bloco)
            acum = 0.0
            for j, i in enumerate(ordem):
                acum = max(acum, min(1.0, (m_ - j) * bloco[i]["p"]))
                bloco[i]["p_holm"] = acum
            for b in bloco:
                melhor_ref = (b["mediana_dif"] < 0) if menor else (b["mediana_dif"] > 0)
                b["melhor"] = "" if b["p_holm"] >= alpha or b["mediana_dif"] == 0 else (
                    referencia if melhor_ref else b["metodo"])
            linhas += bloco
        return pd.DataFrame(linhas)

    @property
    def tradeoff(self):
        """Tempo médio × F1 mediano, com a fronteira de Pareto (mais rápido e mais preciso)."""
        g = self.por_rodada.groupby(["mecanismo", "metodo"]).agg(tempo_s=("tempo_s", "mean"),
                                                                   F1=("F1", "median")).reset_index()
        geral = g.groupby("metodo")[["tempo_s", "F1"]].mean().reset_index().assign(mecanismo="Geral")
        g = pd.concat([g, geral])
        g["pareto"] = False
        for mec, b in g.groupby("mecanismo"):
            for i, row in b.iterrows():
                dom = ((b["tempo_s"] <= row.tempo_s) & (b["F1"] >= row.F1) &
                       ((b["tempo_s"] < row.tempo_s) | (b["F1"] > row.F1))).any()
                g.loc[(g["mecanismo"] == mec) & (g["metodo"] == row.metodo), "pareto"] = not dom
        return g.rename(columns={"mecanismo": "cenario"}).reset_index(drop=True)

    def __repr__(self):
        r = self.ranking
        linhas = [f"ipodbench {__version__}: {self.settings['rounds']} rodadas × {len(self.settings['mecanismos'])} "
                  f"mecanismos × {len(self.settings['metodos'])} métodos; erros: {len(self.errors)}"]
        for mec in self.settings["mecanismos"]:
            top = r[mec].sort_values().index[:3].tolist()
            linhas.append(f"  {mec:12s} top 3 (posto médio F1+RMSE): {', '.join(top)}")
        t = self.tradeoff[self.tradeoff.cenario == "Geral"]
        linhas.append(f"  mais rápido: {t.sort_values('tempo_s').metodo.iloc[0]}; "
                      f"fronteira de Pareto (geral): {', '.join(t[t.pareto].metodo)}")
        return "\n".join(linhas)

    # ---- gráficos ------------------------------------------------------------
    def plot_boxplot(self, metrica, ax=None):
        import matplotlib.pyplot as plt
        mecs = self.settings["mecanismos"]
        metodos = self.settings["metodos"]
        fig, axes = plt.subplots(1, len(mecs), figsize=(5 * len(mecs), 4.2), sharey=True)
        axes = np.atleast_1d(axes)
        for a, mec in zip(axes, mecs):
            g = self.por_rodada[self.por_rodada.mecanismo == mec]
            a.boxplot([g[g.metodo == m][metrica] for m in metodos], tick_labels=metodos, vert=True)
            a.set_title(mec)
            a.tick_params(axis="x", rotation=60)
            a.grid(axis="y", alpha=.3)
        seta = "menor é melhor" if METRICAS[metrica][1] else "maior é melhor"
        axes[0].set_ylabel(f"{metrica} ({seta})")
        fig.suptitle(f"{metrica}: {METRICAS[metrica][0]}", fontsize=10)
        fig.tight_layout()
        return fig

    def plot_median_heatmap(self):
        import matplotlib.pyplot as plt
        mets = ["M", "S", "F1", "erro_beta", "RMSE", "tempo_s"]
        mecs = self.settings["mecanismos"]
        fig, axes = plt.subplots(1, len(mecs), figsize=(5.5 * len(mecs), 4.2))
        for a, mec in zip(np.atleast_1d(axes), mecs):
            t = self.resumo().loc[mec][mets].reindex(self.settings["metodos"])
            cor = t.rank(ascending=True)
            for c in mets:
                if not METRICAS[c][1]:
                    cor[c] = t[c].rank(ascending=False)
            a.imshow(cor.values, cmap="Blues_r", aspect="auto")
            for i in range(t.shape[0]):
                for j in range(t.shape[1]):
                    a.text(j, i, f"{t.iat[i, j]:.3g}", ha="center", va="center", fontsize=7)
            a.set_xticks(range(len(mets)), mets)
            a.set_yticks(range(len(t)), t.index)
            a.set_title(mec)
        fig.suptitle("Medianas nas rodadas (cor: posição na métrica; mais escuro = melhor)", fontsize=10)
        fig.tight_layout()
        return fig

    def plot_cd_diagram(self, mecanismo, metrica="F1"):
        import matplotlib.pyplot as plt
        t = self.nemenyi(metrica)
        t = t[t.mecanismo == mecanismo].sort_values("posto_medio")
        cd = t.CD.iloc[0]
        fig, ax = plt.subplots(figsize=(8, 0.45 * len(t) + 1))
        y = np.arange(len(t))[::-1]
        ax.errorbar(t.posto_medio, y, xerr=cd / 2, fmt="o", capsize=4)
        ax.set_yticks(y, t.metodo)
        ax.set_xlabel(f"posto médio em {metrica} (1 = melhor); barras = ±CD/2 (CD = {cd:.2f})")
        ax.set_title(f"Nemenyi — {mecanismo}: intervalos que não se sobrepõem diferem a 5%")
        ax.grid(axis="x", alpha=.3)
        fig.tight_layout()
        return fig

    def plot_tradeoff(self):
        import matplotlib.pyplot as plt
        t = self.tradeoff[self.tradeoff.cenario == "Geral"]
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.scatter(t.tempo_s, t.F1, c=np.where(t.pareto, "C3", "C0"))
        for _, r in t.iterrows():
            ax.annotate(r.metodo, (r.tempo_s, r.F1), fontsize=8, xytext=(4, 3), textcoords="offset points")
        ax.set_xscale("log")
        ax.set_xlabel("tempo médio por ajuste (s, escala log)")
        ax.set_ylabel("F1 mediano (média dos mecanismos)")
        ax.set_title("Tempo × acurácia de detecção (vermelho = fronteira de Pareto)")
        ax.grid(alpha=.3)
        fig.tight_layout()
        return fig

    def plot_caminho(self):
        """Explicabilidade do Θ-IPOD na rodada 1: caminho de soluções de γ e curva do BIC*."""
        import matplotlib.pyplot as plt
        ex = self.exemplo
        if not ex:
            return None
        r, mask = ex["ipod"], ex["mask"]
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.2))
        lam = r.caminho["lambda"].values[: len(r.gammas)]
        for i in np.flatnonzero(np.abs(r.gammas).max(0) > 0)[:400]:
            a1.plot(lam, r.gammas[:, i], color="C3" if mask[i] else "C0", lw=.6, alpha=.6)
        a1.axvline(r.lam, color="k", ls="--", lw=1)
        a1.set_xscale("log")
        a1.invert_xaxis()
        a1.set_xlabel("λ (decrescente)")
        a1.set_ylabel("γ̂ᵢ")
        a1.set_title(f"Caminho de soluções — {ex['mecanismo']} (vermelho = outlier verdadeiro)")
        a2.plot(r.caminho["lambda"], r.caminho["BIC*"])
        a2.axvline(r.lam, color="k", ls="--", lw=1, label=f"λ escolhido (DF = {int(r.outliers.sum())})")
        a2.set_xscale("log")
        a2.invert_xaxis()
        a2.set_xlabel("λ (decrescente)")
        a2.set_ylabel("BIC*")
        a2.legend()
        a2.set_title("Critério BIC* ao longo do caminho")
        fig.tight_layout()
        return fig

    # ---- gravação ------------------------------------------------------------
    def save(self, pasta):
        import matplotlib.pyplot as plt
        out = Path(pasta)
        (out / "figuras").mkdir(parents=True, exist_ok=True)
        (out / "tabelas").mkdir(exist_ok=True)
        gravados = []

        def csv(df, nome, index=False):
            p = out / nome
            df.to_csv(p, index=index)
            gravados.append(p)

        csv(self.por_rodada, "resultados_por_rodada.csv")
        csv(self.resumo("median").reset_index(), "resumo_medianas.csv")
        csv(self.resumo("mean").reset_index(), "resumo_medias.csv")
        csv(self.resumo("std").reset_index(), "resumo_desvios.csv")
        csv(self.ranking.round(3), "ranking_por_cenario.csv", index=True)
        csv(pd.concat([self.friedman(m) for m in ["F1", "RMSE", "erro_beta"]]), "teste_friedman.csv")
        csv(pd.concat([self.nemenyi(m) for m in ["F1", "RMSE"]]), "postos_nemenyi.csv")
        csv(pd.concat([self.wilcoxon(m) for m in ["F1", "RMSE", "erro_beta"]]), "wilcoxon_pareado.csv")
        csv(self.tradeoff, "tradeoff_tempo_acuracia.csv")
        csv(self.errors, "erros.csv")
        (out / "configuracao.json").write_text(json.dumps(self.settings, indent=2, ensure_ascii=False))
        amb = {"python": platform.python_version(), "plataforma": platform.platform(),
               "processador": platform.processor() or platform.machine(), "ipodbench": __version__}
        import scipy
        import sklearn
        amb.update(numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__, pandas=pd.__version__)
        (out / "ambiente.json").write_text(json.dumps(amb, indent=2))
        gravados += [out / "configuracao.json", out / "ambiente.json"]

        figs = {f"boxplot_{m}": self.plot_boxplot(m) for m in ["M", "S", "F1", "erro_beta", "RMSE", "tempo_s"]}
        figs["heatmap_medianas"] = self.plot_median_heatmap()
        for mec in self.settings["mecanismos"]:
            figs[f"cd_F1_{mec}"] = self.plot_cd_diagram(mec)
        figs["tradeoff_tempo_F1"] = self.plot_tradeoff()
        if self.exemplo:
            figs["ipod_caminho_bic"] = self.plot_caminho()
        for nome, f in figs.items():
            for ext in ("png", "pdf"):
                f.savefig(out / "figuras" / f"{nome}.{ext}", dpi=150 if ext == "png" else None, bbox_inches="tight")
                gravados.append(out / "figuras" / f"{nome}.{ext}")
            plt.close(f)

        # tabelas LaTeX (booktabs, vírgula decimal)
        def tex(df, nome, casas=3):
            s = df.to_latex(float_format=lambda v: f"{v:.{casas}f}".replace(".", ","), escape=True)
            (out / "tabelas" / nome).write_text(s)
            gravados.append(out / "tabelas" / nome)

        med = self.resumo("median")
        for mec in self.settings["mecanismos"]:
            tex(med.loc[mec][["M", "S", "JD", "F1", "erro_beta", "RMSE", "tempo_s"]], f"medianas_{mec}.tex")
        tex(self.ranking, "ranking_por_cenario.tex", 2)
        return gravados


def run_benchmark(df, alvo, mecanismos=None, metodos=None, rounds=30, n_treino=2000, n_teste=2000, taxa=0.10,
                  alavancagem=5.0, seed=42, checkpoint_path=None, verbose=True) -> Resultado:
    """Roda todos os métodos em todos os mecanismos, `rounds` vezes.

    Em cada rodada r (semente seed + r): sorteia amostras disjuntas de treino e de teste da base limpa, padroniza
    com as estatísticas do treino, ajusta o MQO na amostra limpa (β_ref), contamina o treino conforme o mecanismo e
    ajusta cada método no treino contaminado. As máscaras e as amostras são as mesmas para todos os métodos.
    """
    mecanismos = mecanismos or list(MECANISMOS)
    metodos = metodos or list(METODOS)
    preditores = [c for c in df.columns if c != alvo]
    Xall, yall = df[preditores].to_numpy(float), df[alvo].to_numpy(float)
    col_cond = preditores.index("MedInc") if "MedInc" in preditores else 0
    settings = dict(versao=__version__, alvo=alvo, preditores=preditores, mecanismos=mecanismos, metodos=metodos,
                    rounds=rounds, n_treino=n_treino, n_teste=n_teste, taxa=taxa, alavancagem=alavancagem,
                    seed=seed, corte_residuo=CORTE_RESIDUO, n_base=len(df), data_sha256=dataframe_sha256(df),
                    descricao_mecanismos={m: MECANISMOS[m] for m in mecanismos})
    linhas, erros, exemplo = [], [], {}
    t_ini = time.perf_counter()
    for mec in mecanismos:
        for rodada in range(1, rounds + 1):
            rng = np.random.default_rng(seed + rodada)
            idx = rng.permutation(len(df))
            tr, te = idx[:n_treino], idx[n_treino:n_treino + n_teste]
            mu, dp = Xall[tr].mean(0), Xall[tr].std(0)
            X, Xte = (Xall[tr] - mu) / dp, (Xall[te] - mu) / dp
            y, yte = yall[tr], yall[te]
            b_ref = np.linalg.lstsq(_x1(X), y, rcond=None)[0]
            sigma = _mad(y - _x1(X) @ b_ref)
            rng_c = np.random.default_rng([seed, rodada, mecanismos.index(mec)])
            Xc, yc, mask = contaminar(X, y, mec, taxa, rng_c, sigma, b_ref, alavancagem, col_cond)
            for met in metodos:
                rng_m = np.random.default_rng([seed, rodada, 99])
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        t0 = time.perf_counter()
                        b, det, extra = METODOS[met](Xc, yc, rng_m)
                        dt = time.perf_counter() - t0
                    linhas.append({"mecanismo": mec, "metodo": met, "rodada": rodada, "tempo_s": dt,
                                   **metricas_rodada(mask, np.asarray(det, bool), b, b_ref, Xte, yte), **extra})
                except Exception as e:  # registra e segue
                    erros.append({"mecanismo": mec, "metodo": met, "rodada": rodada, "erro": repr(e)})
            if rodada == 1 and mec == "ALAVANCAGEM":
                X1 = _x1(Xc)
                b0, _, _ = lts(X1, yc, np.random.default_rng([seed, rodada, 99]))
                exemplo = {"mecanismo": mec, "mask": mask,
                           "ipod": theta_ipod(X1, yc, "hard", gamma0=yc - X1 @ b0, guardar_caminho=True)}
            if checkpoint_path:
                pd.DataFrame(linhas).to_csv(checkpoint_path, index=False)
        if verbose:
            print(f"=== {mec}: {rounds}/{rounds} rodadas, {len(metodos)} métodos "
                  f"({time.perf_counter() - t_ini:.0f} s acumulados)", flush=True)
    settings["duracao_total_s"] = round(time.perf_counter() - t_ini, 1)
    return Resultado(pd.DataFrame(linhas), settings,
                     pd.DataFrame(erros, columns=["mecanismo", "metodo", "rodada", "erro"]), exemplo)
