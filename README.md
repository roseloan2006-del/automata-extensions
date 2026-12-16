# automata-extensions

Extension de la bibliothèque [automata-lib](https://github.com/caleb531/automata) 9.2.0 pour manipuler les automates finis : accessibilité, minimisation, déterminisation, comparaison de langages, expressions régulières, grammaires et dessin. Projet INF352 « Automates et langages ».

**Auteur : <ROSE LOAN>** ·

L'extension **ne modifie pas automata-lib** : elle hérite de ses classes `DFA` et `NFA`. Les nouveaux automates (`ExtendedDFA`, `ExtendedNFA`) se construisent comme les originaux et gardent toutes leurs méthodes. Ils sont **immuables** : une méthode qui transforme un automate renvoie un nouvel automate.

## Installation

Python 3.10 ou plus récent.

```bash
git clone <ADRESSE DU DÉPÔT>
cd automata-extensions
pip install -e .          # installe aussi automata-lib 9.2.0
```

Pour développer (ajoute pytest, pycodestyle et pyflakes) :

```bash
pip install -e ".[dev]"
```

Pour dessiner les automates en PNG, SVG ou PDF, installez [Graphviz](https://graphviz.org/download/) et vérifiez que la commande `dot` fonctionne dans un terminal. Pour compiler le TikZ, il faut une distribution LaTeX (MiKTeX, TeX Live). Sans ces outils, tout le reste fonctionne.

## Exemple

```python
from automata_extensions.fa import ExtendedNFA

# Mots sur {a, b} qui finissent par « abb »
nfa = ExtendedNFA.from_regex("(a|b)*abb", input_symbols={"a", "b"})

dfa = nfa.determinize().minimized()        # DFA minimal
print(len(dfa.states), dfa.is_minimal())   # 4 True
print(dfa.accepts_input("aabb"))           # True
print(dfa.shortest_word())                 # abb
print(dfa.is_equivalent(nfa.determinize()))  # True

dfa.print_trace("abb")
# départ : 0
# lit a -> 1
# lit b -> 3
# lit b -> 4
# accepté

dfa.save_image("mon_automate", "svg")      # dessin (demande Graphviz)
print(dfa.to_tikz())                       # code TikZ pour LaTeX
```

## Fonctionnalités

Plus de **70 fonctions**, chacune documentée avec sa complexité et un exemple dans [DOCUMENTATION.pdf](DOCUMENTATION.pdf) (version Markdown : [DOCUMENTATION.md](DOCUMENTATION.md)).

| Thème | Fonctions principales |
|---|---|
| Exécution | `trace`, `print_trace` |
| Complétion, complément | `is_complete`, `complete`, `complemented` |
| Accessibilité, émondage | `accessible_states`, `coaccessible_states`, `useful_states`, `trim`, `is_trim`, `reachable_from` |
| ε-transitions, déterminisation | `epsilon_closure`, `without_epsilon`, `determinize`, `is_deterministic` |
| Minimisation | `minimized` (Moore), `brzozowski_minimized`, `is_minimal` |
| États équivalents | `equivalence_classes`, `are_equivalent_states`, `distinguishable_pairs`, `states_distinguishing_word` |
| Comparaison de langages | `is_equivalent`, `is_included_in`, `is_disjoint_from`, `is_universal`, `is_isomorphic_to`, `distinguishing_word` |
| Graphe | `bfs_order`, `dfs_order`, `dfs_order_recursive`, `strongly_connected_components`, `has_cycle`, `has_cycle_from`, `successors`, `predecessors` |
| Langage | `is_empty`, `is_finite`, `is_infinite`, `shortest_word`, `is_prefix_closed`, `quotient_left`, `quotient_right` |
| Opérations | `concatenate`, `kleene_star`, `reverse`, `mirror` (+ union, intersection, différence d'automata-lib) |
| Sous-automate | `sub_automaton` |
| Automate → expression régulière | `to_regex`, `to_regex_arden` (lemme d'Arden) |
| Expressions régulières | `parse`, dérivées de Brzozowski (`derivative`, `matches`, `to_dfa`) |
| Grammaires régulières | `to_grammar`, `from_grammar` |
| Dessin et export | `to_dot`, `save_image` (PNG, SVG, PDF), `to_tikz`, `save_tikz` |

## Architecture

Chaque famille d'algorithmes est un *mixin* (une classe qui ne contient que des méthodes), dans `automata_extensions/fa/mixins/`. `ExtendedFA` regroupe ceux qui servent à tous les automates, `ExtendedDFA` et `ExtendedNFA` ajoutent les leurs.

![Hiérarchie des classes](docs/images/architecture.png)

```
automata_extensions/
├── fa/
│   ├── base.py          ExtendedFA
│   ├── dfa.py           ExtendedDFA
│   ├── nfa.py           ExtendedNFA
│   └── mixins/          un fichier par famille d'algorithmes
└── regex.py             expressions régulières et dérivées
tests/                   un fichier de tests par famille
docs/images/             schémas de la documentation
```

## Tests et qualité

```bash
python -m pytest -q                                                   # 182 tests
python -m pycodestyle --max-line-length=79 automata_extensions tests  # PEP 8
python -m pyflakes automata_extensions tests
```

Chaque algorithme est testé sur : le cas minimal, le cas classique, un cas limite (automate incomplet), le langage vide, un état inaccessible, un état puits et plusieurs composantes connexes. Les algorithmes ont aussi été comparés à des vérifications indépendantes sur des milliers d'automates aléatoires.

## Licence

MIT, voir [LICENSE](LICENSE). Ce projet s'appuie sur [automata-lib](https://github.com/caleb531/automata), © Caleb Evans, également sous licence MIT.
