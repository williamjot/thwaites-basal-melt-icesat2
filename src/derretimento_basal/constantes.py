"""Constantes físicas e de referência usadas em mais de uma etapa.

K é o mesmo de nucleo_lagrangiano.K (mesmas densidades, mesma fórmula, mesmo número).
Exceção: a caixa de fluxo copiada do irmão (caixa_aterramento) usa rho_w = 1027 kg m-3
e mantém esse valor no próprio módulo.
"""
from __future__ import annotations

RHO_I = 917.0                 # densidade do gelo, kg m-3
RHO_W = 1028.0                # densidade da água do mar, kg m-3
K = RHO_W / (RHO_W - RHO_I)   # bordo livre -> espessura sob equilíbrio hidrostático (9,261)
MDT = -1.65                   # topografia dinâmica média do oceano, m (fb = h - geoide - MDT)
