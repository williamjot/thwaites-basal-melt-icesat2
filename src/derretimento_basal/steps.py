"""Importa uma etapa do workflow a partir de outra pelo identificador (ex.: ``load_step("L5")``).

O caminho de cada etapa vem do dicionário explícito `mapa_etapas.ETAPAS` (identificador ->
arquivo), não mais do prefixo do nome do arquivo. Os identificadores aceitam a forma curta
("L5", "L5c") e a canônica ("L05", "L05c"). Cada etapa é executada uma vez por processo e fica
em cache. Importar uma etapa não executa o `main` dela.
"""
from __future__ import annotations

import importlib.util
import re
import sys
from functools import lru_cache
from pathlib import Path
from types import ModuleType

from . import paths
from .mapa_etapas import ETAPAS


def _exec(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def id_canonico(step_id: str) -> str:
    m = re.fullmatch(r"L(\d+)([a-z]?)", step_id)
    if not m:
        raise ValueError(f"o identificador deve ser como 'L7' ou 'L14b', recebi {step_id!r}")
    return f"L{int(m.group(1)):02d}{m.group(2)}"


def step_path(step_id: str) -> Path:
    canonico = id_canonico(step_id)
    if canonico not in ETAPAS:
        raise FileNotFoundError(f"{canonico} não está em mapa_etapas.ETAPAS")
    caminho = paths.REPO / ETAPAS[canonico]
    if not caminho.is_file():
        raise FileNotFoundError(f"{canonico}: {caminho} não existe")
    return caminho


@lru_cache(maxsize=None)
def load_step(step_id: str) -> ModuleType:
    name = f"step_{step_id}"
    if name in sys.modules:  # já carregada, possivelmente pelo carregador de outro repositório
        return sys.modules[name]
    return _exec(name, step_path(step_id))
