"""Gera tests/hashes_ast_origem.csv: hash AST (sha256 de ast.dump) de cada função, classe e constante
copiada do repositório irmão, calculado na ORIGEM e na CÓPIA.

Uso (precisa do irmão; só leitura):
    python tests/gerar_hashes_origem.py <pasta do thwaites-dynamic-thinning>

O teste `tests/test_copias_irmao.py` não precisa do irmão: recalcula o hash da cópia e compara com
a coluna `hash_origem` gravada aqui.

Normalização declarada: em `caixa_aterramento.balanco` as duas importações de `thwaites_dyn.massa`
foram trocadas pelas dos módulos copiados (único trecho de corpo que difere). `hash_origem_bruto`
é o da origem como está; `hash_origem` é o da origem com essa troca (igual ao da cópia).
Constantes de caminho/densidade definidas por literal ou por `paths` na cópia não entram: só
entram as atribuições que existem com o mesmo nome na origem.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PKG = REPO / "src" / "derretimento_basal"

# módulo copiado -> lista de (arquivo de origem relativo ao irmão)
ORIGENS = {
    "nucleo_lagrangiano.py": ["arquivo/experimentos/derretimento_basal/comum/meng2025.py"],
    "caixa_aterramento.py": ["arquivo/experimentos/linha_aterramento/balancear_caixa_aterramento.py",
                             "arquivo/experimentos/linha_aterramento/comum/caixa_aterramento.py"],
    "massa_firn_gia.py": ["src/thwaites_dyn/massa/firn_gia.py"],
    "massa_entrada_saida.py": ["src/thwaites_dyn/massa/entrada_saida.py"],
    "estatistica.py": ["src/thwaites_dyn/estatistica.py"],
}
TROCAS = {  # (texto na origem) -> (texto na cópia), só para balanco
    "    from thwaites_dyn.massa import firn_gia as m08\n    from thwaites_dyn.massa import entrada_saida as m09\n":
    "    from derretimento_basal import massa_firn_gia as m08\n    from derretimento_basal import massa_entrada_saida as m09\n",
}


# Itens que diferem de propósito (declarado no cabeçalho do módulo): o teste os aceita só com este rótulo.
ADAPTACOES = {
    ("massa_entrada_saida.py", "SIS_K"): "adaptacao: a origem lê PAR['SIS_K'] da config; a cópia fixa 0,02 (valor da config no commit de origem)",
}


def chave(n: ast.AST) -> str | None:
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
        return n.name
    if isinstance(n, ast.Assign) and len(n.targets) == 1:
        return ast.unparse(n.targets[0]).strip("()")
    return None


def tipo(n: ast.AST) -> str:
    return {"FunctionDef": "funcao", "ClassDef": "classe"}.get(type(n).__name__, "constante")


def h(n: ast.AST) -> str:
    return hashlib.sha256(ast.dump(n).encode("utf-8")).hexdigest()


def nos(texto: str) -> dict[str, ast.AST]:
    return {k: n for n in ast.parse(texto).body if (k := chave(n))}


def hashes_copia(modulo: str) -> dict[str, tuple[str, str]]:
    return {k: (tipo(n), h(n)) for k, n in nos((PKG / modulo).read_text(encoding="utf-8")).items()}


def main(irmao: Path) -> None:
    linhas = []
    for modulo, origens in ORIGENS.items():
        copia = nos((PKG / modulo).read_text(encoding="utf-8"))
        origem: dict[str, tuple[str, ast.AST, str]] = {}
        for rel in origens:
            texto = (irmao / rel).read_text(encoding="utf-8").replace("\r\n", "\n")
            textos = {k: n for k, n in nos(texto).items()}
            for k, n in textos.items():
                origem.setdefault(k, (rel, n, texto))
        for k, nc in copia.items():
            if k not in origem:
                continue          # constante nova da cópia (ROOT, PAI, RHO_*, SIS_K)
            rel, no, texto = origem[k]
            bruto = h(no)
            norm = bruto
            if isinstance(no, ast.FunctionDef):
                trecho = ast.get_source_segment(texto, no)
                novo = trecho
                for a, b in TROCAS.items():
                    novo = novo.replace(a, b)
                if novo != trecho:
                    norm = h(ast.parse(novo).body[0])
            linhas.append(dict(modulo_copia=modulo, nome=k, tipo=tipo(nc), arquivo_origem=rel,
                               hash_origem_bruto=bruto, hash_origem=norm, hash_copia=h(nc),
                               igual="sim" if norm == h(nc) else ADAPTACOES.get((modulo, k), "NAO")))
    with open(REPO / "tests" / "hashes_ast_origem.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    print(f"{len(linhas)} itens; diferentes: {sum(l['igual'] != 'sim' for l in linhas)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
