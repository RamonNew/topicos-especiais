# Dissertação Θ-IPOD — instruções para o Claude Code

Mestrado profissional em Computação Aplicada (PPComp/Ifes, Serra). Autor: Ramon de Holanda Nascimento. Orientador:
Prof. Dr. Sérgio Nery Simões. Tema: implementação em Python e avaliação do Θ-IPOD (She e Owen, 2011, JASA) para
detecção de _outliers_ em regressão linear, comparado com MQO, Huber, Lasso, RANSAC e LTS.

## Pastas (raiz: `/home/ramon/mestrado`)

| Pasta | Conteúdo |
|---|---|
| `dissertacao-typst/` | Dissertação em Typst (repositório git `RamonNew/dissertacao-ramon`). `capitulos/01..06-*.typ`, `pre-textuais/08-resumo.typ`, `09-abstract.typ`, `referencias.bib`, `dados/*.csv` (tabelas do cap. 5), `scripts/*.py` (figuras e tabelas), `figuras/`. `_abntifes/` não se edita. `rascunhos/` é ignorado pelo git. |
| `entregas/03-benchmark-ipod/` | Benchmark: `ipodbench.py` (Θ-IPOD, comparadores, mecanismos, métricas, testes), `benchmark_ipod_california.ipynb` e a pasta de referência `resultados/`. Execuções novas gravam em `resultados_<tema>/`. |
| `analises/` | Relatórios de análise (`AAAA-MM-DD-<tema>.md`) aguardando ou com aprovação do autor. |
| `IPOD2.ipynb` | Protótipo antigo (LI1 e LI2). Só leitura. |

## Ambiente

- Python: `/home/ramon/mestrado/.venv/bin/python -I` (numpy, scipy, scikit-learn, pandas, matplotlib, nbconvert).
- Notebooks: `/home/ramon/mestrado/.venv/bin/jupyter nbconvert --execute`, kernel `python3` do mesmo `.venv`.
- Typst: `~/.local/bin/typst compile --font-path _abntifes/fonts main.typ` (dentro de `dissertacao-typst/`).
- Arquivos temporários vão para o scratchpad da sessão, nunca para a raiz.

## Convenções do benchmark

- Uma execução = uma pasta `resultados_<tema>/` com `resultados_por_rodada.csv`, `resumo_{medianas,medias,desvios}.csv`,
  `ranking_por_cenario.csv`, `teste_friedman.csv`, `postos_nemenyi.csv`, `wilcoxon_pareado.csv`,
  `tradeoff_tempo_acuracia.csv`, `erros.csv`, `configuracao.json` (com `data_sha256`), `ambiente.json`, `figuras/`,
  `tabelas/`.
- Métricas: M (mascaramento), S (_swamping_), JD (detecção conjunta), F1, `erro_beta`, RMSE, MAE, R² (teste limpo),
  `tempo_s`. Mecanismos: VERTICAL, ALAVANCAGEM, CONDICIONAL (e os que forem acrescentados).
- Sementes: rodada r usa `seed + r`; a contaminação usa `default_rng([seed, rodada, índice do mecanismo])`. Com a
  mesma base e o mesmo `seed`, as amostras e as máscaras são idênticas entre execuções; o MQO, que é determinístico,
  deve dar exatamente os mesmos números (é a conferência de máscaras).
- Nunca sobrescrever uma pasta de resultados usada na dissertação. Pasta nova ou backup no scratchpad antes.

## Convenções da dissertação

- Estilo aplicado: intuição e resultados, poucas equações, demonstrações só citadas. Texto matemático denso vai para
  `rascunhos/`.
- Vírgula decimal (0,891), `%` colado ao número, milhar com ponto (18.868). Números citados vêm sempre de CSV.
- Pendências marcadas com `// TODO(Ramon): ...` no fonte. Não apagar um TODO sem resolvê-lo.
- Remissões `@sec-`, `@tab-`, `@fig-`, `@qua-`, `@eq-`, `@cap-` precisam de rótulo existente; citações `@chave`
  precisam existir em `referencias.bib`.
- Experimentos planejados no cap. 4: E1 reprodução, E2 comparação, E3 custo, E4 alta dimensão, E5 dados reais.

## Git

Commit e push só quando o autor pedir, um commit por etapa, no repositório `dissertacao-typst/`. Antes:
`git fetch && git pull --ff-only`. Não versionar `main.pdf` gerado localmente sem pedido nem arquivos `.pkl`.
