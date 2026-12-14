"""L03 - Error of the hydrostatic thickness on the tongue against MCoRDS radar, 2009-2018.

Per radar point (100-m along-flight mean): H_hydro = K (s - geoid - MDT - tide - FAC);
dH = H_hydro - H_radar. s from the flight's own elevation and surface range (WGS84);
geoid = ATL06 geoid_h (EIGEN-6C4) by IDW; MDT = -1.65 m; tide CATS2008-v2023 (pyTMD,
no DAC); FAC = IMAU 2019 mean. d = signed distance to the InSAR line of the nearest year.
Calibration on flights <= 2014, validation on 2016-2018; independent unit = flight.

Outputs: <lingua_data>/interim/L3_pontos.parquet; results/tables/L3_curva.csv, L3_validacao.csv
Criteria: docs/preregistration.md, L3

Run (from the repository root):
    python workflow/erro_hidrostatico/avaliar_erro_hidrostatico.py [--mare]   (--mare rebuilds the tide cache)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402
from derretimento_basal import metodo_meng2025  # noqa: E402

MCORDS = paths.WORKSPACE / "data" / "validation" / "mcords"
GL = paths.WORKSPACE / "data" / "grounding" / "processed" / "InSAR_GL_ASE_v02.1.gpkg"
TIDE_DIR = paths.WORKSPACE / "data" / "tide_models"
INT = paths.INTERIM
TAB = paths.TABLES
meng = metodo_meng2025   # reprodução direta de Meng et al. (2025); ver o cabeçalho do módulo
meng.configurar("twgt")

K, MDT = meng.K, -1.65
BOX = (-1625e3, -1495e3, -530e3, -435e3)
PASSO = 100.0
BINS = np.arange(-5.0, 30.01, 1.0)          # km


def ler_radar() -> pd.DataFrame:
    import pyproj
    tr = pyproj.Transformer.from_crs(4326, 3031, always_xy=True)
    partes = []
    for f in sorted(MCORDS.glob("IRMCR2_*.csv")):
        d = pd.read_csv(f).rename(columns={"UTCTIMESOD": "TIME"})
        d = d[(d.THICK > 0) & (d.SURFACE > -9000)]
        if d.empty:
            continue
        d["x"], d["y"] = tr.transform(d.LON.values, d.LAT.values)
        d = d[(d.x >= BOX[0]) & (d.x < BOX[1]) & (d.y >= BOX[2]) & (d.y < BOX[3])]
        if d.empty:
            continue
        voo = f.stem.split("_", 1)[1]
        data = pd.Timestamp(voo[:8])
        d["voo"] = voo
        d["s_elev"] = d.ELEVATION - d.SURFACE        # SURFACE e BOTTOM são distâncias a partir do avião
        d["ano"] = data.year
        d["seg"] = (data - pd.Timestamp("2018-01-01")).total_seconds() + d.TIME
        # média em 100 m ao longo do voo
        dd = np.r_[0.0, np.cumsum(np.hypot(np.diff(d.x.values), np.diff(d.y.values)))]
        d["k"] = (dd // PASSO).astype(int)
        partes.append(d.groupby(["voo", "k"]).agg(x=("x", "mean"), y=("y", "mean"), seg=("seg", "mean"),
                                                  ano=("ano", "first"), s=("s_elev", "mean"),
                                                  H_radar=("THICK", "mean"), q=("QUALITY", "max"),
                                                  n=("THICK", "size")).reset_index())
    R = pd.concat(partes, ignore_index=True)
    print(f"radar: {len(R)} pontos de 100 m em {R.voo.nunique()} voos ({sorted(R.ano.unique())})", flush=True)
    return R


def mare(R: pd.DataFrame) -> np.ndarray:
    f = INT / "L3_mare.parquet"
    if f.is_file():
        T = pd.read_parquet(f)
        if len(T) == len(R):
            return T.T_cats.to_numpy()
    import pyTMD.compute as c
    T = c.tide_elevations(R.x.to_numpy(), R.y.to_numpy(), R.seg.to_numpy(), directory=str(TIDE_DIR),
                          model="CATS2008-v2023", crs=3031, epoch=(2018, 1, 1, 0, 0, 0),
                          type="drift", standard="UTC", extrapolate=True, cutoff=np.inf)
    T = np.ma.filled(T, np.nan)
    pd.DataFrame(dict(T_cats=T)).to_parquet(f, index=False)
    return T


def geoide(R: pd.DataFrame) -> np.ndarray:
    from scipy.spatial import cKDTree
    P = pd.read_parquet(paths.PROJECT / "data" / "interim" / "meng_twgt" / "pontos.parquet", columns=["x", "y", "geoid_h"])
    P = P.iloc[::50]
    d, i = cKDTree(np.c_[P.x, P.y]).query(np.c_[R.x, R.y], k=8)
    w = 1.0 / np.maximum(d, 1.0) ** 2
    return (P.geoid_h.values[i] * w).sum(1) / w.sum(1)


def distancia_gl(R: pd.DataFrame) -> np.ndarray:
    import geopandas as gpd
    import shapely
    from scipy.interpolate import RegularGridInterpolator
    gl = gpd.read_file(GL).to_crs(3031)
    gl["ano"] = pd.to_datetime(gl.Date_1).dt.year
    gl = gl[gl.intersects(shapely.box(BOX[0] - 20e3, BOX[2] - 20e3, BOX[1] + 20e3, BOX[3] + 20e3))]
    X, Y, VX, VY, _ = meng._vel_campos()
    ivx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)
    ivy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)
    out = np.full(len(R), np.nan)
    anos_gl = np.array(sorted(gl.ano.unique()))
    for a in sorted(R.ano.unique()):
        ag = anos_gl[np.argmin(np.abs(anos_gl - a))]
        linha = gl[gl.ano == ag].geometry.union_all()
        m = (R.ano == a).to_numpy()
        pts = shapely.points(R.x.values[m], R.y.values[m])
        dist = shapely.distance(pts, linha)
        q = shapely.shortest_line(pts, linha)
        c = shapely.get_coordinates(q).reshape(-1, 2, 2)
        vec = c[:, 0] - c[:, 1]                                   # da linha ao ponto
        vx, vy = ivx(np.c_[R.y.values[m], R.x.values[m]]), ivy(np.c_[R.y.values[m], R.x.values[m]])
        sinal = np.sign(vec[:, 0] * vx + vec[:, 1] * vy)
        out[m] = sinal * dist / 1e3
        print(f"  {a}: linha InSAR de {ag}", flush=True)
    return out


def curva(D: pd.DataFrame) -> pd.Series:
    """Mediana entre voos da mediana por voo em cada faixa de 1 km."""
    D = D.assign(b=pd.cut(D.d, BINS, labels=(BINS[:-1] + 0.5)))
    porvoo = D.groupby(["b", "voo"], observed=True).dH.median().reset_index()
    return porvoo.groupby("b", observed=True).dH.agg(["median", "size"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mare", action="store_true")
    a = ap.parse_args()
    INT.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)
    R = ler_radar()
    if a.mare and (INT / "L3_mare.parquet").is_file():
        (INT / "L3_mare.parquet").unlink()
    R["T"] = mare(R)
    R["geoide"] = geoide(R)
    t_s, smb, t_f, fac, _ = meng.smb_e_firn(R.x.values, R.y.values)
    R["fac"] = fac[(t_f >= 2019.0) & (t_f < 2020.0)].mean(0)
    R["d"] = distancia_gl(R)
    m = __import__("xarray").open_dataset(meng.OUT / "mascara.nc")
    R["v"] = m.v.interp(x=("p", R.x.values), y=("p", R.y.values), method="nearest").values
    R["teis"] = m.teis.astype("int8").interp(x=("p", R.x.values), y=("p", R.y.values), method="nearest").values.astype(bool)
    R["fb"] = R.s - R.geoide - MDT - R["T"]
    R["H_hidro"] = K * (R.fb - R.fac)
    R["dH"] = R.H_hidro - R.H_radar
    R.to_parquet(INT / "L3_pontos.parquet", index=False)

    D = R[np.isfinite(R.dH) & np.isfinite(R.d) & (R.H_radar >= 100) & ~R.teis & (R.v >= 1000)]
    cal, val = D[D.ano <= 2014], D[D.ano >= 2016]
    c = curva(cal)
    c.to_csv(TAB / "L3_curva.csv")
    corr = np.interp(val.d, c.index.astype(float), c["median"].values)
    val = val.assign(err0=val.dH.abs(), err1=(val.dH - corr).abs())
    linhas = []
    for nome, (a0, a1) in {"0–5 km": (0, 5), "5–10 km": (5, 10), "10–20 km": (10, 20), "20–30 km": (20, 30)}.items():
        q = val[(val.d >= a0) & (val.d < a1)]
        pv = q.groupby("voo")[["err0", "err1", "dH"]].median()
        linhas.append(dict(faixa=nome, n_voos=len(pv), n_pontos=len(q),
                           erro_sem_corr=pv.err0.median(), erro_com_corr=pv.err1.median(),
                           reducao=1 - pv.err1.median() / pv.err0.median() if len(pv) else np.nan,
                           dH_mediano=pv.dH.median()))
    V = pd.DataFrame(linhas)
    V["passa"] = V.reducao >= 0.30
    V.to_csv(TAB / "L3_validacao.csv", index=False)
    pd.set_option("display.width", 200)
    print("calibração: voos", cal.voo.nunique(), "| validação: voos", val.voo.nunique())
    print(c.round(1).to_string())
    print(V.round(2).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
