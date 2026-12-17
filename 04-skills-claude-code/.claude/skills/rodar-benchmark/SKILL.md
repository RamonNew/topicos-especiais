---
name: rodar-benchmark
description: Executa um notebook do benchmark Θ-IPOD (entregas/03-benchmark-ipod/*.ipynb) sem interface, em modo teste ou completo, acompanhando até o fim e conferindo erros, arquivos gravados, máscaras e tempos. Use quando o autor pedir para rodar, executar, reexecutar, testar (MODO teste) ou acompanhar um notebook do experimento, ou para parar e reiniciar uma execução com outros parâmetros.
---

# Rodar e acompanhar um notebook de benchmark

Leia o `CLAUDE.md` da raiz (ambiente, convenções). Esta skill roda na conversa principal, porque precisa do Monitor
para acompanhar execuções longas.

## 1. Preparar

1. Identifique o notebook e a pasta de resultados (`OUT` no notebook).
2. Confira se a pasta já existe. Se o objetivo é refazer, mova a pasta antiga para o scratchpad (backup) — não apague
   resultados. Nunca reexecute sobre `resultados/` (referência) sem pedido explícito.
3. Sem execução de teste anterior, rode primeiro `--modo teste` (3 rodadas) para medir o tempo por método e projetar
   a duração das 30 rodadas. Informe a projeção antes da execução completa.
4. Garanta que nada pesado está rodando (`pgrep -fa "[n]bconvert"`): execuções simultâneas distorcem `tempo_s`.

## 2. Executar

Use o script `scripts/rodar_notebook.sh` desta skill, desacoplado do terminal, com o log no scratchpad:

```bash
S=<scratchpad>; SK=/home/ramon/mestrado/.claude/skills/rodar-benchmark/scripts
setsid nohup $SK/rodar_notebook.sh benchmark_ipod_X.ipynb resultados_X \
  [--modo teste] [--definir NOME=VALOR] > $S/run_X.log 2>&1 &
```

O script copia o notebook trocando `MODO = "..."`, `OUT = "..."` e as atribuições pedidas em `--definir`, executa com
`jupyter nbconvert --execute --allow-errors` e grava `<nome>_<pasta>_executado.ipynb`. Também confere se
`configuracao.json` foi gravado e lista as células com erro.

## 3. Acompanhar

Monitor com o log filtrado nas linhas de evento (o `ipodbench` imprime `=== <MECANISMO>: 30/30 rodadas` a cada
mecanismo):

```bash
tail -n +1 -f $S/run_X.log | grep --line-buffered -E "^===|Traceback|Error|Killed" & T=$!
while pgrep -f "[r]odar_notebook.sh" >/dev/null; do sleep 10; done; sleep 1; kill $T; echo "PROCESSO TERMINOU"
```

- Progresso dentro de um mecanismo: `checkpoint_parcial.csv`, regravado a cada rodada.
- Se um método estiver muito mais lento que o esperado, **informe e proponha** (parar, mudar parâmetro); não pare
  sem a decisão do autor. Para parar: `pkill -f "[r]odar_notebook.sh"; pkill -f "[n]bconvert"` e confira com `pgrep`.

## 4. Conferir ao terminar

1. Sem `=== ERRO NA CÉLULA` no log; `erros.csv` vazio.
2. Contagem: métodos × mecanismos × rodadas em `resultados_por_rodada.csv` igual ao esperado por `configuracao.json`.
3. Máscaras: `data_sha256` igual ao da referência e, se o MQO rodou, métricas do MQO idênticas às da referência nas
   mesmas rodadas (exceto `tempo_s`).
4. Tempo médio por ajuste de cada método, por mecanismo, e duração total (`duracao_total_s`).
5. Figuras: o notebook executado deve ter as imagens embutidas (`grep -c '"image/png"'`).

Relate o resultado em tabela curta (mecanismo | rodadas | erros | observação) e sugira o próximo passo:
`/analisar-resultados`. Não faça commit sem pedido.
