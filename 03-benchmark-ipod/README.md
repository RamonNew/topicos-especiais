# Benchmark Θ-IPOD (ipodbench)

Reorganização do protótipo `IPOD2.ipynb` no formato do `benchmark_adult_completo.ipynb` (benchmark de imputação):

| `benchmark_adult_completo` (imputação) | este benchmark (detecção de outliers) |
|---|---|
| base Adult (UCI) | base California Housing (scikit-learn), 18.868 quarteirões após a limpeza |
| mecanismos de ausência MCAR, MAR, MNAR | mecanismos de contaminação VERTICAL, ALAVANCAGEM, CONDICIONAL (10% do treino) |
| 13 técnicas de imputação | 8 métodos: MQO, Huber, Lasso, RANSAC, LTS, Soft-IPOD, Hard-IPOD, Hard-IPOD (LTS) |
| MAE, RMSE, NRMSE, viés… | M, S, JD, F1 (detecção), `erro_beta`, RMSE, MAE, R² (estimação e predição), tempo |
| ranking, Friedman, Nemenyi, Wilcoxon-Holm, trade-off | idem |
| pacote `imputebench` | módulo `ipodbench.py` (nesta pasta) |

Arquivos:
- `ipodbench.py` — Θ-IPOD (Algoritmo 2 de She e Owen, uma decomposição QR, caminho de soluções, BIC*), LTS
  (FAST-LTS simplificado), comparadores, mecanismos, métricas, testes e gravação.
- `benchmark_ipod_california.ipynb` — notebook limpo; `benchmark_ipod_california_executado.ipynb` — executado, com
  figuras (30 rodadas, ~1 min).
- `prototipo/IPOD2.ipynb` — protótipo original, com as saídas usadas nas Learning Iterations 1 e 2 do anteprojeto.
- `requirements.txt` — versões usadas na execução gravada.
- `resultados/` — CSVs, `configuracao.json` (com o hash da base), `ambiente.json`, `figuras/` (PNG e PDF) e
  `tabelas/` (LaTeX).

Principais resultados (medianas em 30 rodadas, `resultados/resumo_medianas.csv`): o Hard-IPOD tem o melhor F1 nos
mecanismos VERTICAL (0,891) e CONDICIONAL (0,895), com S ≈ 0,02 e cerca de 0,02 s por ajuste; o Soft-IPOD com BIC*
não marca nenhum outlier; no mecanismo ALAVANCAGEM todos os métodos falham (melhor F1: 0,534, do Lasso).
