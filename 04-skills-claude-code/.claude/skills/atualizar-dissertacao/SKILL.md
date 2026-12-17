---
name: atualizar-dissertacao
description: Atualiza a dissertação Θ-IPOD em Typst (dissertacao-typst/) com resultados e conclusões já aprovados pelo autor — gera as tabelas CSV de dados/ por script, reescreve os trechos dos capítulos no estilo aplicado, confere os números citados contra os CSV, registra a revisão e compila o PDF. Use somente depois de o autor aprovar as conclusões de um relatório em analises/ (ou aprovar explicitamente na conversa), quando ele pedir para atualizar o texto, as tabelas ou a dissertação com os resultados.
---

# Atualizar a dissertação com resultados aprovados

Leia o `CLAUDE.md` da raiz.

## 0. Portão de aprovação

Encontre o relatório em `analises/` com `**Situação:** aprovado em ...`, ou a aprovação explícita do autor nesta
conversa. Sem aprovação, **pare**: mostre as conclusões pendentes e peça a aprovação. Use só as conclusões
aprovadas, com os ajustes registrados.

## 1. Tabelas e figuras

1. As tabelas do capítulo 5 são CSV em `dissertacao-typst/dados/` (separador `;`, vírgula decimal), gerados por um
   script em `dissertacao-typst/scripts/` a partir de uma pasta de resultados. Se o script não existir, crie
   `scripts/tabelas_resultados.py` com docstring dizendo a pasta de entrada e os arquivos gerados.
2. Gere numa pasta temporária e compare antes de copiar:
   ```bash
   cd dissertacao-typst && /home/ramon/mestrado/.venv/bin/python -I scripts/<script>.py <pasta> --destino <scratchpad>/out
   for f in <scratchpad>/out/dados/*.csv; do cmp -s $f dados/$(basename $f) || echo "DIFERE: $(basename $f)"; done
   ```
3. Copie só os CSV e as figuras que deveriam mudar. Se mudou algo inesperado, investigue antes de seguir.
4. Figuras do benchmark: use os PDF de `<pasta>/figuras/` copiados para `dissertacao-typst/figuras/`.

## 2. Texto

Delegue a redação ao agente **`redator-dissertacao`**. Passe:
- as conclusões aprovadas;
- a tabela "Impacto na dissertação" do relatório;
- os CSV gerados;
- os arquivos e as seções a alterar (normalmente `capitulos/05-resultados.typ`, e o cap. 4 se o delineamento mudou).

Depois, lance o agente **`conferente-numeros`** sobre os arquivos alterados. Corrija tudo o que ele apontar antes
de seguir.

Procure também menções antigas que ficaram desatualizadas, em todos os capítulos, no resumo e no abstract
(`pre-textuais/08-resumo.typ`, `09-abstract.typ`) e na conclusão (`capitulos/06-conclusao.typ`): `grep` pelo valor
antigo, pelo nome do método e por "mais rápido", "melhor", "menor mascaramento" etc.

## 3. Registro e compilação

1. Em `dissertacao-typst/REVISAO.md` (crie se não existir), acrescente `## Ajuste de DD/MM/AAAA: <tema>` com:
   - o que motivou o ajuste e o link para o relatório em `analises/`;
   - o que foi conferido;
   - a tabela `| Arquivo | Alteração |`.
2. Compile: `cd dissertacao-typst && ~/.local/bin/typst compile --font-path _abntifes/fonts main.typ`. Erros
   bloqueiam; avisos novos precisam ser relatados.
3. Atualize a linha **Situação** do relatório para `incorporado à dissertação em DD/MM/AAAA`.
4. Atualize o checklist "Situação" do `dissertacao-typst/README.md`, se um experimento foi concluído.

## 4. Entregar

Resuma ao autor:
- arquivos alterados;
- trechos reescritos (antes → depois, curto);
- tabelas geradas;
- o resultado da conferência dos números e da compilação.

Commit e push só quando ele pedir, no repositório `dissertacao-typst/`. Antes, rode `git fetch` e `git pull --ff-only`.
