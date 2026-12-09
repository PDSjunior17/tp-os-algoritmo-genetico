"""Cenario da Secao 5 (nvar = 2, 5, 10; 30 execucoes, seeds 0-29) e graficos G1-G3.

Uso: python experimentos.py [pasta_de_saida]     (padrao: resultados/)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ga_grupo import EPS_H, ga

CENARIOS = {2: 20_000, 5: 50_000, 10: 100_000}   # nvar -> ncal
SEEDS = range(30)
OTIMO_N = 15 + 1 / 9                              # f*/nvar
CORES = {2: "#1f77b4", 5: "#ff7f0e", 10: "#2ca02c"}
MINIMO = {2: 0.60, 5: 0.30}                       # criterios minimos de sucesso
GRADE = np.linspace(0.0, 1.0, 201)                # fracao do orcamento


def classificar(x, g, h):
    """Retorna (sucesso, armadilha, viavel) para uma execucao.
    armadilha: nao e sucesso e algum x_i esta em -1/3 + k com k != 0 (tol. 0,01)."""
    sucesso = bool(np.all(np.abs(x + 1 / 3) <= 0.01) and np.all(g <= 0))
    viavel = bool(np.all(g <= 0) and np.all(np.abs(h) <= EPS_H))
    k = np.round(x + 1 / 3)                        # indice da "ilha" de cada gene
    em_ilha = np.abs(x + 1 / 3 - k) <= 0.01
    armadilha = (not sucesso) and bool(np.any(em_ilha & (k != 0)))
    return sucesso, armadilha, viavel


def rodar():
    dados = {}
    for nvar, ncal in CENARIOS.items():
        fin, mh, suc, arm, via, curvas = [], [], [], [], [], []
        for seed in SEEDS:
            x, f, g, h, hist = ga(ncal, nvar, seed=seed, historico=True)
            assert hist["ncal_usadas"] <= ncal
            s, a, v = classificar(x, g, h)
            fin.append(f / nvar); mh.append(np.abs(h).max()); suc.append(s); arm.append(a); via.append(v)
            curvas.append(np.interp(GRADE, hist["ncal"] / ncal, hist["melhor_f"] / nvar))
        dados[nvar] = dict(f=np.array(fin), h=np.array(mh), suc=np.array(suc),
                           arm=np.array(arm), via=np.array(via), curva=np.array(curvas))
        print(f"nvar={nvar} pronto", flush=True)
    return dados


def tabela(dados):
    linhas = ["| nvar | ncal | f* esperado | sucesso | mediana f | melhor f | pior f | max abs(h) | armadilhas | viaveis (abs(h)<=1e-4) | criterio |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for nvar, ncal in CENARIOS.items():
        d = dados[nvar]
        f = d["f"] * nvar
        tx = d["suc"].mean()
        crit = (f">= {MINIMO[nvar]:.0%}: " + ("OK" if tx >= MINIMO[nvar] else "NAO")) if nvar in MINIMO \
            else ("bonus >= 20%: " + ("OK" if tx >= 0.20 else "nao"))
        linhas.append(f"| {nvar} | {ncal} | {OTIMO_N * nvar:.3f} | {tx:.1%} ({d['suc'].sum()}/30) | "
                      f"{np.median(f):.3f} | {f.min():.3f} | {f.max():.3f} | {d['h'].max():.2e} | "
                      f"{d['arm'].sum()}/30 | {d['via'].sum()}/30 | {crit} |")
    return "\n".join(linhas)


def graficos(dados, pasta):
    # G1: convergencia (mediana de f/nvar do melhor individuo x fracao do orcamento)
    fig, eixos = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax in eixos:
        for nvar in CENARIOS:
            ax.plot(GRADE, np.median(dados[nvar]["curva"], axis=0), color=CORES[nvar], lw=2, label=f"nvar = {nvar}")
        ax.axhline(OTIMO_N, color="k", ls="--", lw=1, label=f"otimo = {OTIMO_N:.3f}")
        ax.set_xlabel("fracao do orcamento de avaliacoes usada"); ax.grid(alpha=.3)
    eixos[0].set_ylabel("f / nvar do melhor individuo (mediana de 30 execucoes)")
    eixos[0].set_ylim(0, 25); eixos[0].legend()
    eixos[0].set_title("G1 - Convergencia (visao completa)")
    eixos[1].set_xlim(0.75, 1.0); eixos[1].set_ylim(OTIMO_N - 1.5, OTIMO_N + 1.5)
    eixos[1].set_title("G1 - zoom na fase final")
    fig.tight_layout(); fig.savefig(pasta / "G1_convergencia.png", dpi=150); plt.close(fig)

    # G2: taxa de sucesso x nvar
    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    nv = list(CENARIOS)
    taxas = [dados[n]["suc"].mean() for n in nv]
    barras = ax.bar([str(n) for n in nv], taxas, color=[CORES[n] for n in nv])
    for b, t in zip(barras, taxas):
        ax.text(b.get_x() + b.get_width() / 2, t + 0.01, f"{t:.0%}", ha="center")
    ax.set_ylim(0, 1.08); ax.set_xlabel("nvar"); ax.set_ylabel("taxa de sucesso (30 execucoes)")
    ax.set_title("G2 - Taxa de sucesso"); ax.grid(axis="y", alpha=.3)
    fig.tight_layout(); fig.savefig(pasta / "G2_sucesso.png", dpi=150); plt.close(fig)

    # G3: boxplot de f/nvar final
    fig, ax = plt.subplots(figsize=(6, 4.2))
    bp = ax.boxplot([dados[n]["f"] for n in nv], tick_labels=[str(n) for n in nv], patch_artist=True)
    for patch, n in zip(bp["boxes"], nv):
        patch.set_facecolor(CORES[n]); patch.set_alpha(.6)
    ax.axhline(OTIMO_N, color="k", ls="--", lw=1, label=f"otimo = {OTIMO_N:.3f}")
    ax.set_xlabel("nvar"); ax.set_ylabel("f / nvar final"); ax.legend(); ax.grid(axis="y", alpha=.3)
    ax.set_title("G3 - Dispersao do resultado final")
    fig.tight_layout(); fig.savefig(pasta / "G3_boxplot.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    pasta = Path(sys.argv[1] if len(sys.argv) > 1 else "resultados")
    pasta.mkdir(parents=True, exist_ok=True)
    dados = rodar()
    md = tabela(dados)
    (pasta / "tabela.md").write_text(md + "\n")
    graficos(dados, pasta)
    print(md)
