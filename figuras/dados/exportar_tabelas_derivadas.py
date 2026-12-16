"""Exporta as tabelas e os dados de figura derivados de outros arquivos.

Etapa de exportação.
Cada arquivo abaixo era versionado sem script gravador (inventário I2a, seção 3); aqui cada um
passa a ter um gravador, sem mudar o resultado:

  outputs/figures/dados/metodos_alternativos_curva.csv, metodos_alternativos_caixa.csv   cópia exata de outputs/tables/ (lida pela figura R)
  outputs/figures/dados/derretimento_periodo_faixas.csv               subconjunto de outputs/tables/derretimento_periodo_faixas.csv
                                                   (div == "p"; correcao em {com, sem}; sem p3c e p12)
  outputs/figures/dados/metodos_alternativos_celulas.csv               <lingua_data>/interim/metodos_alternativos_celulas_total_com_g-1.csv,
                                                   regiao == "lingua" e d >= -2 km (colunas d, m_p)
  outputs/figures/dados/lingua_celulas.csv           <lingua_data>/interim/derretimento_celulas_total_lingua.csv
  outputs/tables/derretimento_faixas_total_lingua.csv        faixas de distância das mesmas células (sig_est = mediana)
  outputs/tables/derretimento_faixas_lingua_sensibilidade.csv  idem, versões total (com correção) e semcorr
  outputs/tables/derretimento_periodos_lingua.csv           células de derretimento_celulas_p1/p2.csv que estão no
                                                   conjunto de derretimento_celulas_total_lingua.csv

NÃO exportados aqui, por não haver como reconstruí-los : lingua_gl2019,
lingua_coerente_2019, lingua_fracao_coerente, base_espessura_linha_composta, caixa_fluxo_area.

Entradas: outputs/tables/ e <lingua_data>/interim/ (caches do derretimento da língua e dos métodos alternativos; nenhum
reprocessamento). Saídas: as acima. Critério: o arquivo regravado fica idêntico, byte a byte, ao
versionado. Dois limiares foram fixados para reproduzir o arquivo existente e não vêm de decisão
científica: d >= -2 km em l8_celulas (qualquer limiar entre -5,98 e -1,98 km dá o mesmo arquivo; a
figura filtra d >= 0 depois) e a ordem das colunas.

Uso (da raiz do repositório):
    python figuras/dados/exportar_tabelas_derivadas.py
"""
from __future__ import annotations

import shutil

import numpy as np
import pandas as pd

from derretimento_basal import caminhos

TAB, FD, INT = caminhos.OUTT, caminhos.OUTD, caminhos.INTERIM

# faixas de distância à linha de aterramento (km, + a jusante); ">= 20" vai até o fim
FAIXAS = {"<0": (-1e9, 0), "0–5 km": (0, 5), "5–10 km": (5, 10), "10–20 km": (10, 20), "≥20 km": (20, 1e9)}
TODA = ("língua toda", (-1e9, 1e9))


def copiar_para_figure_data() -> None:
    for nome in ("metodos_alternativos_curva.csv", "metodos_alternativos_caixa.csv"):
        shutil.copyfile(TAB / nome, FD / nome)


def exportar_periodo_faixas() -> None:
    F = pd.read_csv(TAB / "derretimento_periodo_faixas.csv")
    q = F[(F["div"] == "p") & F.correcao.isin(["com", "sem"]) & ~F.periodo.isin(["p3c", "p12"])]
    q.to_csv(FD / "derretimento_periodo_faixas.csv", index=False, lineterminator="\n")


def exportar_alternativos_celulas() -> None:
    C = pd.read_csv(INT / "metodos_alternativos_celulas_total_com_g-1.csv")
    q = C[(C.regiao == "lingua") & (C.d >= -2)][["d", "m_p"]]
    q.to_csv(FD / "metodos_alternativos_celulas.csv", index=False, lineterminator="\n")


def exportar_lingua_celulas() -> pd.DataFrame:
    L = pd.read_csv(INT / "derretimento_celulas_total_lingua.csv")
    O = pd.DataFrame({"x_km": L.x19 / 1e3, "y_km": L.y19 / 1e3, "m": L.m, "DHDt": L.DHDt, "Hdivv": L.Hdivv,
                      "Hbar": L.Hbar, "d": L.d, "m_par": L.m_par, "m_impar": L.m_impar}).round(3)
    O.to_csv(FD / "lingua_celulas.csv", index=False, lineterminator="\n")
    return L


def faixa(C: pd.DataFrame, a: float, b: float) -> dict:
    q = C[(C.d >= a) & (C.d < b)]
    v = q.dropna(subset=["m_par", "m_impar"])
    return dict(n=len(q), m_media=q.m.mean(), m_med=q.m.median(), mDHDt=-q.DHDt.mean(), mHdivv=-q.Hdivv.mean(),
                Hbar=q.Hbar.median(), n_met=len(v),
                m_par=v.m_par.mean() if len(v) else np.nan, m_impar=v.m_impar.mean() if len(v) else np.nan), q, v


def tabela_completa(C: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for nome, (a, b) in FAIXAS.items():
        r, q, v = faixa(C, a, b)
        r["p25"], r["p75"] = q.m.quantile(0.25), q.m.quantile(0.75)
        r["sig_H"] = q.sig_H.mean()
        r["sig_est"] = q.sig_est.median()
        r["sig_met"] = abs(r["m_par"] - r["m_impar"]) / np.sqrt(2) if len(v) else np.nan
        linhas.append(dict(faixa=nome, **r))
    F = pd.DataFrame(linhas)
    F["fragil"] = (F.mDHDt * F.mHdivv < 0) & (F.mDHDt.abs() > 20) & (F.mHdivv.abs() > 20)
    return F[["faixa", "n", "m_media", "m_med", "p25", "p75", "mDHDt", "mHdivv", "Hbar", "n_met", "m_par",
              "m_impar", "sig_H", "sig_est", "sig_met", "fragil"]]


def tabela_sensibilidade(versao: str, C: pd.DataFrame) -> pd.DataFrame:
    linhas = [dict(versao=versao, faixa=nome, **faixa(C, a, b)[0]) for nome, (a, b) in [*FAIXAS.items(), TODA]]
    F = pd.DataFrame(linhas)
    F["n_met"] = F.n_met.astype(float)
    F.loc[F.faixa == TODA[0], ["n_met", "m_par", "m_impar"]] = np.nan   # a linha "língua toda" não leva as metades RGT
    return F


def exportar_periodos(L: pd.DataFrame) -> None:
    chave = set(zip(L.x19, L.y19))
    linhas = []
    for per in ("p1", "p2"):
        C = pd.read_csv(INT / f"derretimento_celulas_{per}.csv")
        C = C[[k in chave for k in zip(C.x19, C.y19)]]
        for nome, (a, b) in list(FAIXAS.items())[1:]:
            r, _, _ = faixa(C, a, b)
            linhas.append(dict(periodo=per, faixa=nome, n=r["n"], m_media=r["m_media"], m_med=r["m_med"],
                               n_met=r["n_met"], m_par=r["m_par"], m_impar=r["m_impar"]))
    pd.DataFrame(linhas).to_csv(TAB / "derretimento_periodos_lingua.csv", index=False, lineterminator="\n")


def main() -> int:
    copiar_para_figure_data()
    exportar_periodo_faixas()
    exportar_alternativos_celulas()
    L = exportar_lingua_celulas()
    tabela_completa(L).to_csv(TAB / "derretimento_faixas_total_lingua.csv", index=False, lineterminator="\n")
    S = pd.concat([tabela_sensibilidade("total", L),
                   tabela_sensibilidade("semcorr", pd.read_csv(INT / "derretimento_celulas_semcorr_lingua.csv"))])
    S.to_csv(TAB / "derretimento_faixas_lingua_sensibilidade.csv", index=False, lineterminator="\n")
    exportar_periodos(L)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
