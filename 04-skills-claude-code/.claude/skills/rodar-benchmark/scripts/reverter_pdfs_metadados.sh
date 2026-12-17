#!/bin/bash
# Volta à versão do commit os PDFs alterados cujo conteúdo só mudou nos metadados de geração.
# Uso: reverter_pdfs_metadados.sh PASTA   (lista em "REAL" os PDFs com mudança de conteúdo, que ficam)
#
# Campos ignorados na comparação (os valores são trocados por "X", o resto do arquivo é comparado):
#   - /CreationDate e /ModDate do dicionário Info (matplotlib, Typst);
#   - /ID do trailer;
#   - xmp:CreateDate, xmp:ModifyDate, xmp:MetadataDate e xmpMM:InstanceID do bloco XMP (Typst).
cd "$1" || exit 1

normalizar() {
  LC_ALL=C sed -E \
    -e 's#(/(CreationDate|ModDate) *\()[^)]*\)#\1X)#g' \
    -e 's#/ID *\[[^]]*\]#/ID[X]#g' \
    -e 's#<(xmp:(CreateDate|ModifyDate|MetadataDate)|xmpMM:InstanceID)>[^<]*<#<\1>X<#g'
}

for f in $(git diff --name-only --relative -- '*.pdf'); do
  if cmp -s <(git show "HEAD:./$f" | normalizar) <(normalizar < "$f"); then
    git checkout -q -- "$f"; echo "revertido (só metadados): $f"
  else
    echo "REAL: $f"
  fi
done
