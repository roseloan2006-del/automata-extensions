# automata_extensions (version vidéo)

Il contient une extension de la bibliothèque Python [automata-lib](https://github.com/caleb531/automata) 9.2.0 (sans la modifier) pour manipuler des automates finis, un peu comme on peut le faire avec AUDE.

## Installation

Il faut Python 3 (testé avec Python 3.14) et `git`.

```bash
git clone <https://github.com/roseloan2006-del/automata-extensions>
cd <automata-extensions>
pip install -r requirements.txt
```

## Suivre la vidéo

Toutes les commandes de la vidéo sont dans `examples/demo_video.py`, avec les automates utilisés (`pair`, `sale`, `arbre`, `redondant`, `nfa_eps`…). Pour les essayer vous-même :

```bash
python -i examples/demo_video.py
```

Puis, au prompt `>>>` :

```python
>>> sorted(sale.useful_states())
['0', '1']
```

Si vous modifiez `demo_video.py`, quittez Python avec `exit()` et relancez la commande : le fichier n'est lu qu'au démarrage.

## Arborescence du projet

```

.
├── .gitignore
├── README.md
├── LICENSE
├── requirements.txt
├── examples/
│   └── demo_video.py            # les automates et commandes de la vidéo
├── automata_extensions/
│   ├── __init__.py
│   ├── regex.py                 # expressions régulières, dérivées, Thompson
│   └── fa/
│       ├── __init__.py
│       ├── _types.py            # types communs
│       ├── base.py              # ExtendedFA : ce qui est commun à tous les automates
│       ├── dfa.py               # ExtendedDFA : automates déterministes
│       ├── nfa.py               # ExtendedNFA : automates non déterministes
│       ├── gnfa.py              # ExtendedGNFA : automates généralisés
│       └── mixins/              # un fichier par famille d'algorithmes
│           ├── accessibility.py
│           ├── graph.py
│           ├── execution.py
│           ├── completion.py
│           ├── product.py
│           ├── comparison.py
│           ├── equivalence.py
│           ├── minimization.py
│           ├── determinization.py
│           ├── elimination.py
│           └── arden.py
└── tests/                       # un fichier de tests par mixin
    ├── conftest.py              # automates partagés par les tests
    ├── test_accessibility.py
    ├── test_graph.py
    ├── test_execution.py
    ├── test_completion.py
    ├── test_product.py
    ├── test_comparison.py
    ├── test_equivalence.py
    ├── test_minimization.py
    ├── test_determinization.py
    ├── test_gnfa.py
    ├── test_elimination.py
    ├── test_arden.py
    ├── test_regex.py
    ├── test_thompson.py
    └── test_subautomaton.py
```

Les mixins de ExtendedFA (base.py) servent à tous les automates : accessibilité, graphe, exécution, élimination d'états, Arden. Ceux de ExtendedDFA (dfa.py) sont réservés aux automates déterministes : complétion, produit, comparaison, équivalence, minimisation. Celui de ExtendedNFA (nfa.py) est la déterminisation.

## Ce que contient le code

Les classes `ExtendedDFA`, `ExtendedNFA` et `ExtendedGNFA` héritent de celles d'automata-lib. Les algorithmes sont rangés dans des petits fichiers, appelés mixins, dans `automata_extensions/fa/mixins/`. Les expressions régulières sont dans `automata_extensions/regex.py`.

| Fichier | Ce qu'il fait | Méthodes principales |
|---|---|---|
| `accessibility.py` | états accessibles, coaccessibles, utiles | `accessible_states`, `coaccessible_states`, `useful_states`, `is_trim`, `trim` |
| `graph.py` | parcours et propriétés du graphe | `dfs_order`, `bfs_order`, `has_cycle`, `is_finite`, `shortest_word` |
| `execution.py` | lecture d'un mot pas à pas | `print_trace`, `run`, `trace` |
| `completion.py` | complétion et complémentaire (DFA) | `complete`, `complemented` |
| `product.py` | produit cartésien (DFA) | `product` |
| `comparison.py` | comparaison de langages (DFA) | `is_equivalent`, `is_included_in`, `distinguishing_word` |
| `equivalence.py` | états équivalents, algorithme de Moore (DFA) | `equivalence_classes`, `are_equivalent_states` |
| `minimization.py` | minimisation (DFA) | `minimize`, `brzozowski_minimized` |
| `determinization.py` | ε-fermeture et déterminisation (NFA) | `epsilon_closure`, `without_epsilon`, `determinize` |
| `gnfa.py` et `elimination.py` | de l'automate à l'expression régulière, par élimination d'états | `ExtendedGNFA.from_automaton`, `to_regex_elimination` |
| `arden.py` | de l'automate à l'expression régulière, par le lemme d'Arden | `equation_system`, `to_regex_arden`, `to_regex` |
| `regex.py` | expressions régulières, dérivées, constructions de Thompson | `parse`, `derivative`, `matches`, `to_dfa`, `to_nfa` |

## Tests

```bash
python -m pytest -q
```

## Licence

Licence MIT, qui conserve le nom de l'auteur de la bibliothèque d'origine, automata-lib. Voir le fichier `LICENSE`.
