"""Calibracao dos parametros do GA. Usa seeds 100+ (fora das seeds 0-29 do relatorio).

Uso: python calibracao.py '{"npop": 100, "b": 5}' [nseeds] [nvars]
"""
import json
import sys
import numpy as np

from ga_grupo import ga

ORCAMENTO = {2: 20_000, 5: 50_000, 10: 100_000}
SEED0 = 100


def _uma(args):
    nvar, seed, params = args
    x, f, g, h = ga(ORCAMENTO[nvar], nvar, seed=seed, **params)
    ok = bool(np.all(np.abs(x + 1 / 3) <= 0.01) and np.all(g <= 0))
    return ok, f / nvar, float(np.abs(h).max())


def avaliar(params, nseeds=30, nvars=(2, 5, 10)):
    res = {}
    for nvar in nvars:
        r = [_uma((nvar, SEED0 + s, params)) for s in range(nseeds)]
        ok, fn, hm = zip(*r)
        res[nvar] = (float(np.mean(ok)), float(np.median(fn)), float(np.median(hm)))
    return res


if __name__ == "__main__":
    params = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    nseeds = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    nvars = tuple(int(v) for v in sys.argv[3].split(",")) if len(sys.argv) > 3 else (2, 5, 10)
    for nvar, (tx, med, hm) in avaliar(params, nseeds, nvars).items():
        print(f"nvar={nvar:2d}  sucesso={tx:5.1%}  mediana f/n={med:8.4f}  mediana max|h|={hm:.1e}")
