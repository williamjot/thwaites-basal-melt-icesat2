"""L06a - ATL06 r007 base table for the tongue box, 2018-2026, with roughness variables.

Reads the extracted ATL06 granules of the companion project (no download). Freeboard
fb = h_li - tide_ocean - dac - geoid_h - MDT (MDT = -1.65 m). Fill values set to NaN;
quality 0 and 1 kept and flagged.

Inputs:  <project>/data/atl06_plataforma/granulos/*/ATL06_*.parquet
Outputs: <lingua_data>/interim/L6a_atl06.parquet
Criteria: docs/preregistration.md, phase 2

Run (from the repository root):
    python workflow/preparo/montar_base_atl06.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402

STORE = paths.PROJECT / "data" / "atl06_plataforma" / "granulos"
BOX = (-1625e3, -1495e3, -530e3, -435e3)
MDT = -1.65
COLS = ["rgt", "cycle", "beam", "forte", "x", "y", "delta_time", "h_li", "quality", "x_atc", "segment_id",
        "h_rms_misfit", "h_robust_sprd", "n_fit_photons", "w_surface_window", "tide_ocean", "dac", "geoid_h",
        "cloud_flg_asr", "cloud_flg_atm"]


def main() -> int:
    partes = []
    fs = sorted(STORE.rglob("ATL06_*.parquet"))
    for k, f in enumerate(fs):
        d = pd.read_parquet(f, columns=COLS)
        d = d[(d.x >= BOX[0]) & (d.x < BOX[1]) & (d.y >= BOX[2]) & (d.y < BOX[3])]
        if d.empty:
            continue
        for c, lim in (("h_li", 1e4), ("tide_ocean", 50), ("dac", 5), ("geoid_h", 200),
                       ("h_rms_misfit", 1e3), ("h_robust_sprd", 1e3), ("w_surface_window", 1e3)):
            d.loc[~(d[c].abs() < lim), c] = np.nan
        d = d[d.h_li.notna() & d.quality.isin([0, 1])]
        if d.empty:
            continue
        d["t"] = 2018.0 + d.delta_time / (365.25 * 86400.0)
        d["fb"] = (d.h_li - d.tide_ocean - d.dac - d.geoid_h - MDT).astype("float32")
        d["granulo"] = f.stem
        partes.append(d.drop(columns=["delta_time"]))
        if k % 200 == 0:
            print(f"  {k}/{len(fs)}", flush=True)
    P = pd.concat(partes, ignore_index=True)
    P["granulo"] = P.granulo.astype("category")
    P.to_parquet(paths.INTERIM / "L6a_atl06.parquet", index=False)
    print(f"{len(P)} segmentos; {P.rgt.nunique()} RGT; ciclos {P.cycle.min()}–{P.cycle.max()}; "
          f"t {P.t.min():.2f}–{P.t.max():.2f}; quality 1: {(P.quality == 1).mean():.1%}; fb NaN {P.fb.isna().mean():.1%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
