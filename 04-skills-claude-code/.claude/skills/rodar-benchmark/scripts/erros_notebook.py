"""Lista as células com erro de um notebook executado (uma linha "=== ERRO NA CÉLULA ..." por erro)."""
import json
import sys

nb = json.load(open(sys.argv[1], encoding="utf-8"))
codigo = [c for c in nb["cells"] if c["cell_type"] == "code"]
for i, c in enumerate(codigo):
    for o in c.get("outputs", []):
        if o.get("output_type") == "error":
            print(f"=== ERRO NA CÉLULA {i}: {o['ename']}: {o['evalue'][:300]}")
