"""Figuras do relatório técnico (docs/relatorio/) feitas a partir das tabelas de resultados.

Não refaz nenhuma análise: só lê outputs/tables e outputs/figures/dados e desenha.
Saídas: outputs/figures/relatorio/rel_*.pdf (e cópia em docs/relatorio/figuras/).

  rel_mascara_sensibilidade  máscara: área coerente e ciclos aprovados por (F, L)
  rel_hidrostatica_radar     hidrostática: H hidrostática - H radar contra a distância; validação por faixa
  rel_mapas_celulas          língua: mapas de m, -DH/Dt e -H div v; metades de RGT (pares x ímpares)
  rel_balanco_faixas         travessia: derretimento e seus termos por faixa, tronco e TEIS
  rel_deteccao_mudancas      períodos: diferenças entre períodos com 2 sigma, detectadas em destaque
  rel_caixa_fluxo            caixa: M_b anual das sub-caixas e área flutuante por ano

Uso (da raiz do repositório):
    python figuras/relatorio/desenhar_figuras_relatorio.py
"""
import shutil

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from derretimento_basal import caminhos

TAB = caminhos.OUTT
FD = caminhos.OUTD
OUT = caminhos.OUTF / "relatorio"
REP = caminhos.DOCS / "relatorio" / "figuras"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.bbox": "tight", "pdf.fonttype": 42})


def salvar(fig, nome):
    fig.savefig(OUT / f"{nome}.pdf")
    if REP.exists():
        shutil.copy(OUT / f"{nome}.pdf", REP / f"{nome}.pdf")
    plt.close(fig)
    print("ok", nome)


def rotulo(ax, letra):
    ax.text(-0.12, 1.04, letra, transform=ax.transAxes, fontweight="bold", fontsize=10)


# ---------------------------------------------------------------- máscara coerente
def mascara():
    t = pd.read_csv(TAB / "mascara_coerente_resumo.csv")
    nomes = [f"F={f:.0f} m\nL={l/1000:.0f} km" for f, l in zip(t.F, t.L)]
    cor = ["tab:red" if (f == 15 and l == 3000) else "0.6" for f, l in zip(t.F, t.L)]
    fig, ax = plt.subplots(1, 2, figsize=(7.5, 2.8))
    ax[0].bar(nomes, t.area_coerente_med_km2, color=cor)
    ax[0].set_ylabel("área coerente a montante da frente\n(mediana por ciclo, km²)")
    ax[1].bar(nomes, t.ciclos_passam, color=cor)
    ax[1].axhline(t.ciclos.iloc[0], color="k", lw=0.6, ls="--")
    ax[1].text(4.4, t.ciclos.iloc[0] + 0.3, "ciclos totais", ha="right", fontsize=7)
    ax[1].set_ylabel("ciclos que passam na conferência\ncom as frentes do IceLines")
    for a, l in zip(ax, "ab"):
        rotulo(a, l)
    salvar(fig, "rel_mascara_sensibilidade")


# ---------------------------------------------------------------- erro hidrostático
def hidrostatica():
    v1 = pd.read_csv(TAB / "erro_hidrostatico_curva.csv")
    v2 = pd.read_csv(TAB / "erro_hidrostatico_coerente_curva.csv")
    val = pd.read_csv(TAB / "erro_hidrostatico_coerente_validacao.csv")
    fig, ax = plt.subplots(1, 2, figsize=(8, 3), gridspec_kw={"width_ratios": [1.6, 1]})
    ax[0].scatter(v1.b, v1["median"], s=v1["size"] * 4, color="0.6", label="todos os pontos")
    ax[0].scatter(v2.b, v2["median"], s=v2["size"] * 4, color="tab:blue", label="só gelo coerente")
    ax[0].axhline(0, color="k", lw=0.6)
    ax[0].axvspan(-5, 3, color="0.9", zorder=0)
    ax[0].text(-1, ax[0].get_ylim()[1] * 0.9, "zona de flexão", ha="center", fontsize=7)
    ax[0].set(xlabel="distância à linha de aterramento (km)",
              ylabel="H hidrostática − H radar, mediana (m)")
    ax[0].legend(frameon=False, fontsize=7)
    x = np.arange(len(val))
    ax[1].bar(x - 0.2, val.erro_sem_corr, 0.4, color="0.6", label="sem correção")
    ax[1].bar(x + 0.2, val.erro_com_corr, 0.4, color="tab:blue", label="com correção")
    for i, (p, n) in enumerate(zip(val.passa, val.n_voos_val)):
        txt = "passa" if p else ("sem voos" if n == 0 else "falha")
        ax[1].text(i, np.nanmax([val.erro_sem_corr.iloc[i], val.erro_com_corr.iloc[i], 0]) + 8,
                   f"{txt}\n({n} voos)", ha="center", fontsize=6)
    ax[1].set_xticks(x, val.faixa)
    ax[1].set(ylabel="erro na validação 2016–2018 (m)", xlabel="faixa de distância")
    ax[1].legend(frameon=False, fontsize=7)
    for a, l in zip(ax, "ab"):
        rotulo(a, l)
    salvar(fig, "rel_hidrostatica_radar")


# ---------------------------------------------------------------- mapas por célula
def mapas():
    c = pd.read_csv(FD / "lingua_celulas.csv")
    gl = pd.read_csv(FD / "lingua_gl2019.csv")
    campos = [("m", c.m, "derretimento basal m"), ("dh", -c.DHDt, "−DH/Dt (afinamento da parcela)"),
              ("div", -c.Hdivv, "−H ∇·v (divergência)")]
    fig, ax = plt.subplots(2, 2, figsize=(8, 7))
    ax = ax.ravel()
    for a, (_, z, tit) in zip(ax[:3], campos):
        s = a.scatter(c.x_km, c.y_km, c=z, s=9, marker="s", cmap="RdBu_r", vmin=-150, vmax=150)
        for _, g in gl.groupby("id"):
            a.plot(g.x_km, g.y_km, color="k", lw=0.6)
        a.set_aspect("equal")
        a.set(title=tit, xlabel="x (km, EPSG:3031)", ylabel="y (km)")
        plt.colorbar(s, ax=a, shrink=0.8, label="m/ano")
    ok = c.dropna(subset=["m_par", "m_impar"])
    r = np.corrcoef(ok.m_par, ok.m_impar)[0, 1]
    ax[3].scatter(ok.m_par, ok.m_impar, s=5, color="0.3")
    lim = [-150, 250]
    ax[3].plot(lim, lim, color="tab:red", lw=0.8)
    ax[3].set(xlim=lim, ylim=lim, xlabel="m só com RGT pares (m/ano)", ylabel="m só com RGT ímpares (m/ano)",
              title=f"metades independentes: r = {r:.2f} (n = {len(ok)})")
    for a, l in zip(ax, "abcd"):
        rotulo(a, l)
    fig.tight_layout()
    salvar(fig, "rel_mapas_celulas")


# ---------------------------------------------------------------- balanço por faixa
def balanco():
    t = pd.read_csv(TAB / "travessia_linha_faixas.csv")
    t = t[t.duracao_min == 2.0]
    fig, ax = plt.subplots(2, 2, figsize=(8, 5.5), sharex="col")
    for j, setor in enumerate(["tronco", "TEIS"]):
        com = t[(t.setor == setor) & (t.correcao == "com")].reset_index(drop=True)
        sem = t[(t.setor == setor) & (t.correcao == "sem")].reset_index(drop=True)
        x = (com.d0 + com.d1) / 2
        a = ax[0, j]
        a.errorbar(x - 0.15, com.m, com.sig_jk, fmt="o", color="tab:red", ms=4, capsize=2, label="com correção")
        a.errorbar(x + 0.15, sem.m, sem.sig_jk, fmt="s", color="0.5", ms=3, capsize=2, label="sem correção")
        a.axhline(0, color="k", lw=0.5)
        a.set(title=f"{setor}: derretimento por faixa (ajuste ≥ 2 anos)", ylabel="m (m/ano)")
        a.legend(frameon=False, fontsize=7)
        b = ax[1, j]
        w = (com.d1 - com.d0) * 0.8
        b.bar(x, com.menos_DHDt, w, color="tab:orange", label="−DH/Dt")
        b.bar(x, com.menos_Hdivv, w, color="tab:blue", label="−H ∇·v")
        b.plot(x, com.m, "ko-", ms=3, lw=0.8, label="m (soma + SMB)")
        b.axhline(0, color="k", lw=0.5)
        b.set(xlabel="distância à linha de aterramento (km)", ylabel="termo (m/ano)")
        b.legend(frameon=False, fontsize=7)
        for aa in (a, b):
            aa.axvspan(0, 3, color="0.92", zorder=0)
    for a, l in zip(ax.ravel(), "abcd"):
        rotulo(a, l)
    fig.tight_layout()
    salvar(fig, "rel_balanco_faixas")


# ---------------------------------------------------------------- detecção de mudança
def deteccao():
    d = pd.read_csv(TAB / "derretimento_periodo_delta.csv")
    finas = ["0–1 km", "1–2 km", "2–3 km", "3–5 km", "5–8 km", "8–12 km", "12–20 km", "8–20 km", "0–20 km"]
    d = d[(d.correcao == "com") & (d["div"] == "p") & d.faixa.isin(finas)]
    cores = {"p2−p1": "tab:blue", "p3−p2": "tab:orange", "p3−p1": "tab:green"}
    fig, ax = plt.subplots(1, 2, figsize=(8.5, 3.6), sharey=False)
    for a, setor in zip(ax, ["tronco", "TEIS"]):
        s = d[d.setor == setor]
        for k, (par, cor) in enumerate(cores.items()):
            q = s[s.par == par].set_index("faixa").reindex(finas)
            y = np.arange(len(finas)) + (k - 1) * 0.22
            a.errorbar(q.delta, y, xerr=q.lim_2sig, fmt="none", ecolor=cor, lw=0.8)
            det = q.detectada.fillna(False).astype(bool)
            a.scatter(q.delta[~det], y[~det.values], facecolor="white", edgecolor=cor, s=16, zorder=3)
            a.scatter(q.delta[det], y[det.values], color=cor, s=22, zorder=3, label=par)
        a.axvline(0, color="k", lw=0.6)
        a.set_yticks(np.arange(len(finas)), finas)
        a.invert_yaxis()
        a.set(title=setor, xlabel="Δ derretimento ± 2σ (m/ano)")
        a.legend(frameon=False, fontsize=7, title="cheio = detectada", title_fontsize=7)
    for a, l in zip(ax, "ab"):
        rotulo(a, l)
    fig.tight_layout()
    salvar(fig, "rel_deteccao_mudancas")


# ---------------------------------------------------------------- caixa de fluxo
def caixa():
    b = pd.read_csv(TAB / "caixa_fluxo" / "caixa_balanco_anual.csv")
    t1 = pd.read_csv(TAB / "caixa_fluxo_area.csv")
    nomes = {"apoiada_tronco": "apoiada (−10 a −3 km)", "junto_RM5_tronco": "junto à linha (−3 a +5 km)",
             "RM5_tronco": "caixa inteira"}
    fig, ax = plt.subplots(1, 2, figsize=(8, 3))
    for (cx, g), cor in zip(b.groupby("caixa", sort=False), ["0.5", "tab:red", "k"]):
        ax[0].errorbar(g.ano, g.M_b, g.s_M_b, fmt="o-", color=cor, ms=3, capsize=2, lw=0.8, label=nomes.get(cx, cx))
    ax[0].axhline(0, color="k", lw=0.5)
    ax[0].set(xlabel="ano", ylabel="M_b (Gt/ano)", title="derretimento da caixa, por sub-caixa")
    ax[0].legend(frameon=False, fontsize=7)
    ax[1].bar(t1.ano, t1.area_flut_km2, color="tab:blue", label="área flutuante pela linha do ano")
    ax[1].axhline(t1.A_uni.iloc[0], color="tab:red", lw=1, label=f"área da união das linhas ({t1.A_uni.iloc[0]:.0f} km²)")
    ax[1].axhline(t1.area_flut_km2.mean(), color="k", ls="--", lw=0.8,
                  label=f"média {t1.area_flut_km2.mean():.0f} km² (f = {t1.area_flut_km2.mean()/t1.A_uni.iloc[0]:.2f})")
    ax[1].set(xlabel="ano", ylabel="área (km²)", title="área flutuante da caixa do tronco")
    ax[1].set_ylim(0, t1.area_flut_km2.max() * 1.45)
    ax[1].legend(frameon=False, fontsize=7, loc="upper left")
    for a, l in zip(ax, "ab"):
        rotulo(a, l)
    fig.tight_layout()
    salvar(fig, "rel_caixa_fluxo")


if __name__ == "__main__":
    for f in (mascara, hidrostatica, mapas, balanco, deteccao, caixa):
        f()
