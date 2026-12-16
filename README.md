# automata-extensions

Extension de la bibliothèque [automata-lib](https://github.com/caleb531/automata) de Caleb Evans (licence MIT), inspirée du logiciel [AUDE](https://aude.imag.fr/). Projet de l'UE INF352.

Les classes `ExtendedDFA` et `ExtendedNFA` héritent de `DFA` et `NFA` : tout ce que fait automata-lib reste disponible, avec des méthodes en plus. La bibliothèque d'origine n'est pas modifiée.

## Installation
Python 3.10 ou plus.

```
git clone https://github.com/rose.loan2006-del/automata-extensions.git
cd automata-extensions
python -m pip install -e .
```

## Exemple rapide
```python
from automata_extensions.regex import parse

dfa = parse("(a|b)*abb").to_dfa()   # DFA construit par dérivées
dfa.print_trace("aabb")             # lecture pas à pas
print(dfa.is_minimal())             # True
print(dfa.to_regex_arden())         # retour vers une expression
print(dfa.to_grammar())             # grammaire régulière
dfa.save_image("mon_automate")      # image (Graphviz requis)
```

## Fonctionnalités

| Thème | Méthodes |
|---|---|
| Exécution | `trace`, `print_trace` |
| Complétion | `is_complete`, `complete`, `complemented` |
| États utiles | `accessible_states`, `coaccessible_states`, `useful_states`, `trim` |
| Transformations | `determinize`, `without_epsilon`, `minimized`, `is_minimal` |
| Comparaison | `distinguishing_word`, `is_equivalent`, `is_included_in` |
| États équivalents | `equivalence_classes`, `are_equivalent_states`, `states_distinguishing_word` |
| Graphe | `successors`, `predecessors`, `bfs_order`, `dfs_order`, `strongly_connected_components`, `is_infinite`, `shortest_word` |
| Langage | `mirror`, `is_prefix_closed`, `quotient_left`, `quotient_right` |
| Export | `to_dot`, `save_image` |
| Expressions régulières | `to_regex_arden`, et le module `regex` (`parse`, `derivative`, `matches`, `to_dfa`) |
| Grammaires | `to_grammar`, `from_grammar` |

Hérité d'automata-lib : `from_regex`, produit (`&`, `|`), `isempty`, `isfinite`. La déterminisation et la minimisation reposent sur ses algorithmes.

## Organisation
```
automata_extensions/
├── regex.py          dérivées de Brzozowski
└── fa/
    ├── dfa.py, nfa.py    classes étendues
    └── mixins/           un fichier par thème
tests/                    tests pytest
demo.py … demo12.py       un exemple par fonctionnalité
DOCUMENTATION.pdf         documentation de chaque fonction
```

## Tests
```
python -m pytest
```

## Licence et crédits
Licence MIT (voir `LICENSE`). Construit sur automata-lib, © Caleb Evans.
Projet réalisé avec l'aide d'une IA, comme le sujet le prévoit.