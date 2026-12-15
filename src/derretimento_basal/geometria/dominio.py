"""Caixa da língua da Thwaites e grade de células usadas por todas as etapas.

Antes da reorganização cada etapa declarava a mesma caixa (L02, L03, L06a) ou a lia de outra
etapa (L2.BOX, L5.CEL). Os valores são os mesmos.
"""
from __future__ import annotations

BOX = (-1625e3, -1495e3, -530e3, -435e3)   # xmin, xmax, ymin, ymax (EPSG:3031, m)
CEL = 1000.0                               # lado das células da máscara e do ajuste, m
