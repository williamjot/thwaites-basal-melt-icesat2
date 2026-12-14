# thwaites-basal-melt-icesat2

Code and result tables for an ICESat-2 estimate of basal melt near the grounding line of Thwaites Glacier, West Antarctica, 2019–2026. The estimate covers the main trunk and the Thwaites Eastern Ice Shelf (TEIS) up to 20 km downstream of the grounding line, on ice that is still coherent (not mélange).

Melt is computed in a Lagrangian frame. ICESat-2 ATL06 freeboard is converted to hydrostatic thickness, parcels are advected with ITS_LIVE velocity, and the thickness change along each parcel is combined with flux divergence and surface mass balance:

m = SMB/ρi − DH/Dt − H ∇·v

An Eulerian flux box on the trunk (L13) is an independent check.

Every test was written in `docs/preregistration.md` before it was run. Failed tests are reported as failed.

The mélange, crevasse and ice-shelf mechanics analysis of the same area is in the companion repository `thwaites-melange-crevasses`. It reads the coherent-ice mask (L02), the ATL06 base (L06a) and the thickness base (L10) produced here.

## Layout

```
config/            paths.example.yaml -> copy to paths.yaml (not versioned) with the local data folders; caixa_fluxo.yaml (parameters of L13, one section per script)
src/derretimento_basal/  package `derretimento_basal`: paths.py (directory layout), steps.py + mapa_etapas.py (load one step from another by id), and code copied from the companion project (metodo_meng2025.py, caixa_aterramento.py, massa_*.py)
workflow/          analysis steps, one script per step
  preparo/      coherent-ice mask per cycle (L02), ATL06 base (L06a), thickness base 2019-2026 (L10)
  erro_hidrostatico/  hydrostatic thickness against MCoRDS radar (L03, L03b)
  derretimento/         Lagrangian basal melt (L05, L05c, L08, L09, L11)
  caixa_fluxo/           Eulerian flux box of the trunk, split into sub-boxes (L13)
  exportacao/            exportar_tabelas_derivadas.py (L90): writes the derived tables and figure data that had no script (not a pre-registered step)
figures/           R scripts, one per figure; lib/ holds the shared style; run_all.sh renders all
results/
  tables/          test results and summary tables (CSV)
  figure_data/     CSV files read by the figure scripts
  figures/         rendered figures (PDF, PNG preview)
resources/         hillshade used under the maps; caixa_porta_medida_resumo.csv copied from the companion project (origin and SHA in ORIGEM.md); MANIFESTO.csv lists every copied file with its origin and SHA-1
docs/
  preregistration.md   criteria written before each test, and the results (in Portuguese)
  decisions.md         decisions of this repository (D35–D41; new ones start at D56), with a pointer to the companion log (in Portuguese)
  arquivo/             shared decision log up to D46, kept for reference
  MAPA_ETAPAS.md       step identifiers -> script names
  script_index.csv     former script names -> current paths
tests/             layout checks, checks of the code copied from the companion project, and integrity tests (every number in the texts against results/tables, via tests/afirmacoes.csv)
```

Each script starts with a header that states:

- what the script does;
- the method, in a few lines;
- its inputs and outputs;
- the pre-registered criteria;
- the command to run it.

Site with the notebooks: https://williamjot.github.io/thwaites-basal-melt-icesat2/

Steps keep the identifiers (L2, L5c, L11...) used in the pre-registration and the decision log. The identifier is no longer part of the file name: it is mapped to the script in `src/derretimento_basal/mapa_etapas.py` (zero-padded there, e.g. `L05c` -> `estimar_derretimento_origem_periodo.py`).

## Workflow

Run every command from the repository root, in this order.

| Step | Script | Role |
|---|---|---|
| L02 | `workflow/preparo/mascarar_gelo_coerente.py` | Date-specific mask of coherent ice on the tongue (1-km cells per ICESat-2 cycle) |
| L03 | `workflow/erro_hidrostatico/avaliar_erro_hidrostatico.py` | Hydrostatic thickness against MCoRDS radar, 2009–2018, as a function of distance to the grounding line |
| L03b | `workflow/erro_hidrostatico/avaliar_erro_hidrostatico_coerente.py` | Same, coherent ice only; gives the thickness correction used downstream |
| L05 | `workflow/derretimento/estimar_derretimento_lingua.py` | Thickness (L04) and Lagrangian melt 2019–2024 |
| L05c | `workflow/derretimento/estimar_derretimento_origem_periodo.py` | Melt per period with parcel origin at the start of each period |
| L08 | `workflow/derretimento/comparar_metodos_derretimento.py` | Exponential melt curve and Eulerian flux box, against the Lagrangian result |
| L09 | `workflow/derretimento/cruzar_linha_aterramento.py` | Parcels that cross the grounding line in 2019–2024 |
| L06a | `workflow/preparo/montar_base_atl06.py` | ATL06 r007 base table of the tongue box, 2018–2026 |
| L10 | `workflow/preparo/montar_base_espessura.py` | Thickness base 2019.0–2026.72 with a composite grounding line per year |
| L11 | `workflow/derretimento/estimar_derretimento_por_periodo.py` | Melt per period 2019–2026 and detectable change between periods |
| L13 | `workflow/caixa_fluxo/dividir_caixa_fluxo.py` | Flux box of the trunk split into grounded and grounding-line sub-boxes |

Steps that reuse earlier ones call `load_step("L5")`; the identifier is resolved by the explicit map in `src/derretimento_basal/mapa_etapas.py` (see also `docs/MAPA_ETAPAS.md` and the `Snakefile`). The two steps that used code of the companion basin-scale project (THWAITES-PROJECT) now import it from copies versioned here, with the function bodies unchanged (AST hashes in `tests/hashes_ast_origem.csv`):

| Step | Module in `src/derretimento_basal/` | Copied from the companion project |
|---|---|---|
| L03 (and every step that uses `meng`) | `metodo_meng2025.py`: direct reproduction of the method of Meng et al. (2025, ERL 20, 084016, doi:10.1088/1748-9326/ade729) | `comum/meng2025.py` |
| L13 | `caixa_aterramento.py` (flux-gate budget; not Meng), with `massa_firn_gia.py` and `massa_entrada_saida.py` | `balancear_caixa_aterramento.py`, `comum/caixa_aterramento.py`, `thwaites_dyn.massa` |

The companion project is still read for data (`project_dir` in `config/paths.yaml`), not for code. L13 is run with the environment variables `CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50`.

Figures: `bash figures/run_all.sh` renders the four figures into `results/figures`.

| Figure | Script | Data |
|---|---|---|
| Tongue melt map and bands | `figures/basal_melt/tongue_melt.R` | L02, L05 |
| Melt per period, origin at period start | `figures/basal_melt/tongue_melt_periods.R` | L05c |
| Alternative methods (curve and flux box) | `figures/basal_melt/melt_alternative_methods.R` | L08 |
| Melt per period 2019–2026 | `figures/basal_melt/melt_periods_2026.R` | L11 |

## Results in brief

Values are m/yr of ice, ±1σ from a jackknife over groups of reference ground tracks (RGT). Details and every failed test are in `docs/preregistration.md`.

| Quantity | Value | Step |
|---|---|---|
| Trunk, 0–5 km from the grounding line, 2019–2024 | 74 ± 7 | L09 |
| Trunk, 0–5 km, 2019.0–2026.7 (with / without L03b correction) | 84 ± 8 / 78 ± 4 | L11 |
| Trunk flux box, 0–5 km, measured sea gate / BedMachine gate | 86 ± 10 / 64 ± 10 | L13 |
| TEIS, 0–20 km, 2019.0–2026.7 | 10 ± 3 | L11 |
| Change detected: trunk 8–20 km, 2024–26 minus 2021.5–24 | −32 ± 10 | L11 |
| Change detected: TEIS 0–20 km, 2021.5–24 minus 2019–21.5 | −6 ± 2 | L11 |

The Lagrangian and flux-box estimates of the trunk agree once the flux box uses the floating area of each year (L13, T1).

## Insumos e diferenças em relação ao thwaites-dynamic-thinning

Este repositório e o irmão `thwaites-dynamic-thinning` não usam os mesmos insumos de velocidade e de firn. A diferença está declarada aqui, sem decidir qual é a correta: isso é o memorando M3-j. Prova: inventário I2b (2026-12-14), com os arquivos listados, tamanhos e datas lidos em disco.

| Insumo | Aqui (lagrangiano L03–L11) | Aqui (caixa L13) e no irmão |
|---|---|---|
| Velocidade ITS_LIVE | `velocity_itslive_annual.nc`, **120 m**, 2019-01-01 a 2025-01-01 (n = 7), pelo `Velocidade` de `metodo_meng2025.py` | `itslive_anual_480m.nc`, **480 m**, 2018 a 2025 (n = 8), produzido pelo irmão (`baixar_auxiliares.itslive(fator=4)`) |
| Firn (FAC) | **IMAU-FDM** 2018–2023 (L03, L05, L05c, L08, L09); IMAU-FDM emendado com GEMB em L10 e L11 | **GEMB** (`gemb_fac_dominio.nc`) |
| SMB | RACMO 2018–2022 + GEMB 2023 em diante, com viés (`smb_e_firn`) | GEMB (`gemb_smb_dominio.nc`) |

- `gemb_fac_dominio.nc` é **o mesmo arquivo** nos dois repositórios (2017,04–2025,96, n = 108, 10 km; 7 503 746 B). L10 o lê aqui; a cadeia da caixa o lê no irmão. O `gemb_fac_2002_2025_dominio.nc` (2002–2025) só serve a uma análise de sensibilidade do irmão e não entra aqui.
- Consequência para a comparação lagrangiano × caixa (74–84 contra 64–86 m/a no tronco): a concordância mistura o erro de método com a diferença de insumos. Este texto não diz que a concordância é ou não é robusta a essa troca; essa avaliação é do memorando M3-j.
- O sistemático `SIS_K` da calibração Sentinel-1 da caixa (`config/caixa_fluxo.yaml`) depende da decisão A6, ainda aberta no irmão.

## Data

None of the input data is stored in this repository. ICESat-2 granules are downloaded one at a time, the variables needed are extracted, and the `.h5` file is deleted in a `finally` block. Only the extracted tables stay on disk.

| Dataset | Use | Access |
|---|---|---|
| ICESat-2 ATL06 r007 | freeboard, thickness, parcel heights | NASA Earthdata (extracts of the companion project) |
| ITS_LIVE annual mosaics 2019–2025 | advection, flux divergence | ITS_LIVE |
| CReSIS MCoRDS 2009–2018 | radar thickness for the hydrostatic error (L03) | CReSIS |
| InSAR grounding lines of the Amundsen Sea Embayment (`InSAR_GL_ASE_v02.1`) | distance to the grounding line | local file under `workspace_dir` |
| MEaSUREs Antarctic Boundaries v2 | floating and grounded polygons | NSIDC |
| IceLines | calving fronts for the coherent-ice mask | DLR |
| IMAU-FDM, GEMB | firn air content | companion project (`data/auxiliares`) |
| RACMO, GEMB | surface mass balance | companion project |
| CATS2008-v2023 (pyTMD) | ocean tide at radar points (L03) | pyTMD model files under `workspace_dir` |
| BedMachine Antarctica | flux-box geometry (L08, L09, L11, L13) | companion project (`data/interim/caixa`) |

## Setup

```
conda env create -f environment.yml
conda activate thwaites-basal-melt
cp config/paths.example.yaml config/paths.yaml   # then edit the three folders
python -m pytest tests
```

R 4.6 with the packages listed in `environment.yml` (comment block) renders the figures.

## Known limitations

- **Flexure zone.** Hydrostatic thickness does not hold within about 3 km of the grounding line. Bands below 3 km rely on the L03b correction, which is calibrated on 2009–2014 radar flights and validated on 2016–2018.
- **Last period.** The 2024–2026.7 values are conditional (L11-4). Velocity after 2024 comes only from ITS_LIVE, firn air content is held constant after 2025.96, and a shorter window changes the trunk 0–5 km value from 68 ± 14 to 28 ± 10 m/yr.
- **Trunk 0–1 km band.** It drops and recovers between periods (−66 then +70 m/yr). It passes the detection rule but is not interpreted: it sits in the flexure zone and the 1–2 km band shows no change.
- **Advection.** A wrong velocity misplaces parcels and biases the thickness-change fit; Sentinel-1 speed was checked only in one corner of the TEIS.
- **Figure data.** `results/figure_data/lingua_*.csv` were exported in an earlier interactive session; no script in this repository writes them yet.

## Related repositories

- `thwaites-melange-crevasses`: mélange, crevasses and ice-shelf mechanics of the same area. It depends on this repository.
- `ase-basal-melt-icesat2`: basal melt of all Amundsen Sea Embayment ice shelves by an Eulerian method, at basin scale. It is a separate analysis and its numbers are not used here.

## Repository structure: references followed

- Wilson, G. et al. (2017) Good enough practices in scientific computing. *PLoS Comput. Biol.* 13, e1005510. https://doi.org/10.1371/journal.pcbi.1005510
- Noble, W. S. (2009) A quick guide to organizing computational biology projects. *PLoS Comput. Biol.* 5, e1000424. https://doi.org/10.1371/journal.pcbi.1000424
- Snakemake recommended workflow layout (workflow/, config/, results/, resources/). https://snakemake.readthedocs.io/en/stable/snakefiles/deployment.html
- Example of a glaciology paper repository with one script per figure: https://github.com/sioglaciology/ice_shelf_change

## Citation and licence

Citation metadata are in `CITATION.cff`. No licence has been chosen yet: until one is added, all rights are reserved.
