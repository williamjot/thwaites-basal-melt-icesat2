"""Caixa da língua da Thwaites e grade de células usadas por todas as etapas.

Todas as etapas leem a caixa e a célula daqui.
"""
from __future__ import annotations

BOX = (-1625e3, -1495e3, -530e3, -435e3)   # xmin, xmax, ymin, ymax (EPSG:3031, m)
CEL = 1000.0                               # lado das células da máscara e do ajuste, m
