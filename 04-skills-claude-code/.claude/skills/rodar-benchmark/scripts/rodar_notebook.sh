#!/bin/bash
# Executa um notebook do benchmark Θ-IPOD sem interface e confere o resultado.
#
# Uso:
#   rodar_notebook.sh NOTEBOOK PASTA_RESULTADOS [opções]
#     NOTEBOOK          caminho do .ipynb (relativo a entregas/03-benchmark-ipod ou absoluto)
#     PASTA_RESULTADOS  pasta onde o notebook grava (troca a atribuição OUT = "..."), ex.: resultados_lts_init
#   opções:
#     --modo teste|completo          troca MODO = "..." (padrão: não altera)
#     --prefixo NOME                 prefixo do notebook executado (padrão: nome do notebook; saída = <prefixo>_<pasta>_executado.ipynb)
#     --definir NOME=VALOR           troca a atribuição "NOME = ..." (expressão Python, ex.: TAXA=0.05); repetível
#
# Cada linha "===" do log marca um evento (início, mecanismo concluído, FALHA, ERRO NA CÉLULA, TUDO CONCLUÍDO).
set -u
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
RAIZ=/home/ramon/mestrado
NB_DIR=$RAIZ/entregas/03-benchmark-ipod
VENV=$RAIZ/.venv
NB=$1; RES=$2; shift 2
MODO=""; PREFIXO=""; DEFS=""
while [ $# -gt 0 ]; do
  case $1 in
    --modo) MODO=$2; shift 2;;
    --prefixo) PREFIXO=$2; shift 2;;
    --definir) DEFS="$DEFS"$'\n'"$2"; shift 2;;
    *) echo "opção desconhecida: $1"; exit 2;;
  esac
done
cd "$NB_DIR" || exit 1
SRC=$(realpath "$NB"); BASE=$(basename "$SRC" .ipynb); PREFIXO=${PREFIXO:-$BASE}
[ -f "$SRC" ] || { echo "=== FALHA: notebook não encontrado: $NB"; exit 1; }
[ "$RES" = "resultados" ] && { echo "=== FALHA: 'resultados' é a referência; use outra pasta"; exit 1; }
[ -e "$RES" ] && { echo "=== FALHA: $RES já existe; mova para o scratchpad antes (backup)"; exit 1; }

ENTRADA="_entrada_${BASE}.ipynb"
"$VENV/bin/python" -I - "$SRC" "$ENTRADA" "$RES" "$MODO" "$DEFS" <<'PY' || { echo "=== FALHA: não consegui preparar o notebook"; exit 1; }
import json, re, sys
src, dst, res, modo, defs = sys.argv[1:]
defs = [d.split("=", 1) for d in defs.splitlines() if d.strip()]
defs.append(("OUT", repr(res)))
if modo:
    defs.append(("MODO", repr(modo)))
n = {nome: 0 for nome, _ in defs}
nb = json.load(open(src, encoding="utf-8"))
for c in nb["cells"]:
    if c["cell_type"] != "code":
        continue
    s = "".join(c["source"])
    for nome, valor in defs:
        padrao = rf'^{re.escape(nome)} = [^#\n]*?(\s*#.*)?$'
        s, k = re.subn(padrao, lambda m: f"{nome} = {valor}" + (m.group(1) or ""), s, flags=re.M); n[nome] += k
    c["source"] = s
for nome, k in n.items():
    assert k == 1, f"esperava 1 atribuição {nome}, achei {k}"
json.dump(nb, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PY

echo "=== $(date '+%F %T') início notebook=$BASE resultados=$RES modo=${MODO:-inalterado} definir=[$(echo $DEFS)]"
SAIDA="${PREFIXO}_${RES}_executado.ipynb"
"$VENV/bin/jupyter" nbconvert --to notebook --execute --allow-errors --ExecutePreprocessor.timeout=-1 \
  --ExecutePreprocessor.kernel_name=python3 --output "$SAIDA" "$ENTRADA" 2>&1 | grep -v "TCP without encryption"
rm -f "$ENTRADA" checkpoint_parcial.csv
"$VENV/bin/python" -I "$SCRIPT_DIR/erros_notebook.py" "$SAIDA"
# eventos do ipodbench (=== MECANISMO: 30/30 rodadas) ficam no notebook executado
"$VENV/bin/python" -I -c "
import json,sys
for c in json.load(open(sys.argv[1]))['cells']:
    for o in c.get('outputs', []):
        for l in ''.join(o.get('text', '')).splitlines():
            if l.startswith('==='): print(l)" "$SAIDA"
if [ -f "$RES/configuracao.json" ]; then
  echo "=== $(date '+%F %T') fim (configuracao.json gravado em $RES/)"
else
  echo "=== $(date '+%F %T') FALHA: $RES/configuracao.json não foi gravado"; exit 1
fi
echo "=== TUDO CONCLUÍDO"
