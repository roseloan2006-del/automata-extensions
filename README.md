# automata-extensions

Extension de la bibliothèque [automata-lib](https://github.com/caleb531/automata) 9.2.0 pour manipuler les automates finis : accessibilité, minimisation, déterminisation, comparaison de langages, expressions régulières, grammaires, monoïde syntaxique, dessin et animation. Projet INF352 « Automates et langages ».

**Auteur : <ROSE LOAN>** ·

L'extension **ne modifie pas automata-lib** : elle hérite de ses classes `DFA`, `NFA` et `GNFA`. Les nouveaux automates (`ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA`) se construisent comme les originaux et gardent toutes leurs méthodes. Ils sont **immuables** : une méthode qui transforme un automate renvoie un nouvel automate.

Les **62 algorithmes** des trois niveaux du cahier des charges sont couverts. Le tableau de correspondance (algorithme → fonction) est dans la section 7 de [DOCUMENTATION.pdf](DOCUMENTATION.pdf).

## Installation

Python 3.10 ou plus récent.

```bash
git clone <https://github.com/roseloan2006-del/automata-extensions>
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
from automata_extensions.regex import parse

# Mots sur {a, b} qui finissent par « abb »
nfa = ExtendedNFA.from_regex("(a|b)*abb", input_symbols={"a", "b"})

dfa = nfa.determinize().minimized()          # DFA minimal
print(len(dfa.states), dfa.is_minimal())     # 4 True
print(dfa.accepts_input("aabb"))             # True
print(dfa.shortest_word())                   # abb
print(dfa.is_equivalent(nfa.determinize()))  # True

dfa.print_trace("abb")
# départ : 0
# lit a -> 1
# lit b -> 3
# lit b -> 4
# accepté

print(dfa.to_regex())                        # expression régulière équivalente
print(dfa.derivation("abb"))                 # dérivation dans la grammaire
dfa.animate("abb", "animation.html")         # page HTML animée (ouvrir dans un navigateur)
dfa.save_image("mon_automate", "svg")        # dessin (demande Graphviz)
print(dfa.to_tikz())                         # code TikZ pour LaTeX

# Expressions régulières : dérivées de Brzozowski et construction de Thompson
r = parse("(a|b)*abb")
print(r.derivative("a"))
print(len(r.to_nfa().states), len(r.to_dfa().states))
```

D'autres exemples exécutables sont dans [examples/exemples.py](examples/exemples.py).

## Fonctionnalités

**Plus de 100 fonctions**, chacune documentée avec sa complexité et un exemple dans [DOCUMENTATION.pdf](DOCUMENTATION.pdf) (version Markdown : [DOCUMENTATION.md](DOCUMENTATION.md)).

| Thème | Fonctions principales |
|---|---|
| Exécution | `trace`, `run`, `print_trace`, `animate` (page HTML animée) |
| Complétion, complément | `is_complete`, `complete`, `complemented` |
| Accessibilité, émondage | `accessible_states`, `coaccessible_states`, `useful_states`, `trim`, `is_trim`, `reachable_from` |
| ε-transitions, déterminisation | `epsilon_closure`, `without_epsilon`, `determinize`, `is_deterministic` |
| Minimisation | `minimized` (Moore), `brzozowski_minimized`, `is_minimal` |
| États équivalents | `equivalence_classes`, `are_equivalent_states`, `distinguishable_pairs`, `states_distinguishing_word` |
| Comparaison de langages | `is_equivalent`, `is_included_in`, `is_disjoint_from`, `is_universal`, `is_isomorphic_to`, `distinguishing_word` |
| Graphe | `bfs_order`, `dfs_order`, `dfs_order_recursive`, `strongly_connected_components`, `has_cycle`, `has_cycle_from`, `successors`, `predecessors` |
| Langage | `is_empty`, `is_finite`, `is_infinite`, `shortest_word`, `is_prefix_closed`, `prefix_closed_sublanguage`, `quotient_left`, `quotient_right` |
| Opérations | `concatenate`, `kleene_star`, `reverse`, `mirror`, `product`, `shuffle` (+ union, intersection, différence d'automata-lib) |
| Sous-automate | `sub_automaton` |
| Automate → expression régulière | `to_regex` (Arden ou élimination d'états), `to_regex_arden`, `to_regex_elimination`, `solve_arden`, `equation_system`, `ExtendedGNFA` |
| Expressions régulières | `parse`, dérivées de Brzozowski (`derivative`, `matches`), `to_nfa` (Thompson), `to_dfa` |
| Grammaires régulières | `to_grammar`, `from_grammar`, `derivation`, `derivation_tree` |
| Objets algébriques | `nerode_classes`, `residual_automaton`, `find_morphism`, `syntactic_monoid`, `is_aperiodic` |
| Dessin et export | `to_dot`, `save_image` (PNG, SVG, PDF), `to_tikz`, `save_tikz` |

## Architecture

Chaque famille d'algorithmes est un *mixin* (une classe qui ne contient que des méthodes), dans `automata_extensions/fa/mixins/`. `ExtendedFA` regroupe ceux qui servent à tous les automates, `ExtendedDFA`, `ExtendedNFA` et `ExtendedGNFA` ajoutent les leurs.

![Hiérarchie des classes](docs/images/architecture.png)

```
automata_extensions/
├── fa/
│   ├── base.py          ExtendedFA
│   ├── dfa.py           ExtendedDFA
│   ├── nfa.py           ExtendedNFA
│   ├── gnfa.py          ExtendedGNFA
│   └── mixins/          un fichier par famille d'algorithmes
└── regex.py             expressions régulières, dérivées, Thompson
tests/                   un fichier de tests par famille
docs/images/             schémas de la documentation
README.md
LICENCE
```

## Tests et qualité

```bash
python -m pytest -q                                                   # 274 tests
python -m pycodestyle --max-line-length=79 automata_extensions tests  # PEP 8
python -m pyflakes automata_extensions tests
```

Chaque algorithme est testé sur : le cas minimal, le cas classique, un cas limite (automate incomplet), le langage vide, un état inaccessible, un état puits et plusieurs composantes connexes. Les algorithmes ont aussi été comparés à des vérifications indépendantes sur des milliers d'automates aléatoires.

## Licence

MIT, voir [LICENSE](LICENSE). Ce projet s'appuie sur [automata-lib](https://github.com/caleb531/automata), © Caleb Evans, également sous licence MIT.
