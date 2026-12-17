# Tópicos Especiais — entregas

**Aluno:** Ramon de Holanda Nascimento · **Programa:** Mestrado Profissional em Computação Aplicada (PPComp/Ifes, campus Serra) · **Orientador:** Prof. Dr. Sérgio Nery Simões

Este repositório reúne as entregas da disciplina de Tópicos Especiais, todas ligadas à dissertação *Detecção de outliers por regressão penalizada não convexa: implementação em Python e avaliação do método Θ-IPOD*. O artigo base da dissertação é She e Owen (2011), *Outlier detection using nonconvex penalized regression*, JASA 106(494).

## Entregas

| # | Pasta | Entrega | Para abrir |
|---|---|---|---|
| 1 | [`01-fichamento/`](01-fichamento/) | Fichamento de quatro artigos sobre LLMs em engenharia de software, com comentários que relacionam cada artigo à pesquisa | [`fichamento.pdf`](01-fichamento/fichamento.pdf) |
| 2 | [`02-anteprojeto-dsr/`](02-anteprojeto-dsr/) | Anteprojeto no modelo de *Design Science Research*: método DSR (ciclos de Relevância, Design e Rigor), três Learning Iterations já executadas e a Learning Iteration final planejada | [`anteprojeto.pdf`](02-anteprojeto-dsr/anteprojeto.pdf) |
| 3 | [`03-benchmark-ipod/`](03-benchmark-ipod/) | Benchmark reprodutível do Θ-IPOD contra MQO, Huber, Lasso, RANSAC e LTS: 8 métodos × 3 mecanismos de contaminação × 30 rodadas na base California Housing | [`benchmark_ipod_california_executado.ipynb`](03-benchmark-ipod/benchmark_ipod_california_executado.ipynb) |
| 4 | [`04-skills-claude-code/`](04-skills-claude-code/) | Skills e agentes do Claude Code que organizam o ciclo de um experimento da dissertação: propor, rodar, analisar e atualizar o texto, com aprovação do autor antes de qualquer conclusão entrar na dissertação | [`.claude/skills/`](04-skills-claude-code/.claude/skills/) |

As entregas se conectam: o protótipo e o benchmark da pasta 3 são as Learning Iterations do anteprojeto (pasta 2), e as skills da pasta 4 automatizam a execução e a análise desse benchmark.

## Estrutura

```
.
├── 01-fichamento/
│   ├── fichamento.typ            fonte (Typst)
│   └── fichamento.pdf
├── 02-anteprojeto-dsr/
│   ├── main.tex                  fonte principal (LaTeX, modelo DSR; compila no Overleaf)
│   ├── capitulos/                método DSR, Learning Iterations, Learning Iteration final
│   ├── figuras/                  visão geral da DSR e o script que a gera
│   ├── latex_para_typst.py       converte o LaTeX em anteprojeto.typ
│   ├── anteprojeto.typ           gerado (não editar)
│   └── anteprojeto.pdf
├── 03-benchmark-ipod/
│   ├── ipodbench.py              Θ-IPOD, LTS, comparadores, contaminação, métricas, testes
│   ├── benchmark_ipod_california.ipynb            notebook limpo
│   ├── benchmark_ipod_california_executado.ipynb  notebook executado, com figuras
│   ├── resultados/               CSVs, configuracao.json, ambiente.json, figuras/, tabelas/
│   ├── prototipo/IPOD2.ipynb     protótipo original (Learning Iterations 1 e 2)
│   └── requirements.txt
└── 04-skills-claude-code/
    ├── CLAUDE.md                 convenções do projeto lidas pelas skills
    └── .claude/
        ├── skills/               ciclo-experimento, propor-alteracao, rodar-benchmark,
        │                         analisar-resultados, atualizar-dissertacao
        └── agents/               analista-resultados, conferente-numeros, redator-dissertacao
```

## Detalhes de cada entrega

### 1. Fichamento

Os quatro artigos são: Hou et al. (2024), revisão sistemática de LLMs em engenharia de software; Wang et al. (2024), LLMs em teste de software; Fan et al. (2023), panorama e problemas em aberto; e He, Treude e Lo (2025), sistemas multiagentes. Cada ficha tem referência, tema, objetivo, resumo, citação e comentário. Os comentários tratam de verificação de código gerado por LLM, de oráculos de teste para métodos estatísticos e da divisão do trabalho em agentes com papéis distintos, que é o que a pasta 4 implementa.

### 2. Anteprojeto DSR

O artefato da pesquisa é a biblioteca Θ-IPOD em Python, junto com o benchmark `ipodbench`. O documento segue o modelo DSR fornecido pelo professor e está organizado assim:
- **Ciclo de Relevância:** problema, requisitos R1–R4 e critérios C1–C3.
- **LI1:** prova de conceito em notebook. A escolha de λ pelo BIC* precisou de regras explícitas para funcionar.
- **LI2:** comparação exploratória no House Prices, no caso p > n e em Monte Carlo. Mostrou que, sem saber quais observações são de fato outliers, não é possível avaliar a detecção.
- **LI3:** o benchmark com contaminação controlada da pasta 3.
- **LI final:** reprodução das tabelas de She e Owen, conjunto HBK, custo e explicabilidade. Está **planejada**; os resultados ficam para a dissertação.

O LaTeX é a fonte. O PDF deste repositório foi gerado pelo Typst a partir do mesmo LaTeX, com `latex_para_typst.py`.

### 3. Benchmark Θ-IPOD

O benchmark reorganiza o protótipo `prototipo/IPOD2.ipynb` no formato de um benchmark de imputação usado no programa (base completa, mecanismos controlados, rodadas com sementes registradas, ranking, Friedman, Nemenyi, Wilcoxon-Holm e equilíbrio entre tempo e acurácia). Os mecanismos de contaminação são:
- **VERTICAL:** desvios só na resposta, em linhas sorteadas.
- **ALAVANCAGEM:** um grupo de pontos extremos nos preditores, o cenário de mascaramento.
- **CONDICIONAL:** desvios na resposta só entre os quarteirões de maior renda.

Resultados (medianas em 30 rodadas, [`resultados/resumo_medianas.csv`](03-benchmark-ipod/resultados/resumo_medianas.csv)):
- O **Hard-IPOD** tem o melhor F1 nos mecanismos VERTICAL (0,891) e CONDICIONAL (0,895), com cerca de 2% de falsos positivos e cerca de 0,02 s por ajuste.
- O **Soft-IPOD** com BIC* não marca nenhum outlier, como o artigo prevê para a penalidade convexa.
- No mecanismo **ALAVANCAGEM**, todos os métodos têm desempenho fraco.

### 4. Skills do Claude Code

As skills foram adaptadas de um conjunto usado em outra dissertação do programa. O ciclo tem quatro etapas, cada uma com um portão de decisão do autor:

| Etapa | Skill | Portão |
|---|---|---|
| Propor e alterar | `propor-alteracao` | O autor aprova a proposta e as execuções longas |
| Rodar e acompanhar | `rodar-benchmark` | Erros ou lentidão anômala voltam para o autor |
| Analisar e concluir | `analisar-resultados` | **O autor aprova as conclusões (obrigatório)** |
| Atualizar a dissertação | `atualizar-dissertacao` | O autor pede o commit |

Três agentes trabalham dentro dessas etapas: `analista-resultados`, que só lê os resultados e calcula; `redator-dissertacao`, que só escreve o que foi aprovado; e `conferente-numeros`, que confere cada número do texto contra os CSV. Para usar, copie `04-skills-claude-code/.claude` e o `CLAUDE.md` para a raiz do projeto da dissertação.

## Como reproduzir

```sh
# benchmark (cerca de 1 minuto; baixa a base California Housing na primeira vez)
python -m venv .venv && .venv/bin/pip install -r 03-benchmark-ipod/requirements.txt
cd 03-benchmark-ipod
../.venv/bin/jupyter nbconvert --to notebook --execute \
  --output benchmark_ipod_california_executado.ipynb benchmark_ipod_california.ipynb
cd ..

# fichamento e anteprojeto (Typst >= 0.13)
typst compile 01-fichamento/fichamento.typ
cd 02-anteprojeto-dsr && python latex_para_typst.py && typst compile anteprojeto.typ
```

Com a mesma base e a mesma semente, as métricas de detecção e de erro se repetem exatamente entre execuções; só os tempos variam alguns milissegundos.
