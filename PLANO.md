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
| Refino final | 5 passos de Newton em `h_i=0` no melhor indivíduo (1 avaliação reservada do orçamento) | a mutação aleatória não chega a ~1e-6 em x; sem isso 0/30 execuções ficavam com `|h|≤1e-4` para nvar=5 e 10 |
| Elitismo | os `n_elite` melhores passam sem reavaliação | exigido; não gasta orçamento |
| Limites | reflexão (+ corte de segurança) | exigido |
| Orçamento | população inicial conta; última geração gera só o que sobra | `ncal` nunca é ultrapassado |
| Aleatoriedade | só `np.random.default_rng(seed)` | reprodutibilidade |

## Etapas

1. Repositório, ambiente (`.venv`), plano. **(feito)**
2. `ga_grupo.py`: `objetivo`, `restr_g`, `restr_h`, `ga(...)`, tudo vetorizado. **(feito)**
3. `test_ga.py` (pytest): ótimo conhecido, formas, orçamento, reprodutibilidade, limites, ausência de `for`. **(feito, 21 testes)**
4. Calibração com seeds 100+ (`calibracao.py`). **(feito)**
5. `experimentos.py`: 30 execuções por nvar, tabela e gráficos G1–G3. **(feito; saída em `resultados/`)**
6. Critérios (≥60% / ≥30% / bônus ≥20%): **atingidos** (80% / 80% / 63,3% nas seeds 0–29).
7. `relatorio.pdf` (até 6 páginas, com nomes) e `.zip` final. **(pendente)**

## Riscos

- Armadilhas `xᵢ = −1/3 + k`, `k ≠ 0`: a diferença de f entre elas é pequena (≈0,33 por variável), então a seleção precisa de pressão suficiente sem perder diversidade.
- nvar=10: todos os 10 genes precisam cair em k=0 ao mesmo tempo; é a parte mais difícil.
