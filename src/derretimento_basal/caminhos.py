"""Caminhos do projeto, definidos num só lugar.

ROOT é a raiz do repositório. Os dados de entrada e os produtos intermediários ficam fora dele,
em três pastas lidas de config/caminhos.yaml (copie config/caminhos.example.yaml e edite):

    lingua_data     dados desta cadeia (DATA; intermediários em DATA/interim)
    project_dir     repositório irmão thwaites-dynamic-thinning (PROJECT; grades auxiliares, ATL06)
    workspace_dir   dados compartilhados (WORKSPACE; BedMachine, radar, marés, linhas InSAR)

As variáveis de ambiente LINGUA_DATA, PROJECT_DIR e WORKSPACE_DIR têm precedência sobre o arquivo.
Um config/paths.yaml antigo (nome anterior à reorganização) ainda é lido se caminhos.yaml não existir.

O pacote precisa estar instalado em modo editável (pip install -e .) para que ROOT aponte para
o repositório e não para o site-packages.
"""
from __future__ import annotations

import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT                           # nome usado pelos módulos copiados do irmão (massa_entrada_saida.SIS_K)
CONFIG = ROOT / "config"


def _locais() -> dict:
    for nome in ("caminhos.yaml", "paths.yaml", "caminhos.example.yaml"):
        f = CONFIG / nome
        if f.exists():
            with open(f, encoding="utf-8") as fh:
                return yaml.safe_load(fh) or {}
    return {}


_LOCAIS = _locais()


def _pasta(chave: str) -> Path:
    valor = os.environ.get(chave.upper()) or _LOCAIS.get(chave)
    if not valor:
        raise KeyError(f"defina '{chave}' em config/caminhos.yaml ou a variável de ambiente {chave.upper()}")
    return Path(valor).expanduser()


# Entradas externas
DATA = _pasta("lingua_data")          # extratos do ICESat-2 e intermediários desta cadeia
INTERIM = DATA / "interim"            # produtos intermediários (parquet, npz, caches das etapas)
PROJECT = _pasta("project_dir")       # repositório irmão (grades auxiliares, base ATL06)
WORKSPACE = _pasta("workspace_dir")   # dados compartilhados (BedMachine, ATL15, oceano, Sentinel-1)

# Saídas deste repositório
OUTT = ROOT / "outputs" / "tables"    # tabelas de resultado (versionadas)
OUTF = ROOT / "outputs" / "figures"   # figuras (PDF)
OUTD = OUTF / "dados"                 # CSV lidos pelas figuras R
LOGS = ROOT / "logs"
DOCS = ROOT / "docs"
RECURSOS = ROOT / "recursos"          # arquivos pequenos copiados do irmão (origem em recursos/ORIGEM.md)

for _d in (OUTT, OUTF, OUTD):
    _d.mkdir(parents=True, exist_ok=True)
