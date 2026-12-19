"""Testes da regressão em janela móvel e MQO (derretimento_basal.estatistica) com séries sintéticas."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # roda também sem pip install -e .

from derretimento_basal.estatistica import (janela_coberta, matriz_tendencia, media_anual_janela, mqo_ar1,  # noqa: E402
                                            mqo_por_coluna, mqo_tendencia, taxa_janela_movel)


def _serie(taxa_antes=-40.0, taxa_depois=-60.0, quebra=2022.0, ruido=0.0, semente=0):
    """dM(t) trimestral com ciclo anual e taxa que muda em `quebra`, como os ciclos do ICESat-2."""
    t = np.arange(2019.0, 2026.0, 0.25) + 0.07
    dm = np.where(t < quebra, taxa_antes * (t - quebra), taxa_depois * (t - quebra))
    dm = dm + 15 * np.sin(2 * np.pi * t) + 5 * np.cos(2 * np.pi * t)
    return t, dm + np.random.default_rng(semente).normal(0, ruido, t.size)


def test_mqo_ar1_recupera_taxa_com_ciclo_anual():
    t, dm = _serie(-50.0, -50.0)
    taxa, sigma, _ = mqo_ar1(t, dm)
    assert taxa == pytest.approx(-50.0, abs=1e-8)
    assert sigma == pytest.approx(0.0, abs=1e-6)


def test_janela_movel_ve_a_mudanca_de_taxa():
    t, dm = _serie(ruido=1.0)
    saida = taxa_janela_movel(t, dm, np.arange(2019.0, 2026.01, 0.25), largura=3.0)
    ok = saida.dropna()
    assert ok.t.min() == pytest.approx(2020.25) and ok.t.max() == pytest.approx(2024.75)
    antes = ok[ok.t + 1.5 <= 2022.0].taxa
    depois = ok[ok.t - 1.5 >= 2022.0].taxa
    assert antes.mean() == pytest.approx(-40, abs=2)
    assert depois.mean() == pytest.approx(-60, abs=2)


def test_lacuna_longa_derruba_a_janela():
    t, dm = _serie(-50.0, -50.0)
    fora = (t > 2021.8) & (t < 2022.6)
    saida = taxa_janela_movel(t[~fora], dm[~fora], [2022.0, 2024.5], largura=3.0, max_lacuna=0.5)
    assert np.isnan(saida.taxa.iloc[0])
    assert saida.taxa.iloc[1] == pytest.approx(-50.0, abs=1e-6)


def test_janela_coberta_olha_as_bordas():
    t = np.arange(2020.0, 2023.01, 0.25)
    assert janela_coberta(t, 2021.5, 3.0, max_lacuna=0.3)
    assert not janela_coberta(t, 2022.5, 3.0, max_lacuna=0.3)


def test_media_anual_pondera_pela_sobreposicao():
    anos = np.array([2019, 2020, 2021, 2022])
    valor = np.array([-10.0, -20.0, -30.0, -40.0])
    media, cobertura = media_anual_janela(anos, valor, 2021.0, 3.0, 0.9)
    assert cobertura == pytest.approx(1.0)
    assert media == pytest.approx((0.5 * -10 - 20 - 30 + 0.5 * -40) / 3)
    assert np.isnan(media_anual_janela(anos, valor, 2022.5, 3.0, 0.9)[0])


def test_centro_so_muda_o_intercepto():
    t, dm = _serie(-50.0, -50.0, ruido=1.0)
    a = mqo_tendencia(t, dm)
    b = mqo_tendencia(t, dm, centro=2018.75)
    assert a.beta[1:] == pytest.approx(b.beta[1:], rel=1e-10)
    assert a.sigma_taxa == pytest.approx(b.sigma_taxa, rel=1e-8)
    assert b.beta[0] - a.beta[0] == pytest.approx(a.beta[1] * (2018.75 - t.mean()), rel=1e-10)


def test_sigma_formal_bate_com_a_dispersao_em_monte_carlo():
    rng = np.random.default_rng(3)
    t = np.arange(2019.0, 2026.0, 0.25)
    taxas, sigmas = [], []
    for _ in range(2000):
        a = mqo_tendencia(t, -10 * t + 3 * np.sin(2 * np.pi * t) + rng.normal(0, 2.0, t.size))
        taxas.append(a.taxa)
        sigmas.append(a.sigma_taxa)
    assert np.mean(taxas) == pytest.approx(-10, abs=0.02)
    assert np.std(taxas) == pytest.approx(np.mean(sigmas), rel=0.05)


def test_descartar_nan():
    t, dm = _serie(-50.0, -50.0)
    dm[[3, 10]] = np.nan
    a = mqo_tendencia(t, dm, descartar_nan=True)
    assert a.taxa == pytest.approx(-50.0, abs=1e-8)
    assert a.residuo.size == t.size - 2


def test_reta_sem_ciclo_anual():
    t = np.linspace(2019, 2026, 30)
    a = mqo_tendencia(t, 2 - 3 * t, ciclo_anual=False)
    assert a.beta.size == 2 and a.taxa == pytest.approx(-3.0)
    assert matriz_tendencia(t, ciclo_anual=False).shape == (30, 2)


def test_por_coluna_igual_a_uma_serie_de_cada_vez():
    rng = np.random.default_rng(5)
    t = np.sort(2019 + 7 * rng.random(40))
    Z = rng.normal(size=(40, 6)) + np.arange(6) * (t[:, None] - 2022)
    Z[4, 1] = np.nan
    Z[:, 2] = np.nan
    Z[:30, 3] = np.nan
    beta = mqo_por_coluna(t, Z, centro=2022.0, min_validos=20)
    for k in (0, 4, 5):
        assert beta[:, k] == pytest.approx(mqo_tendencia(t, Z[:, k], centro=2022.0).beta)
    assert beta[:, 1] == pytest.approx(mqo_tendencia(t, Z[:, 1], centro=2022.0, descartar_nan=True).beta)
    assert np.isnan(beta[:, 2]).all() and np.isnan(beta[:, 3]).all()
    beta, rms = mqo_por_coluna(t, Z, rms=True)
    assert np.isnan(beta[:, 1]).all() and np.isnan(rms[1]) and np.isfinite(rms[[0, 4, 5]]).all()
    r = mqo_tendencia(t, Z[:, 0]).residuo
    assert rms[0] == pytest.approx(np.sqrt(r @ r / (40 - 4)))
