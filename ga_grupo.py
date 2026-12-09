"""Trabalho 2 - Algoritmo Genetico com codificacao real, vetorizado em NumPy.

Problema: Rastrigin com restricoes de desigualdade (g <= 0) e igualdade (h = 0).

Operadores (os marcados com (*) diferem dos vistos em sala):
    Representacao ...... vetor real, populacao como matriz (npop, nvar)
    Selecao (*) ........ torneio binario ESTOCASTICO: i vence j com prob. s_i/(s_i+s_j)
    Escalonamento ...... ranking linear (pressao sp) sobre a ordem de Deb
    Cruzamento (*) ..... BLX-alpha, gene a gene
    Mutacao (*) ........ nao uniforme de Michalewicz (passo decresce com a geracao)
    Elitismo ........... os n_elite melhores passam sem reavaliacao
    Restricoes ......... regras de Deb com epsilon-restricao (epsilon decrescente)
    Limites ............ reflexao periodica
    Aleatoriedade ...... np.random.default_rng(seed); nada de np.random.* global
"""
import numpy as np

LB, UB = -5.12, 5.12
EPS_H = 1e-4  # tolerancia da igualdade: |h_i| <= EPS_H
_2PI = 2.0 * np.pi


# ----------------------------------------------------------------------------
# Problema (cada funcao recebe uma matriz (npop, nvar))
# ----------------------------------------------------------------------------
def objetivo(X):
    """f(x) = 10n + sum(x^2 - 10 cos(2 pi x)).  Retorna (npop,)."""
    X = np.atleast_2d(X)
    return 10.0 * X.shape[1] + np.sum(X * X - 10.0 * np.cos(_2PI * X), axis=1)


def restr_g(X):
    """g_i(x) = sen(2 pi x_i) + 0,5 <= 0.  Retorna (npop, nvar)."""
    return np.sin(_2PI * np.atleast_2d(X)) + 0.5


def restr_h(X):
    """h_i(x) = cos(2 pi x_i) + 0,5 = 0.  Retorna (npop, nvar)."""
    return np.cos(_2PI * np.atleast_2d(X)) + 0.5


def _violacao(X, soma=True):
    """Violacao por gene v_i = max(0, g_i) + |h_i|.
    Retorna (soma, teste): 'teste' e o valor comparado com epsilon para decidir
    viabilidade (a soma ou o maximo dos v_i), ambos (npop,)."""
    vi = np.maximum(restr_g(X), 0.0) + np.abs(restr_h(X))
    vs = vi.sum(axis=1)
    return vs, (vs if soma else vi.max(axis=1))


# ----------------------------------------------------------------------------
# Parametros padrao (calibrados com seeds fora de 0..29)
# ----------------------------------------------------------------------------
def _padroes(nvar):
    return dict(
        npop=int(np.interp(nvar, [2, 5, 10], [60, 250, 400])) if nvar <= 10 else 40 * nvar,  # populacao
        pc=0.9,        # prob. de cruzamento
        pm=None,       # prob. de mutacao por gene (None -> 1/nvar)
        alpha=0.3,     # extensao do BLX-alpha
        b=3.0,         # forma da mutacao nao uniforme
        sp=1.99,       # pressao do ranking linear, em (1, 2)
        n_elite=2,     # elitismo
        eps0=2.5,      # eps inicial por gene (v=2 em x=0); x nvar se agreg='soma'
        agreg='soma',  # viabilidade epsilon sobre a 'soma' ou o 'max' das violacoes por gene
        tp=0.6,        # fracao das geracoes com eps constante (= eps0)
        cp=1.0,        # expoente do decaimento de epsilon
        tc=0.85,       # fracao das geracoes em que epsilon chega ao minimo
        polir=True,    # refino final por Newton nas igualdades (usa 1 avaliacao)
        eps_min=EPS_H,  # violacao maxima por gene considerada viavel no final
    )


# ----------------------------------------------------------------------------
# Auxiliares vetorizados
# ----------------------------------------------------------------------------
def _ordem(f, vs, vm, eps):
    """Indices do melhor ao pior pelas regras de Deb com nivel epsilon.
    Viavel(eps): violacao maxima por gene <= eps -> compara-se f.
    Inviavel: compara-se a violacao total (soma)."""
    v_ef = np.where(vm <= eps, 0.0, vs)
    return np.lexsort((f, v_ef))


def _refletir(C):
    """Reflexao periodica de C em [LB, UB] (vetorizada)."""
    span = UB - LB
    y = np.mod(C - LB, 2.0 * span)
    y = np.where(y > span, 2.0 * span - y, y)
    return LB + y


def _passo_newton(x):
    """Um passo de Newton em cada h_i(x_i) = cos(2 pi x_i) + 0,5 (vetorizado)."""
    d = -_2PI * np.sin(_2PI * x)                     # h'(x)
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    return x - (np.cos(_2PI * x) + 0.5) / d


def _polir(x):
    """Refino do melhor individuo: 5 passos de Newton em h_i = 0 (convergencia
    quadratica quando x ja esta perto da raiz)."""
    return _refletir(_passo_newton(_passo_newton(_passo_newton(
        _passo_newton(_passo_newton(x))))))


def _eps(t, T, eps0, p):
    """Nivel epsilon na geracao t: patamar eps0 ate tp*T, depois decai
    polinomialmente ate eps_min em tc*T."""
    ini, fim = p["tp"] * T, p["tc"] * T
    frac = 1.0 - np.clip((t - ini) / max(fim - ini, 1e-12), 0.0, 1.0)
    return p["eps_min"] + (eps0 - p["eps_min"]) * frac ** p["cp"]


# ----------------------------------------------------------------------------
# Algoritmo genetico
# ----------------------------------------------------------------------------
def ga(ncal: int, nvar: int, seed: int | None = None,
       historico: bool = False, **params):
    """Retorna (x, f, g, h) ou (x, f, g, h, hist) se historico=True.

    x    : (nvar,) melhor individuo encontrado
    f    : float   f(x)
    g, h : (nvar,) restricoes em x
    hist : dict com, por geracao, 'melhor_f' (f do lider da populacao sob o epsilon
           vigente; no fim coincide com o retornado, salvo o refino final), 'media_f', 'viol' (violacao do
           lider), 'frac_fact' (fracao estritamente viavel), 'ncal' (avaliacoes
           ate a geracao), 'pop' (array (ngeracoes, npop, nvar)) e o total
           'ncal_usadas'.

    ncal e o orcamento de avaliacoes da funcao objetivo (populacao inicial
    incluida); nunca e ultrapassado. Os elites nao sao reavaliados.
    """
    p = _padroes(nvar)
    desconhecidos = set(params) - set(p)
    if desconhecidos:
        raise TypeError(f"parametros desconhecidos: {sorted(desconhecidos)}")
    p.update(params)
    if p["pm"] is None:
        p["pm"] = 1.0 / nvar
    sp = min(float(p["sp"]), 1.99)

    rng = np.random.default_rng(seed)
    orc = ncal - 1 if (p["polir"] and ncal >= 3) else ncal   # reserva p/ o refino final
    npop = int(max(1, min(p["npop"], orc)))
    ne = int(min(p["n_elite"], npop - 1)) if npop > 1 else 0
    n_filhos_pad = npop - ne
    T = max(1, int(np.ceil((orc - npop) / max(n_filhos_pad, 1))))  # geracoes previstas
    eps_min = p["eps_min"]

    # --- populacao inicial -------------------------------------------------
    X = rng.uniform(LB, UB, (npop, nvar))
    f = objetivo(X)
    soma = p["agreg"] == "soma"
    v, vm = _violacao(X, soma)
    usadas = npop
    eps0 = p["eps0"] * (nvar if soma else 1.0)

    # melhor ja visto, pelo criterio estrito (eps = eps_min)
    i0 = _ordem(f, v, vm, eps_min)[0]
    best_x, best_f, best_v, best_vm = X[i0].copy(), f[i0], v[i0], vm[i0]

    hist = dict(melhor_f=[], media_f=[], viol=[], frac_fact=[], ncal=[], pop=[]) \
        if historico else None

    def registrar():
        if hist is None:
            return
        lider = _ordem(f, v, vm, _eps(t, T, eps0, p))[0]  # melhor sob o epsilon vigente
        hist["melhor_f"].append(f[lider])
        hist["media_f"].append(float(f.mean()))
        hist["viol"].append(v[lider])
        hist["frac_fact"].append(float(np.mean(vm <= eps_min)))
        hist["ncal"].append(usadas)
        hist["pop"].append(X.copy())

    t = 0
    registrar()
    while usadas < orc:                      # unico laco: geracoes
        eps = _eps(t, T, eps0, p)
        ordem = _ordem(f, v, vm, eps)
        rank = np.empty(npop, dtype=int)
        rank[ordem] = np.arange(npop)
        # escalonamento: ranking linear, s em [2-sp, sp]
        s = (2.0 - sp) + 2.0 * (sp - 1.0) * (npop - 1 - rank) / max(npop - 1, 1)

        m = int(min(n_filhos_pad, orc - usadas))

        # --- selecao: torneio binario estocastico (2m torneios) -------------
        cand = rng.integers(0, npop, size=(2, m, 2))
        a, b = cand[..., 0], cand[..., 1]
        vence_a = rng.random(a.shape) < s[a] / (s[a] + s[b])
        pais = np.where(vence_a, a, b)
        PA, PB = X[pais[0]], X[pais[1]]

        # --- cruzamento BLX-alpha (filho = PA + u (PB - PA), u em [-a, 1+a]) -
        u = rng.uniform(-p["alpha"], 1.0 + p["alpha"], (m, nvar))
        C = PA + u * (PB - PA)
        C = np.where((rng.random(m) < p["pc"])[:, None], C, PA)

        # --- mutacao nao uniforme de Michalewicz -----------------------------
        r = rng.random((m, nvar))
        passo = 1.0 - r ** (max(0.0, 1.0 - t / T) ** p["b"])
        sobe = rng.random((m, nvar)) < 0.5
        delta = np.where(sobe, (UB - C) * passo, -(C - LB) * passo)
        C = np.where(rng.random((m, nvar)) < p["pm"], C + delta, C)

        C = _refletir(C)

        # --- avaliacao (conta no orcamento) ----------------------------------
        fC = objetivo(C)
        vC, vmC = _violacao(C, soma)
        usadas += m

        # melhor ja visto
        k = _ordem(fC, vC, vmC, eps_min)[0]
        if (vC[k] if vmC[k] > eps_min else 0.0, fC[k]) < \
           (best_v if best_vm > eps_min else 0.0, best_f):
            best_x, best_f, best_v, best_vm = C[k].copy(), fC[k], vC[k], vmC[k]

        # --- nova populacao: elites + filhos (ultima geracao: trunca a uniao) -
        t += 1
        eps_novo = _eps(t, T, eps0, p)
        if m == n_filhos_pad:
            el = ordem[:ne]
            X = np.vstack([X[el], C])
            f = np.concatenate([f[el], fC])
            v = np.concatenate([v[el], vC])
            vm = np.concatenate([vm[el], vmC])
        else:
            XU = np.vstack([X, C])
            fU = np.concatenate([f, fC])
            vU = np.concatenate([v, vC])
            vmU = np.concatenate([vm, vmC])
            sel = _ordem(fU, vU, vmU, eps_novo)[:npop]
            X, f, v, vm = XU[sel], fU[sel], vU[sel], vmU[sel]
        registrar()

    x, fx = best_x, best_f
    if orc < ncal:                                  # refino final (1 avaliacao)
        xp = _polir(x)[None, :]
        fp = objetivo(xp)
        usadas += 1
        if _violacao(xp)[0][0] <= best_v:           # so aceita se nao piorar a violacao
            x, fx = xp[0], fp[0]
    best_f = fx
    g = restr_g(x)[0]
    h = restr_h(x)[0]
    if not historico:
        return x, float(best_f), g, h

    out = dict(zip(hist.keys(), map(np.asarray, hist.values())))
    out["ncal_usadas"] = int(usadas)
    return x, float(best_f), g, h, out
