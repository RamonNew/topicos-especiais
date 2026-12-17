---
name: propor-alteracao
description: Propõe e implementa uma alteração no experimento da dissertação Θ-IPOD — novo método ou variante (por exemplo, outra estimativa inicial), novo mecanismo de contaminação, nova base, novo parâmetro, notebook derivado ou correção no ipodbench.py — garantindo que os resultados sejam gravados numa pasta nova, reprodutível e comparável à execução de referência. Use quando o autor quiser testar uma hipótese, mudar um parâmetro, acrescentar um método ou ajustar o ipodbench.
---

# Propor e alterar o código do experimento

Leia o `CLAUDE.md` da raiz. O objetivo é que cada alteração gere resultados **novos, gravados e comparáveis**, sem
tocar nos resultados já usados na dissertação.

## 1. Entender e propor (antes de editar)

1. Reformule a hipótese ou a pergunta da dissertação que a alteração responde e diga a qual experimento do capítulo 4
   (E1 a E5) ela se liga. Procure em `dissertacao-typst/capitulos/` os trechos e os `TODO(Ramon)` afetados.
2. Leia o código envolvido em `entregas/03-benchmark-ipod/ipodbench.py`: `theta_ipod` (núcleo), `lts`, o dicionário
   `METODOS`, `contaminar` e `MECANISMOS`, `metricas_rodada`, `run_benchmark` e `Resultado.save`.
3. Apresente a proposta em poucas linhas:
   - o que muda;
   - onde muda: notebook novo, célula nova ou `ipodbench.py`;
   - a pasta de resultados nova (`resultados_<tema>/`);
   - o que fica igual à referência: base (`data_sha256`), `seed`, `n_treino`, `n_teste`, `taxa`, mecanismos;
   - como verificar;
   - a estimativa de tempo, a partir de `tempo_s` em `resultados/resultados_por_rodada.csv`.
4. Se houver escolha real (por exemplo, alterar o padrão de um método existente ou criar um método novo), pergunte.
   Caso contrário, siga.

## 2. Implementar

Padrão preferido: **notebook derivado** de `benchmark_ipod_california.ipynb`:
- lê a `configuracao.json` da referência e confere `dataframe_sha256(df)` contra `data_sha256`;
- roda só o que é novo (`metodos=[...]` ou `mecanismos=[...]`), com os demais parâmetros iguais aos da referência;
- registra métodos novos acrescentando a função a `METODOS` (assinatura `f(X, y, rng) -> (beta, mascara, extras)`,
  com `beta` incluindo o intercepto);
- tem `MODO` ("completo"/"teste") e grava em `OUT = "resultados_<tema>"`;
- confere as máscaras: se o MQO estiver entre os métodos, as métricas dele devem ser **idênticas** às da referência
  nas mesmas rodadas (`np.testing.assert_array_equal`);
- junta com a referência numa pasta `resultados_<tema>/combinado/` quando a comparação exigir todos os métodos;
- deixa na célula markdown inicial o objetivo, o tempo estimado e o que é conferido.

Alteração no **`ipodbench.py`**:
- parâmetro novo com padrão que preserve o comportamento; se mudar o padrão, prove que os resultados de referência
  não mudam (rode o MQO e o Hard-IPOD em 3 rodadas e compare com `resultados/resultados_por_rodada.csv`, exceto
  `tempo_s`, com diferença máxima 0);
- docstring com o motivo e incremento de `__version__`;
- teste de propriedade quando fizer sentido: a limiarização rígida zera os valores abaixo do limiar; com os
  _outliers_ verdadeiros conhecidos, o β do Θ-IPOD coincide com o MQO só nas observações normais.

Nunca sobrescreva resultados existentes: pasta nova, ou backup no scratchpad antes.

## 3. Verificar antes de rodar

- Execute o teste rápido com `MODO = "teste"` via `/rodar-benchmark`.
- Mostre o diff ao autor e diga o próximo passo: `/rodar-benchmark`.

Commit só quando o autor pedir, seguindo o `CLAUDE.md`.
