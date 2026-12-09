# Plano — Trabalho 2 (Algoritmo Genético, Rastrigin com restrições)

## Decisões de projeto

| Componente | Escolha | Por quê |
|---|---|---|
| Representação | vetor real, população `(npop, nvar)` | exigido |
| Seleção (*) | torneio binário **estocástico**: `P(i vence) = s_i/(s_i+s_j)` | variante diferente da de aula; mantém pressão suave e diversidade |
| Escalonamento | **ranking linear** (pressão `sp`) sobre a ordem de Deb | independe da escala de f e da violação |
| Restrições | **regras de Deb com ε-restrição** (ε decresce até 1e-4) | o viável são pontos isolados; penalidade estática não guia a busca. Com ε grande no início, f já atua; ao final exige-se viabilidade estrita |
| Cruzamento (*) | **BLX-α** gene a gene | recombina variáveis independentes, o que é natural num problema separável |
| Mutação (*) | **não uniforme de Michalewicz** | passo grande no início e refino fino no fim, necessário para `|h| ≤ 1e-4` (≈1,8e-5 em x) |
| Elitismo | os `n_elite` melhores passam sem reavaliação | exigido; não gasta orçamento |
| Limites | reflexão (+ corte de segurança) | exigido |
| Orçamento | população inicial conta; última geração gera só o que sobra | `ncal` nunca é ultrapassado |
| Aleatoriedade | só `np.random.default_rng(seed)` | reprodutibilidade |

## Etapas

1. Repositório, ambiente (`.venv`), plano. **(feito)**
2. `ga_grupo.py`: `objetivo`, `restr_g`, `restr_h`, `ga(...)`, tudo vetorizado.
3. `test_ga.py` (pytest): ótimo conhecido, formas, orçamento, reprodutibilidade, limites, ausência de `for` sobre indivíduos.
4. Calibração dos padrões (`npop`, `pc`, `pm`, `alpha`, `b`, ε) com seeds **fora** de 0–29 (100+), para não calibrar nas seeds do relatório.
5. `experimentos.py`: 30 execuções por nvar ∈ {2, 5, 10}, tabela e gráficos G1–G3.
6. Conferir critérios (≥60% / ≥30% / bônus ≥20% em nvar=10).
7. `relatorio.pdf` (até 6 páginas) e `.zip` final.

## Riscos

- Armadilhas `xᵢ = −1/3 + k`, `k ≠ 0`: a diferença de f entre elas é pequena (≈0,33 por variável), então a seleção precisa de pressão suficiente sem perder diversidade.
- nvar=10: todos os 10 genes precisam cair em k=0 ao mesmo tempo; é a parte mais difícil.
