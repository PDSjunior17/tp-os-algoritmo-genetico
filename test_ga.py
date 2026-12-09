"""Testes do GA (pytest).  Execute: python -m pytest -q"""
import ast
from pathlib import Path

import numpy as np
import pytest

import ga_grupo
from ga_grupo import LB, UB, ga, objetivo, restr_g, restr_h

OPT = -1.0 / 3.0


# ---- problema --------------------------------------------------------------
@pytest.mark.parametrize("n", [1, 2, 5, 10])
def test_otimo_conhecido(n):
    X = np.full((1, n), OPT)
    assert objetivo(X)[0] == pytest.approx((15 + 1 / 9) * n, abs=1e-9)
    assert np.all(restr_g(X) <= 0)
    assert np.allclose(restr_h(X), 0, atol=1e-12)


def test_formas_e_valores():
    X = np.random.default_rng(0).uniform(LB, UB, (7, 4))
    assert objetivo(X).shape == (7,)
    assert restr_g(X).shape == (7, 4) and restr_h(X).shape == (7, 4)
    assert np.allclose(restr_g(X), np.sin(2 * np.pi * X) + 0.5)
    assert np.allclose(restr_h(X), np.cos(2 * np.pi * X) + 0.5)
    assert objetivo(np.zeros((1, 3)))[0] == pytest.approx(0.0)  # Rastrigin sem restricao


def test_armadilha_e_viavel_mas_nao_otima():
    X = np.full((1, 3), 2 / 3)
    assert np.all(restr_g(X) <= 0) and np.allclose(restr_h(X), 0, atol=1e-12)
    assert objetivo(X)[0] > objetivo(np.full((1, 3), OPT))[0]


# ---- interface -------------------------------------------------------------
def test_retornos_e_historico():
    r = ga(2000, 3, seed=1)
    assert len(r) == 4
    x, f, g, h = r
    assert x.shape == (3,) and g.shape == (3,) and h.shape == (3,)
    assert isinstance(f, float) and f == pytest.approx(objetivo(x[None])[0])
    assert np.allclose(g, restr_g(x[None])[0]) and np.allclose(h, restr_h(x[None])[0])

    r = ga(2000, 3, seed=1, historico=True)
    assert len(r) == 5
    hist = r[4]
    for k in ("melhor_f", "media_f", "viol", "frac_fact", "pop", "ncal_usadas"):
        assert k in hist
    ng = len(hist["melhor_f"])
    assert hist["pop"].shape[0] == ng and hist["pop"].shape[2] == 3
    assert len(hist["media_f"]) == len(hist["viol"]) == len(hist["frac_fact"]) == ng


def test_parametro_desconhecido():
    with pytest.raises(TypeError):
        ga(1000, 2, seed=0, bobagem=1)


def test_sem_saida(capsys):
    ga(1000, 2, seed=0)
    out = capsys.readouterr()
    assert out.out == "" and out.err == ""


# ---- orcamento, limites, reprodutibilidade --------------------------------
@pytest.mark.parametrize("ncal,nvar", [(20000, 2), (1234, 3), (999, 5), (101, 2), (40, 2), (7, 2)])
def test_orcamento_nunca_ultrapassado(monkeypatch, ncal, nvar):
    contador = {"n": 0}
    original = ga_grupo.objetivo

    def contando(X):
        contador["n"] += len(X)
        return original(X)

    monkeypatch.setattr(ga_grupo, "objetivo", contando)
    *_, hist = ga(ncal, nvar, seed=3, historico=True)
    assert contador["n"] <= ncal
    assert hist["ncal_usadas"] == contador["n"] == ncal


def test_limites_respeitados():
    *_, hist = ga(5000, 4, seed=5, historico=True)
    assert hist["pop"].min() >= LB and hist["pop"].max() <= UB


def test_reprodutibilidade():
    a = ga(5000, 3, seed=42)
    b = ga(5000, 3, seed=42)
    assert all(np.array_equal(u, v) for u, v in zip(a, b))
    c = ga(5000, 3, seed=43)
    assert not np.array_equal(a[0], c[0])


def test_nao_usa_estado_global():
    np.random.seed(123)
    antes = np.random.get_state()[1].copy()
    ga(3000, 3, seed=1)
    assert np.array_equal(antes, np.random.get_state()[1])


def test_elitismo_melhor_nao_piora():
    """Apos a populacao ficar viavel, o melhor f nunca piora."""
    *_, hist = ga(20000, 2, seed=7, historico=True)
    mf, fr = hist["melhor_f"], hist["viol"]
    viavel = fr <= 1e-4
    assert viavel[-1]                            # termina estritamente viavel
    i0 = int(np.argmax(viavel))                  # primeiro lider estritamente viavel
    assert viavel[i0:].all()                     # nunca volta a ser inviavel
    assert np.all(np.diff(mf[i0:]) <= 1e-12)     # elitismo: o lider nao piora


# ---- vetorizacao -----------------------------------------------------------
def test_sem_lacos_for_e_um_so_while():
    """Nenhum 'for' no modulo (nem comprehension); so o laco de geracoes (while)."""
    arvore = ast.parse(Path(ga_grupo.__file__).read_text())
    nos = list(ast.walk(arvore))
    assert not [n for n in nos if isinstance(n, (ast.For, ast.AsyncFor))]
    assert not [n for n in nos if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp))]
    assert len([n for n in nos if isinstance(n, ast.While)]) == 1


# ---- desempenho (criterio do enunciado, seeds fora de 0-29) ----------------
def test_nvar2_atinge_criterio():
    ok = 0
    for seed in range(200, 210):
        x, f, g, h = ga(20_000, 2, seed=seed)
        ok += bool(np.all(np.abs(x - OPT) <= 0.01) and np.all(g <= 0))
    assert ok >= 6
