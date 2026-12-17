---
name: ciclo-experimento
description: Conduz o ciclo completo de um experimento da dissertação Θ-IPOD — propor e alterar o código do benchmark, rodar e acompanhar o notebook, analisar os resultados e redigir conclusões e, após a aprovação do autor, atualizar a dissertação — parando nos pontos de decisão. Use quando o autor descrever uma ideia ou hipótese a testar do começo ao fim ("teste X e, se fizer sentido, atualize a dissertação"), ou pedir para retomar um ciclo em andamento.
---

# Ciclo de um experimento

Leia o `CLAUDE.md` da raiz. O ciclo tem quatro etapas, cada uma com a sua skill. Execute cada etapa seguindo a skill
correspondente e pare nos portões, onde a decisão é do autor.

| Etapa | Skill | Portão ao final |
|---|---|---|
| 1. Propor e alterar | `propor-alteracao` | O autor aprova a proposta (o que muda, a pasta de resultados, o tempo estimado) antes da edição, se houver escolha real; e aprova execuções longas (mais de ~30 min). |
| 2. Rodar e acompanhar | `rodar-benchmark` | Nenhum, se terminou sem erros; se houve erro ou lentidão anômala, o autor decide. |
| 3. Analisar e concluir | `analisar-resultados` | **O autor aprova as conclusões** (obrigatório). |
| 4. Atualizar a dissertação | `atualizar-dissertacao` | O autor pede o commit e o push. |

## Retomar um ciclo

Descubra em que etapa o ciclo parou:
- `analises/*.md` com `Situação: aguardando aprovação` → etapa 3, pedindo a aprovação;
- `aprovado em` sem `incorporado` → etapa 4;
- pasta `resultados_<tema>/` sem `configuracao.json`, ou processo `nbconvert` ativo (`pgrep -fa "[n]bconvert"`) → etapa 2;
- notebook novo sem pasta de resultados → etapa 2, começando pelo `MODO = "teste"`.

## Regras do ciclo

- Uma etapa só começa quando a anterior foi conferida.
- Nunca pule o portão da etapa 3: a dissertação só recebe conclusões aprovadas pelo autor nesta conversa ou
  registradas como aprovadas em `analises/`.
- Ao fim de cada etapa, informe em poucas linhas: o que foi feito, o que foi conferido e a próxima decisão.
- Ligue cada experimento a um dos experimentos planejados no capítulo 4 (E1 a E5) ou diga que é novo.
