"""Converte este anteprojeto (main.tex + capitulos/*.tex) em anteprojeto.typ, para gerar o PDF com o Typst.

O LaTeX é a fonte principal (modelo DSR para o Overleaf). Este conversor cobre só os comandos usados aqui.
Uso: python latex_para_typst.py && typst compile anteprojeto.typ
"""
import re
from pathlib import Path

RAIZ = Path(__file__).parent

MATH = {
    r"\Theta": "Θ", r"^*": "#super[\\*]", r"\lambda": "$lambda$", r"\eta": "$eta$", r"\gamma_i": "$gamma_i$",
    r"\hat{\gamma}": "$hat(gamma)$", r"\hat{\gamma}_i": "$hat(gamma)_i$", r"\times": "×", r"\lambda\sqrt{1-h_{ii}}":
    "$lambda sqrt(1 - h_(i i))$", r"\|(I-H)(y-\gamma)\|^2": "$||(I - H)(y - gamma)||^2$", r"p < 10^{-28}":
    "$p < 10^(-28)$", r"O \in \{10, 20, 50, 100, 200\}": "$O in {10, 20, 50, 100, 200}$", r"p \in \{15, 50\}":
    "$p in {15, 50}$", r"\beta = 0": "$beta = 0$", r"L_1": "$L_1$", r"R^2": "$R^2$", "np": "$n p$", "n/2": "$n slash 2$",
}


def math(m):
    s = m.group(1)
    if s in MATH:
        return MATH[s]
    t = s.replace("{,}", ",").replace(r"\%", "%").replace(r"\sigma", "sigma ").replace(r"\lambda", "lambda") \
         .replace(r"\eta", "eta")
    t = re.sub(r"\s+", " ", t).strip()
    t = t.replace(r"\%", "%").replace("%", '"%"')
    t = re.sub(r"(\d+),(\d+)", r'\1","\2', t)  # vírgula decimal em modo matemático
    return f"${t}$"


def citacoes(bib):
    """chave -> (autor no texto, autor entre parênteses, ano), a partir de \\bibitem[Autor(Ano)]{chave}."""
    out = {}
    for rot, chave in re.findall(r"\\bibitem\[([^\]]*)\]\{([^}]*)\}", bib):
        autor, ano = re.match(r"(.*)\((\d{4})\)", rot).groups()
        out[chave] = (autor, ano)
    return out


def converter(tex, cites):
    tex = re.sub(r"(?m)^\s*%.*\n", "", tex)                 # comentários de linha inteira
    tex = re.sub(r"(?<!\\)%.*", "", tex)
    # tabela
    def tabela(m):
        corpo = m.group(0)
        cap = re.search(r"\\caption\{(.*?)\}\s*\n", corpo).group(1)
        lab = re.search(r"\\label\{(.*?)\}", corpo).group(1)
        linhas = re.search(r"\\toprule(.*?)\\bottomrule", corpo, re.S).group(1).replace(r"\midrule", "")
        cel = [[c.strip() for c in l.split("&")] for l in linhas.split(r"\\") if l.strip()]
        n = len(cel[0])
        cab = ", ".join(f"[*{c}*]" for c in cel[0])
        resto = ",\n    ".join(", ".join(f"[{c}]" for c in r) for r in cel[1:])
        return (f"#figure(\n  text(size: 9.5pt, table(columns: {n}, align: (left,) + (center,) * {n - 1}, "
                f"stroke: none,\n    table.hline(), {cab}, table.hline(stroke: 0.5pt),\n    {resto},\n    "
                f"table.hline())),\n  caption: [{cap}],\n) <{lab}>\n")
    tex = re.sub(r"\\begin\{table\}.*?\\end\{table\}", tabela, tex, flags=re.S)

    def figura(m):
        corpo = m.group(0)
        arq = re.search(r"\\includegraphics\[[^\]]*\]\{(.*?)\}", corpo).group(1)
        cap = re.search(r"\\caption\{(.*?)\}", corpo).group(1)
        lab = re.search(r"\\label\{(.*?)\}", corpo).group(1)
        return f'#figure(image("{arq}", width: 100%), caption: [{cap}]) <{lab}>\n'
    tex = re.sub(r"\\begin\{figure\}.*?\\end\{figure\}", figura, tex, flags=re.S)

    tex = re.sub(r"\$([^$]+)\$", math, tex)
    tex = tex.replace(r"\LaTeX", "LaTeX")

    def cite(m, paren):
        partes = []
        for k in m.group(1).split(","):
            autor, ano = cites[k.strip()]
            partes.append(f"{autor}, {ano}" if paren else f"{autor} ({ano})")
        return "(" + "; ".join(partes) + ")" if paren else "; ".join(partes)
    tex = re.sub(r"\\citep\{([^}]*)\}", lambda m: cite(m, True), tex)
    tex = re.sub(r"\\citet\{([^}]*)\}", lambda m: cite(m, False), tex)
    tex = re.sub(r"\\ref\{([^}]*)\}", r"#ref(<\1>, supplement: none)", tex)

    for _ in range(3):  # comandos aninhados
        tex = re.sub(r"\\textbf\{([^{}]*)\}", r"*\1*", tex)
        tex = re.sub(r"\\(?:textit|questao|emph)\{([^{}]*)\}", r"_\1_", tex)
        tex = re.sub(r"\\texttt\{([^{}]*)\}", lambda m: "`" + m.group(1).replace("\\_", "_") + "`", tex)

    def cabecalho(nivel):
        return lambda m: "=" * nivel + " " + m.group(1) + (f" <{m.group(3)}>" if m.group(3) else "") + "\n"
    rot = r"\{(.*)\}\s*(\\label\{([^}]*)\})?\s*\n"
    tex = re.sub(r"\\chapter" + rot, cabecalho(1), tex)
    tex = re.sub(r"\\section" + rot, cabecalho(2), tex)
    tex = re.sub(r"\\subsection" + rot, cabecalho(3), tex)
    tex = re.sub(r"\\label\{([^}]*)\}", r"<\1>", tex)
    tex = tex.replace("~", " ").replace("---", "—").replace("--", "–").replace(r"\%", "%").replace(r"\&", "&")
    tex = tex.replace("\\_", "_")
    return tex


def main():
    main_tex = (RAIZ / "main.tex").read_text()
    cites = citacoes(main_tex)
    titulo = re.search(r"\\title\{(.*)\}\n", main_tex).group(1)
    titulo, subtitulo = titulo.split(r"\\\large")
    autor = re.search(r"\\author\{(.*)\}\n", main_tex).group(1).split(r"\\")
    data = re.search(r"\\date\{(.*)\}", main_tex).group(1)
    corpo = main_tex[main_tex.index(r"\chapter{Introdução}"): main_tex.index(r"\begin{thebibliography}")]
    corpo = re.sub(r"\\input\{(.*?)\}", lambda m: (RAIZ / f"{m.group(1)}.tex").read_text(), corpo)
    bib = re.findall(r"\\bibitem\[[^\]]*\]\{[^}]*\}\n(.*?)\n\n", main_tex[main_tex.index("thebibliography"):] + "\n\n", re.S)

    def ftxt(s):
        return converter(s, cites).strip()

    doc = f"""// GERADO por latex_para_typst.py a partir de main.tex e capitulos/*.tex. Não edite: edite o LaTeX.
#set document(title: "Anteprojeto DSR — Θ-IPOD", author: "{autor[0].strip()}")
#set page(paper: "a4", margin: (top: 3cm, bottom: 2cm, left: 3cm, right: 2cm), numbering: "1")
#set text(font: ("New Computer Modern", "Libertinus Serif"), size: 12pt, lang: "pt", region: "br")
#set par(justify: true, leading: 0.9em, spacing: 1.2em, first-line-indent: (amount: 1.25em, all: true))
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => {{ pagebreak(weak: true); v(2em); text(size: 20pt, it); v(1em) }}
#show heading: set block(above: 1.6em, below: 1em)
#set figure(supplement: it => if it.func() == table {{ "Tabela" }} else {{ "Figura" }})
#show figure.where(kind: table): set figure.caption(position: top)
#set outline(title: "Sumário")

#page(numbering: none)[
  #align(center)[
    #v(1fr)
    #text(size: 22pt, weight: "bold")[{ftxt(titulo)}]
    #v(1em)
    #text(size: 15pt)[{ftxt(subtitulo)}]
    #v(3em)
    #text(size: 13pt)[{autor[0].strip()}] \\
    {" \\ ".join(a.strip().replace("--", "–") for a in autor[1:])}
    #v(2em)
    {data.replace("--", "–")}
    #v(1fr)
  ]
]
#outline(depth: 3)

{ftxt(corpo)}

#heading(numbering: none)[Referências]
#set par(first-line-indent: 0em, hanging-indent: 1.25em)
{chr(10).join(ftxt(b) + chr(10) for b in bib)}
"""
    (RAIZ / "anteprojeto.typ").write_text(doc)


if __name__ == "__main__":
    main()
