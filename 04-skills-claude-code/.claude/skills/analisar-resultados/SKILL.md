---
name: analisar-resultados
description: Revisa os resultados de uma execução do benchmark Θ-IPOD (pastas resultados_*/ em entregas/03-benchmark-ipod), confere a integridade, compara com a execução de referência e com o texto atual da dissertação, e redige as conclusões que podem contribuir para a dissertação num relatório em analises/, que fica aguardando a aprovação do autor. Use depois de uma execução terminar, ou quando o autor pedir para revisar, interpretar, comparar ou tirar conclusões de resultados.
---

# Analisar resultados e propor conclusões

Leia o `CLAUDE.md` da raiz. Esta etapa **não altera a dissertação**. Ela termina num relatório com status
"aguardando aprovação".

## 1. Delimitar

- Pasta dos resultados novos e a referência de comparação (normalmente `entregas/03-benchmark-ipod/resultados/`).
- Pergunta do experimento: tire da proposta feita em `/propor-alteracao`, do markdown inicial do notebook ou do autor.
- Seções da dissertação relacionadas: `grep` em `dissertacao-typst/capitulos/*.typ` pelos métodos, pelas métricas e
  pelo experimento (E1 a E5).

## 2. Delegar a análise numérica

Lance o agente **`analista-resultados`** com: a pasta nova, a referência, a pergunta e as seções relacionadas. Ele
devolve:
- as conferências de integridade (erros, rodadas completas, base e máscaras iguais);
- as tabelas principais (M, S, JD, F1, `erro_beta`, RMSE, tempo, postos, testes);
- as diferenças em relação à referência e ao que o texto afirma hoje.

Se a análise tiver frentes independentes (por exemplo, detecção e tempo de experimentos diferentes), lance um agente
por frente em paralelo.

## 3. Redigir o relatório

Grave em `analises/AAAA-MM-DD-<tema>.md` (crie a pasta se não existir), com esta estrutura:

```markdown
# <Tema> — análise de AAAA-MM-DD

**Situação:** aguardando aprovação
**Resultados:** `entregas/03-benchmark-ipod/<pasta>` | **Referência:** `<pasta>`
**Pergunta:** <hipótese testada> | **Experimento:** E<n>

## Conferências
<lista curta: o que foi conferido e o resultado — números, não adjetivos>

## Resultados
<tabelas pequenas com os números que sustentam as conclusões; fonte de cada número (arquivo/coluna)>

## Conclusões propostas
C1. <afirmação curta, defensável pelos números acima>  — contribui para: <seção @sec-...>
C2. ...

## Impacto na dissertação
| Seção / arquivo | Situação atual do texto | Alteração proposta |
|---|---|---|

## Ressalvas e próximos passos
<limitações, verificações pendentes, experimentos que fortaleceriam as conclusões>
```

Regras:
- Cada conclusão deve vir de números do relatório. Distinga o que foi medido do que é interpretação.
- Diga quando um efeito pode ser só variação entre rodadas (desvio padrão em `resumo_desvios.csv`, Friedman, Wilcoxon
  com Holm). Diferenças de `tempo_s` abaixo de alguns milissegundos não são conclusivas.
- Compare com os números publicados por She e Owen (2011) quando o cenário for o do artigo.
- Aponte contradições com o texto atual da dissertação, mesmo que incômodas.

## 4. Pedir aprovação

Mostre ao autor um resumo do relatório: as conclusões C1, C2... e o impacto na dissertação, com o link para o
arquivo. Pergunte quais conclusões aprova, com ou sem ajustes. Ao receber a resposta, atualize a linha **Situação**
para `aprovado em DD/MM/AAAA: C1, C3 (C2 rejeitada: <motivo>)` e registre os ajustes pedidos. Só então sugira
`/atualizar-dissertacao`.
