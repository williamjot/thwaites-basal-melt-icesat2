"""Gera o site de redirecionamento deste repositório para o portal thwaites-notebooks.

Os cadernos, o código e o mapa das etapas deste repositório são publicados no portal
https://williamjot.github.io/thwaites-notebooks/derretimento_basal/, que os lê daqui a cada build
(decisão D57). O antigo site próprio (Sphinx em docs/source/) deixou de existir; para que os links
antigos continuem valendo, cada página dele vira uma página que redireciona para a página
equivalente do portal. A lista de páginas sai de notebooks/, como saía no site antigo:

    index.html, cadernos.html, estudo.html, solucoes.html, mapa_etapas.html
    cadernos/<00–07>.html, estudo/<caderno>.html, solucoes/<caderno>.html
    404.html (qualquer outro endereço vai para a página da seção)

Entradas: notebooks/0*.ipynb, notebooks/estudo/*.ipynb, notebooks/estudo/solucoes/*.ipynb.
Saída: uma pasta de HTML estático (padrão docs/build/html, no .gitignore), publicada pelo workflow
.github/workflows/docs.yml.

Uso (da raiz do repositório):
    python docs/redirecionar_site.py [pasta_de_saida]
"""
from __future__ import annotations

import html
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PORTAL = "https://williamjot.github.io/thwaites-notebooks/derretimento_basal/"

MODELO = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Página movida: derretimento basal da Thwaites</title>
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex">
<script>location.replace({url_js} + location.hash);</script>
</head>
<body>
<p>Os cadernos do <code>thwaites-basal-melt-icesat2</code> agora estão no portal
<a href="{portal}">Thwaites — Cadernos ICESat-2</a>.</p>
<p>Esta página está em <a href="{url}">{url}</a>.</p>
</body>
</html>
"""


def mapa(raiz: Path = RAIZ) -> dict[str, str]:
    """Página antiga (relativa à raiz do site) -> página nova (relativa à seção do portal)."""
    nb = raiz / "notebooks"
    m = {
        "index.html": "index.html",
        "cadernos.html": "cadernos/README.html",
        "estudo.html": "cadernos/estudo/README.html",
        "solucoes.html": "cadernos/estudo/README.html",
        "mapa_etapas.html": "mapa_etapas.html",
    }
    for p in sorted(nb.glob("0*.ipynb")):
        m[f"cadernos/{p.stem}.html"] = f"cadernos/{p.stem}.html"
    for p in sorted((nb / "estudo").glob("*.ipynb")):
        m[f"estudo/{p.stem}.html"] = f"cadernos/estudo/{p.stem}.html"
    for p in sorted((nb / "estudo" / "solucoes").glob("*.ipynb")):
        m[f"solucoes/{p.stem}.html"] = f"cadernos/estudo/solucoes/{p.stem}.html"
    return m


def pagina(url: str) -> str:
    return MODELO.format(url=html.escape(url, quote=True), url_js=repr(url), portal=PORTAL)


def main(saida: Path) -> None:
    if saida.exists():
        shutil.rmtree(saida)
    for antiga, nova in mapa().items():
        alvo = saida / antiga
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(pagina(PORTAL + nova), encoding="utf-8")
    (saida / "404.html").write_text(pagina(PORTAL + "index.html"), encoding="utf-8")
    (saida / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{len(mapa()) + 1} páginas de redirecionamento em {saida}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "docs" / "build" / "html")
