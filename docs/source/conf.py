"""Configuração Sphinx + MyST-NB para os cadernos do derretimento basal da Geleira Thwaites.

Mesmo estilo do site thwaites-notebooks (sphinx + sphinx_rtd_theme + myst_nb + sphinx_design +
sphinx_copybutton). Os cadernos NÃO são executados: dependem de dados locais, e as saídas já
gravadas nos .ipynb vão como estão.

Os originais ficam em ``notebooks/`` e em ``docs/MAPA_ETAPAS.md``. No início do build eles são
copiados para ``docs/source/`` (pastas ``cadernos/``, ``estudo/``, ``solucoes/`` e o arquivo
``mapa_etapas.md``, todos no .gitignore). A cópia nunca altera os originais.
"""
from __future__ import annotations

import shutil
from pathlib import Path

_AQUI = Path(__file__).resolve().parent
_RAIZ = _AQUI.parents[1]


def _copiar_fontes() -> None:
    """Copia cadernos e mapa de etapas para docs/source (somente leitura nos originais)."""
    cadernos = _AQUI / "cadernos"
    estudo = _AQUI / "estudo"
    solucoes = _AQUI / "solucoes"
    for pasta in (cadernos, estudo, solucoes):
        shutil.rmtree(pasta, ignore_errors=True)
        pasta.mkdir(parents=True)
    for nb in sorted((_RAIZ / "notebooks").glob("0*.ipynb")):
        shutil.copy2(nb, cadernos / nb.name)
    for nb in sorted((_RAIZ / "notebooks" / "estudo").glob("*.ipynb")):
        shutil.copy2(nb, estudo / nb.name)
    for nb in sorted((_RAIZ / "notebooks" / "estudo" / "solucoes").glob("*.ipynb")):
        shutil.copy2(nb, solucoes / nb.name)
    shutil.copy2(_RAIZ / "docs" / "MAPA_ETAPAS.md", _AQUI / "mapa_etapas.md")


_copiar_fontes()

# -- Informações do projeto --------------------------------------------------
project = "Derretimento basal da Thwaites — Cadernos ICESat-2"
copyright = "2026, William Jota — Instituto de Geociências, Universidade de Brasília"
author = "William Jota"
release = "2026.1"
language = "pt_BR"

# -- Extensões ---------------------------------------------------------------
extensions = [
    "myst_nb",
    "sphinx_rtd_theme",
    "sphinx_design",
    "sphinx_copybutton",
    "sphinx.ext.mathjax",
]

# -- MyST / MyST-NB (Markdown + Jupyter Notebooks) ---------------------------
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "myst-nb",
    ".ipynb": "myst-nb",
}

myst_enable_extensions = [
    "amsmath",
    "colon_fence",
    "deflist",
    "dollarmath",
    "fieldlist",
    "html_admonition",
    "html_image",
    "substitution",
    "tasklist",
]

# Não reexecuta os cadernos: usa as saídas já gravadas em cada .ipynb.
nb_execution_mode = "off"
nb_merge_streams = True

# -- Botão de copiar em blocos de código -------------------------------------
copybutton_prompt_text = r">>> |\.\.\. |\$ |In \[\d*\]: | {2,5}\.\.\.: | {5,8}: "
copybutton_prompt_is_regexp = True

# -- Caminhos e exclusões ----------------------------------------------------
templates_path = []
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "**.ipynb_checkpoints"]

# -- Tema HTML (Read the Docs) -----------------------------------------------
html_theme = "sphinx_rtd_theme"
html_title = "Derretimento basal da Thwaites — Cadernos ICESat-2"
html_static_path = ["_static"]

html_theme_options = {
    "logo_only": False,
    "prev_next_buttons_location": "bottom",
    "style_external_links": True,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "navigation_depth": 3,
    "includehidden": True,
    "titles_only": False,
    "style_nav_header_background": "#1b4965",
}

# -- MathJax (equações LaTeX) ------------------------------------------------
mathjax3_config = {
    "tex": {
        "inlineMath": [["$", "$"], ["\\(", "\\)"]],
        "displayMath": [["$$", "$$"], ["\\[", "\\]"]],
    }
}
