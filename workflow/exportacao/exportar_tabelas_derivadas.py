"""L90 - Exporta as tabelas e os dados de figura que são derivados de outros arquivos.

Etapa de exportação, fora do pré-registro (o identificador L90 só a distingue das etapas L02…L13).
Cada arquivo abaixo era versionado sem script gravador (inventário I2a, seção 3); aqui cada um
passa a ter um gravador, sem mudar o resultado:

  results/figure_data/L8_curva.csv, L8_caixa.csv   cópia exata de results/tables/ (lida pela figura R)
  results/figure_data/l11_faixas.csv               subconjunto de results/tables/L11_faixas.csv
                                                   (div == "p"; correcao em {com, sem}; sem p3c e p12)
  results/figure_data/l8_celulas.csv               <lingua_data>/interim/L8_celulas_total_com_g-1.csv,
                                                   regiao == "lingua" e d >= -2 km (colunas d, m_p)
  results/figure_data/lingua_celulas.csv           <lingua_data>/interim/L5_celulas_total_lingua.csv
  results/tables/L5_faixas_total_lingua.csv        faixas de distância das mesmas células (sig_est = mediana)
  results/tables/L5_faixas_lingua_sensibilidade.csv  idem, versões total (com correção) e semcorr
  results/tables/L5b_periodos_lingua.csv           células de L5_celulas_p1/p2.csv que estão no
                                                   conjunto de L5_celulas_total_lingua.csv

NÃO exportados aqui, por não haver como reconstruí-los (relatório da tarefa E3): lingua_gl2019,
lingua_coerente_2019, lingua_fracao_coerente, L10_linha_composta, L13_T1_area.

Entradas: results/tables/ e <lingua_data>/interim/ (caches das etapas L05 e L08; nenhum
reprocessamento). Saídas: as acima. Critério: o arquivo regravado fica idêntico, byte a byte, ao
versionado. Dois limiares foram fixados para reproduzir o arquivo existente e não vêm de decisão
científica: d >= -2 km em l8_celulas (qualquer limiar entre -5,98 e -1,98 km dá o mesmo arquivo; a
figura filtra d >= 0 depois) e a ordem das colunas.

Run (from the repository root):
    python workflow/exportacao/exportar_tabelas_derivadas.py
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402

TAB, FD, INT = paths.TABLES, paths.FIGDATA, paths.INTERIM

# faixas de distância à linha de aterramento (km, + a jusante); ">= 20" vai até o fim
FAIXAS = {"<0": (-1e9, 0), "0–5 km": (0, 5), "5–10 km": (5, 10), "10–20 km": (10, 20), "≥20 km": (20, 1e9)}
TODA = ("língua toda", (-1e9, 1e9))


def copiar_para_figure_data() -> None:
    for nome in ("L8_curva.csv", "L8_caixa.csv"):
        shutil.copyfile(TAB / nome, FD / nome)


def exportar_l11_faixas() -> None:
    F = pd.read_csv(TAB / "L11_faixas.csv")
    q = F[(F["div"] == "p") & F.correcao.isin(["com", "sem"]) & ~F.periodo.isin(["p3c", "p12"])]
    q.to_csv(FD / "l11_faixas.csv", index=False, lineterminator="\n")


def exportar_l8_celulas() -> None:
    C = pd.read_csv(INT / "L8_celulas_total_com_g-1.csv")
    q = C[(C.regiao == "lingua") & (C.d >= -2)][["d", "m_p"]]
    q.to_csv(FD / "l8_celulas.csv", index=False, lineterminator="\n")


def exportar_lingua_celulas() -> pd.DataFrame:
    L = pd.read_csv(INT / "L5_celulas_total_lingua.csv")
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
        C = pd.read_csv(INT / f"L5_celulas_{per}.csv")
        C = C[[k in chave for k in zip(C.x19, C.y19)]]
        for nome, (a, b) in list(FAIXAS.items())[1:]:
            r, _, _ = faixa(C, a, b)
            linhas.append(dict(periodo=per, faixa=nome, n=r["n"], m_media=r["m_media"], m_med=r["m_med"],
                               n_met=r["n_met"], m_par=r["m_par"], m_impar=r["m_impar"]))
    pd.DataFrame(linhas).to_csv(TAB / "L5b_periodos_lingua.csv", index=False, lineterminator="\n")


def main() -> int:
    copiar_para_figure_data()
    exportar_l11_faixas()
    exportar_l8_celulas()
    L = exportar_lingua_celulas()
    tabela_completa(L).to_csv(TAB / "L5_faixas_total_lingua.csv", index=False, lineterminator="\n")
    S = pd.concat([tabela_sensibilidade("total", L),
                   tabela_sensibilidade("semcorr", pd.read_csv(INT / "L5_celulas_semcorr_lingua.csv"))])
    S.to_csv(TAB / "L5_faixas_lingua_sensibilidade.csv", index=False, lineterminator="\n")
    exportar_periodos(L)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
