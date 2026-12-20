# automata-extensions — Documentation

Extension de la bibliothèque [automata-lib](https://github.com/caleb531/automata) (version 9.2.0), réalisée pour le projet INF352 « Automates et langages ». Elle ajoute aux automates finis (`DFA`, `NFA` et `GNFA`) les algorithmes classiques du cours — accessibilité, minimisation, déterminisation, comparaison de langages, expressions régulières, grammaires, monoïde syntaxique, dessin et animation — **sans modifier une seule ligne d'automata-lib**.

Ce document décrit chaque fonction avec sa complexité et un exemple minimal dont la sortie a été obtenue en exécutant le code.

**Sommaire**

1. Installation
2. Principes de conception
3. Architecture
4. Automates d'exemple
5. Référence des fonctions
6. Ce que fournit déjà automata-lib
7. Correspondance avec le cahier des charges
8. Tableau des complexités
9. Tests et qualité

# 1. Installation

Python 3.10 ou plus récent est nécessaire.

```bash
git clone <adresse du dépôt>
cd automata-extensions
pip install -e .          # utilisation
pip install -e ".[dev]"   # développement : ajoute pytest, pycodestyle, pyflakes
```

La commande `pip install -e .` installe aussi `automata-lib==9.2.0`. Pour les dessins en PNG, SVG ou PDF, il faut en plus installer [Graphviz](https://graphviz.org/download/) et vérifier que la commande `dot` est dans le `PATH`. Sans Graphviz, `save_image` écrit quand même le fichier `.dot`. Pour compiler les fichiers TikZ, il faut une distribution LaTeX (MiKTeX, TeX Live).

```python
from automata_extensions.fa import ExtendedDFA, ExtendedNFA, ExtendedGNFA
```

`ExtendedDFA` et `ExtendedNFA` se construisent **exactement comme** `DFA` et `NFA` d'automata-lib (mêmes arguments), et gardent toutes leurs méthodes.

# 2. Principes de conception

- **Aucune modification d'automata-lib** : on hérite de ses classes, on ne les modifie pas.
- **Automates immuables** : aucune méthode ne modifie l'automate sur lequel elle est appelée. Chaque méthode qui transforme un automate (`complete`, `minimized`, `trim`...) **renvoie un nouvel automate**.
- **Typage** : toutes les méthodes sont annotées (`typing`), et les ensembles renvoyés sont des `frozenset`.
- **Docstrings** : chaque fonction a une docstring au format numpy (Parameters, Returns, Raises, Complexity), qui est la source de ce document.
- **PEP 8** : le code est vérifié avec `pycodestyle` et `pyflakes`.
- **Un fichier par thème** : chaque famille d'algorithmes est un *mixin* dans `automata_extensions/fa/mixins/`, avec son fichier de tests dans `tests/`.

# 3. Architecture

Chaque famille d'algorithmes est un *mixin* : une petite classe qui ne contient que des méthodes. `ExtendedFA` regroupe ceux qui fonctionnent sur tous les automates ; `ExtendedDFA` et `ExtendedNFA` ajoutent ceux qui dépendent du déterminisme ou des ε-transitions.

![Hiérarchie des classes](docs/images/architecture.png)

*Les cases grises sont les classes d'automata-lib, inchangées.*

| Fichier | Contenu |
|---|---|
| `fa/base.py` | `ExtendedFA` et `sub_automaton` |
| `fa/dfa.py`, `fa/nfa.py`, `fa/gnfa.py` | `ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA` |
| `fa/mixins/execution.py` | `trace`, `run`, `print_trace` |
| `fa/mixins/animation.py` | `animate` (page HTML) |
| `fa/mixins/accessibility.py` | accessibilité, coaccessibilité, émondage |
| `fa/mixins/graph.py` | parcours, cycles, composantes connexes, mots courts |
| `fa/mixins/reverse.py` | `mirror` |
| `fa/mixins/shuffle.py` | `shuffle` |
| `fa/mixins/arden.py` | lemme d'Arden, système d'équations, regex par Arden |
| `fa/mixins/elimination.py` | regex par élimination d'états |
| `fa/mixins/derivation.py` | chemin acceptant, dérivations, arbres de dérivation |
| `fa/mixins/grammar.py` | automate ↔ grammaire régulière |
| `fa/mixins/export.py` | DOT, PNG, SVG, PDF, TikZ |
| `fa/mixins/completion.py` | `is_complete`, `complete`, `complemented` |
| `fa/mixins/determinization.py` | ε-fermeture, `determinize`, `without_epsilon` |
| `fa/mixins/minimization.py` | `minimized`, `is_minimal`, `brzozowski_minimized` |
| `fa/mixins/equivalence.py` | classes d'états équivalents |
| `fa/mixins/comparison.py` | équivalence, inclusion, disjonction, isomorphisme |
| `fa/mixins/language.py` | préfixe-clos, quotients |
| `fa/mixins/operations.py` | concaténation, étoile, miroir déterminisé |
| `fa/mixins/product.py` | produit cartésien |
| `fa/mixins/nerode.py` | classes de Myhill–Nerode |
| `fa/mixins/residual.py` | automate résiduel |
| `fa/mixins/morphism.py` | morphismes d'automates |
| `fa/mixins/monoid.py` | monoïde syntaxique |
| `regex.py` | expressions régulières, dérivées de Brzozowski, Thompson |

# 4. Automates d'exemple

Tous les exemples de la section 5 utilisent les six automates ci-dessous. **Copiez ce bloc une fois**, puis chaque exemple peut être exécuté à la suite.


```{.python .long}
from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.regex import parse

# DFA complet : mots avec un nombre pair de « a »
pair = ExtendedDFA(
    states={"pair", "impair"},
    input_symbols={"a", "b"},
    transitions={
        "pair": {"a": "impair", "b": "pair"},
        "impair": {"a": "pair", "b": "impair"},
    },
    initial_state="pair",
    final_states={"pair"},
)

# DFA incomplet : accepte seulement « ab »
ab = ExtendedDFA(
    states={"0", "1", "2"},
    input_symbols={"a", "b"},
    transitions={"0": {"a": "1"}, "1": {"b": "2"}, "2": {}},
    initial_state="0",
    final_states={"2"},
    allow_partial=True,
)

# DFA avec un état inaccessible (isole) et un puits (mort)
sale = ExtendedDFA(
    states={"0", "1", "mort", "isole"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": "1", "b": "mort"},
        "1": {"a": "1", "b": "1"},
        "mort": {"a": "mort", "b": "mort"},
        "isole": {"a": "1", "b": "1"},
    },
    initial_state="0",
    final_states={"1"},
)

# DFA non minimal : les états 1 et 2 sont équivalents
redondant = ExtendedDFA(
    states={"0", "1", "2", "3"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": "1", "b": "2"},
        "1": {"a": "3", "b": "3"},
        "2": {"a": "3", "b": "3"},
        "3": {"a": "3", "b": "3"},
    },
    initial_state="0",
    final_states={"1", "2"},
)

# NFA avec ε-transition : mots qui finissent par « a »
nfa_eps = ExtendedNFA(
    states={"i", "p", "q"},
    input_symbols={"a", "b"},
    transitions={"i": {"": {"p"}}, "p": {"a": {"p", "q"}, "b": {"p"}}},
    initial_state="i",
    final_states={"q"},
)

# DFA du langage « a* puis b* » (trois composantes connexes)
a_puis_b = ExtendedDFA(
    states={"A", "B", "C"},
    input_symbols={"a", "b"},
    transitions={
        "A": {"a": "A", "b": "B"},
        "B": {"a": "C", "b": "B"},
        "C": {"a": "C", "b": "C"},
    },
    initial_state="A",
    final_states={"A", "B"},
)
```

Les six automates (les états finaux sont en double cercle) :

| `pair` | `ab` |
|---|---|
| ![pair](docs/images/exemple_pair.png) | ![ab](docs/images/exemple_ab.png) |
| Nombre pair de « a » (DFA complet) | Accepte seulement « ab » (DFA incomplet) |

| `sale` | `redondant` |
|---|---|
| ![sale](docs/images/exemple_sale.png) | ![redondant](docs/images/exemple_redondant.png) |
| « isole » est inaccessible, « mort » est un puits | Les états 1 et 2 sont équivalents |

| `nfa_eps` | `a_puis_b` |
|---|---|
| ![nfa_eps](docs/images/exemple_nfa_eps.png) | ![a_puis_b](docs/images/exemple_a_puis_b.png) |
| Mots qui finissent par « a » (avec une ε-transition) | Langage a\*b\* : trois composantes connexes |


# 5. Référence des fonctions

Pour chaque fonction : sa signature, la description, ses paramètres, sa complexité, puis un exemple **exécuté**. La sortie affichée est la sortie réelle du code (les ensembles sont triés avec `sorted` pour que l'affichage soit toujours le même).

## 5.1 Exécution d'un mot

#### `trace`

`trace(word)` — disponible sur : DFA, NFA

Calcule les états traversés en lisant un mot.

**Paramètres**

- `word` *(str)* : Le mot à lire.

**Valeur renvoyée**

- `list` : Les états visités, en commençant par l'état initial. Pour un NFA, chaque élément est un ensemble d'états. La liste s'arrête à la dernière étape possible si le mot est refusé avant sa fin.

**Complexité** : O(|w|) pour un DFA, O(|w| · |Q|²) pour un NFA.

**Exemple**

```python
print(ab.trace("ab"))
print(ab.trace("b"))   # s'arrête : pas de transition
```

Résultat :

```text
['0', '1', '2']
['0']
```

#### `run`

`run(word)` — disponible sur : DFA, NFA

Résume l'exécution d'un mot sur une seule ligne.

**Paramètres**

- `word` *(str)* : Le mot à lire.

**Valeur renvoyée**

- `str` : Les états traversés séparés par « → », suivis de « accepté » ou « refusé ». Exemple : « q0 → q1 → q0 → accepté ».

**Complexité** : Celle de `trace`.

**Exemple**

```python
print(pair.run("aab"))
print(ab.run("ab"))
print(ab.run("b"))
```

Résultat :

```text
pair → impair → pair → pair → accepté
0 → 1 → 2 → accepté
0 → refusé
```

#### `print_trace`

`print_trace(word)` — disponible sur : DFA, NFA

Affiche chaque étape de la lecture d'un mot, puis le verdict.

**Paramètres**

- `word` *(str)* : Le mot à lire.

**Complexité** : Celle de `trace`.

**Exemple**

```python
pair.print_trace("aab")
```

Résultat :

```text
départ : pair
lit a -> impair
lit a -> pair
lit b -> pair
accepté
```

## 5.2 Complétion et complément

#### `is_complete`

`is_complete()` — disponible sur : DFA

Teste si chaque état a une transition pour chaque lettre.

**Valeur renvoyée**

- `bool` : Vrai si l'automate est complet.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
print(pair.is_complete(), ab.is_complete())
```

Résultat :

```text
True False
```

#### `complete`

`complete(sink='puits')` — disponible sur : DFA

Complète l'automate avec un état puits si nécessaire.

Les transitions manquantes mènent à un état non final dont on ne
sort plus. Un automate déjà complet est renvoyé tel quel.

**Paramètres**

- `sink` *(str, optional)* : Nom de l'état puits ajouté.

**Valeur renvoyée**

- `DFA` : Un automate complet qui accepte les mêmes mots.

**Erreurs**

- `ValueError` : Si un état porte déjà le nom du puits.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
c = ab.complete()
print(c.is_complete(), sorted(c.states))
print(ab.is_complete())   # l'original est inchangé
```

Résultat :

```text
True ['0', '1', '2', 'puits']
False
```

![`ab.complete()` : l'état « puits » a été ajouté](docs/images/complete_ab.png)

*`ab.complete()` : l'état « puits » a été ajouté*

#### `complemented`

`complemented()` — disponible sur : DFA

Construit l'automate du langage complémentaire.

On complète d'abord l'automate, puis on échange états finaux et
non finaux. Sans complétion, un mot bloqué faute de transition
resterait refusé par les deux automates.

**Valeur renvoyée**

- `DFA` : Un automate qui accepte exactement les mots refusés.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
c = pair.complemented()
print(pair.accepts_input("aa"), c.accepts_input("aa"))
```

Résultat :

```text
True False
```

![`pair.complemented()` : états finaux et non finaux échangés](docs/images/complemented_pair.png)

*`pair.complemented()` : états finaux et non finaux échangés*

## 5.3 Accessibilité et émondage

#### `accessible_states`

`accessible_states()` — disponible sur : DFA, NFA

Calcule les états atteignables depuis l'état initial.

**Valeur renvoyée**

- `frozenset` : Les états accessibles.

**Complexité** : O(|Q| + |E|), avec |E| le nombre de transitions.

**Références** : Hopcroft, Motwani, Ullman. Introduction to Automata Theory.

**Exemple**

```python
print(sorted(sale.accessible_states()))
```

Résultat :

```text
['0', '1', 'mort']
```

#### `is_accessible`

`is_accessible(state)` — disponible sur : DFA, NFA

Teste si un état est accessible.

**Paramètres**

- `state` *(State)* : L'état à tester.

**Valeur renvoyée**

- `bool` : Vrai si l'état est atteignable depuis l'état initial.

**Erreurs**

- `ValueError` : Si l'état n'appartient pas à l'automate.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sale.is_accessible("1"), sale.is_accessible("isole"))
```

Résultat :

```text
True False
```

#### `reachable_from`

`reachable_from(state)` — disponible sur : DFA, NFA

Calcule les états atteignables depuis un état donné.

**Paramètres**

- `state` *(State)* : L'état de départ, qui fait partie du résultat.

**Valeur renvoyée**

- `frozenset` : Les états atteignables, par un parcours de graphe.

**Erreurs**

- `ValueError` : Si l'état n'appartient pas à l'automate.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sorted(sale.reachable_from("1")))
```

Résultat :

```text
['1']
```

#### `coaccessible_states`

`coaccessible_states()` — disponible sur : DFA, NFA

Calcule les états depuis lesquels on atteint un état final.

On parcourt l'automate à l'envers, à partir des états finaux.

**Valeur renvoyée**

- `frozenset` : Les états coaccessibles.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sorted(sale.coaccessible_states()))
```

Résultat :

```text
['0', '1', 'isole']
```

#### `is_coaccessible`

`is_coaccessible(state)` — disponible sur : DFA, NFA

Teste si un état est coaccessible.

**Paramètres**

- `state` *(State)* : L'état à tester.

**Valeur renvoyée**

- `bool` : Vrai si un état final est atteignable depuis cet état.

**Erreurs**

- `ValueError` : Si l'état n'appartient pas à l'automate.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sale.is_coaccessible("0"), sale.is_coaccessible("mort"))
```

Résultat :

```text
True False
```

#### `useful_states`

`useful_states()` — disponible sur : DFA, NFA

Calcule les états à la fois accessibles et coaccessibles.

**Valeur renvoyée**

- `frozenset` : Les états utiles.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sorted(sale.useful_states()))
```

Résultat :

```text
['0', '1']
```

#### `trim`

`trim()` — disponible sur : DFA, NFA

Émonde l'automate : supprime les états inutiles.

L'état initial est toujours conservé, même si le langage est vide.
Le langage reconnu ne change pas.

**Valeur renvoyée**

- `FA` : Un nouvel automate dont tous les états sont utiles.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
t = sale.trim()
print(sorted(t.states))
print(t.accepts_input("a"))
```

Résultat :

```text
['0', '1']
True
```

![`sale.trim()` : « isole » et « mort » ont disparu](docs/images/trim_sale.png)

*`sale.trim()` : « isole » et « mort » ont disparu*

#### `is_trim`

`is_trim()` — disponible sur : DFA, NFA

Teste si l'automate est émondé.

Un automate au langage vide est émondé s'il se réduit à son état
initial, comme le résultat de `trim`.

**Valeur renvoyée**

- `bool` : Vrai si tous les états sont utiles.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sale.is_trim(), sale.trim().is_trim())
```

Résultat :

```text
False True
```

## 5.4 ε-transitions et déterminisation

#### `epsilon_closure`

`epsilon_closure(state)` — disponible sur : NFA

Calcule l'ε-fermeture d'un état.

**Paramètres**

- `state` *(State)* : L'état de départ, qui fait partie du résultat.

**Valeur renvoyée**

- `frozenset` : Les états atteignables sans lire de lettre.

**Erreurs**

- `ValueError` : Si l'état n'appartient pas à l'automate.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sorted(nfa_eps.epsilon_closure("i")))
```

Résultat :

```text
['i', 'p']
```

#### `epsilon_closure_of_set`

`epsilon_closure_of_set(states)` — disponible sur : NFA

Calcule l'ε-fermeture d'un ensemble d'états.

**Paramètres**

- `states` *(iterable)* : Les états de départ, qui font partie du résultat.

**Valeur renvoyée**

- `frozenset` : Les états atteignables sans lire de lettre.

**Erreurs**

- `ValueError` : Si un état n'appartient pas à l'automate.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sorted(nfa_eps.epsilon_closure_of_set({"i", "q"})))
```

Résultat :

```text
['i', 'p', 'q']
```

#### `is_deterministic`

`is_deterministic()` — disponible sur : DFA, NFA

Teste si l'automate est déterministe.

**Valeur renvoyée**

- `bool` : Toujours vrai pour un DFA.

**Complexité** : O(1)

**Exemple**

```python
print(nfa_eps.is_deterministic(), pair.is_deterministic())
```

Résultat :

```text
False True
```

#### `determinize`

`determinize()` — disponible sur : NFA

Construit un DFA équivalent par la construction des sous-ensembles.

Chaque état du DFA est un ensemble d'états du NFA. Cette méthode
s'appuie sur l'algorithme d'automata-lib.

**Valeur renvoyée**

- `DFA` : Un DFA complet qui accepte les mêmes mots.

**Complexité** : O(2^|Q| · |Σ|) au pire.

**Exemple**

```python
d = nfa_eps.determinize()
print(type(d).__name__, len(d.states))
print(d.accepts_input("aba"), d.accepts_input("ab"))
```

Résultat :

```text
ExtendedDFA 3
True False
```

![`nfa_eps.determinize()`](docs/images/determinize_nfa.png)

*`nfa_eps.determinize()`*

#### `without_epsilon`

`without_epsilon()` — disponible sur : NFA

Construit un NFA équivalent sans ε-transition.

Pour chaque état, on ajoute directement les transitions que son
ε-fermeture permettait. Un état devient final si sa fermeture
contient un état final.

**Valeur renvoyée**

- `NFA` : Un NFA sans ε-transition qui accepte les mêmes mots.

**Complexité** : O(|Q|³ · |Σ|)

**Exemple**

```python
sans = nfa_eps.without_epsilon()
print(any(row.get("") for row in sans.transitions.values()))
print(sans.accepts_input("ba"), sans.accepts_input("ab"))
```

Résultat :

```text
False
True False
```

![`nfa_eps.without_epsilon()` : plus d'ε-transition](docs/images/without_epsilon_nfa.png)

*`nfa_eps.without_epsilon()` : plus d'ε-transition*

## 5.5 Minimisation

#### `minimized`

`minimized()` — disponible sur : DFA

Construit le DFA minimal du même langage.

On complète l'automate, on ne garde que les états accessibles, puis
on fusionne chaque classe d'états équivalents. Chaque classe est
représentée par son plus petit état.

**Valeur renvoyée**

- `DFA` : Le DFA complet minimal, qui accepte les mêmes mots.

**Complexité** : O(|Q|² · |Σ|)

**Exemple**

```python
m = redondant.minimized()
print(len(redondant.states), "->", len(m.states))
print(m.is_minimal())
```

Résultat :

```text
4 -> 3
True
```

![`redondant.minimized()` : les états 1 et 2 sont fusionnés](docs/images/minimized_redondant.png)

*`redondant.minimized()` : les états 1 et 2 sont fusionnés*

#### `is_minimal`

`is_minimal()` — disponible sur : DFA

Teste si l'automate est minimal.

Un automate incomplet est d'abord complété : son état puits compte
comme un état. Il est minimal si tous ses états sont accessibles
et si chaque classe d'équivalence ne contient qu'un seul état.

**Valeur renvoyée**

- `bool` : Vrai si l'automate est minimal.

**Complexité** : O(|Q|² · |Σ|)

**Exemple**

```python
print(redondant.is_minimal(), redondant.minimized().is_minimal())
```

Résultat :

```text
False True
```

#### `brzozowski_minimized`

`brzozowski_minimized()` — disponible sur : DFA

Construit le DFA minimal par l'algorithme de Brzozowski.

On renverse l'automate et on le déterminise, puis on recommence une
seconde fois : le résultat est le DFA minimal complet. Les états du
résultat sont numérotés "0", "1", ... dans l'ordre de découverte.

**Valeur renvoyée**

- `DFA` : Le DFA complet minimal, qui accepte les mêmes mots.

**Complexité** : O(2^|Q| · |Σ|) au pire, à cause des deux déterminisations.

**Références** : Brzozowski, J. A. Canonical regular expressions and minimal state graphs for definite events (1962).

**Exemple**

```python
m = redondant.brzozowski_minimized()
print(len(m.states), m.is_isomorphic_to(redondant.minimized()))
```

Résultat :

```text
3 True
```

## 5.6 États équivalents

#### `equivalence_classes`

`equivalence_classes()` — disponible sur : DFA

Calcule les classes d'états équivalents (Myhill-Nerode).

Deux états sont équivalents si, en lisant n'importe quel mot depuis
l'un ou depuis l'autre, on obtient le même verdict. On part de deux
blocs (états finaux et non finaux), puis on raffine : deux états
d'un même bloc sont séparés dès qu'une lettre les envoie dans des
blocs différents. On s'arrête quand plus rien ne change.

Un automate incomplet est d'abord complété : l'état puits
apparaît alors dans les classes.

**Valeur renvoyée**

- `list of frozenset` : Les classes, triées par leur plus petit état.

**Complexité** : O(|Q|² · |Σ|) : au plus |Q| tours de raffinement.

**Références** : Hopcroft, Motwani, Ullman. Introduction to Automata Theory.

**Exemple**

```python
for classe in redondant.equivalence_classes():
    print(sorted(classe))
```

Résultat :

```text
['0']
['1', '2']
['3']
```

#### `are_equivalent_states`

`are_equivalent_states(p, q)` — disponible sur : DFA

Teste si deux états acceptent les mêmes mots.

**Paramètres**

- `p, q` *(State)* : Les deux états à comparer.

**Valeur renvoyée**

- `bool` : Vrai si aucun mot ne les distingue.

**Erreurs**

- `ValueError` : Si un des états n'appartient pas à l'automate.

**Complexité** : O(|Q|² · |Σ|)

**Exemple**

```python
print(redondant.are_equivalent_states("1", "2"))
print(redondant.are_equivalent_states("0", "1"))
```

Résultat :

```text
True
False
```

#### `states_distinguishing_word`

`states_distinguishing_word(p, q)` — disponible sur : DFA

Cherche le plus court mot qui distingue deux états.

**Paramètres**

- `p, q` *(State)* : Les deux états à comparer.

**Valeur renvoyée**

- `str or None` : Un mot accepté depuis un seul des deux états, ou None si les états sont équivalents.

**Erreurs**

- `ValueError` : Si un des états n'appartient pas à l'automate.

**Complexité** : O(|Q|² · |Σ|) : parcours en largeur des couples d'états.

**Exemple**

```python
print(repr(redondant.states_distinguishing_word("1", "3")))   # mot vide
print(redondant.states_distinguishing_word("1", "2"))
```

Résultat :

```text
''
None
```

#### `distinguishable_pairs`

`distinguishable_pairs()` — disponible sur : DFA

Calcule les couples d'états distinguables.

**Valeur renvoyée**

- `frozenset of frozenset` : Chaque couple {p, q} est un ensemble de deux états qu'un mot au moins sépare, dans l'automate complété.

**Complexité** : O(|Q|² · |Σ|)

**Exemple**

```python
paires = redondant.distinguishable_pairs()
print(len(paires))
print(frozenset({"1", "2"}) in paires)
```

Résultat :

```text
5
False
```

## 5.7 Comparaison de langages

#### `distinguishing_word`

`distinguishing_word(other)` — disponible sur : DFA

Cherche le plus court mot accepté par un seul des deux automates.

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `str or None` : Le mot, ou None si les deux langages sont égaux.

**Erreurs**

- `ValueError` : Si les alphabets sont différents.

**Complexité** : O(|Q1| · |Q2| · |Σ|)

**Exemple**

```python
print(repr(pair.distinguishing_word(pair.complemented())))
print(pair.distinguishing_word(pair))
```

Résultat :

```text
''
None
```

#### `is_equivalent`

`is_equivalent(other)` — disponible sur : DFA

Teste si deux automates acceptent les mêmes mots.

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `bool` : Vrai si les langages sont égaux.

**Complexité** : O(|Q1| · |Q2| · |Σ|)

**Exemple**

```python
print(redondant.is_equivalent(redondant.minimized()))
print(pair.is_equivalent(pair.complemented()))
```

Résultat :

```text
True
False
```

#### `is_included_in`

`is_included_in(other)` — disponible sur : DFA

Teste si le langage de self est inclus dans celui de other.

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `bool` : Vrai si tout mot accepté par self l'est aussi par other.

**Complexité** : O(|Q1| · |Q2| · |Σ|)

**Exemple**

```python
print(ab.is_included_in(a_puis_b))   # « ab » est dans a*b*
print(a_puis_b.is_included_in(ab))
```

Résultat :

```text
True
False
```

#### `is_disjoint_from`

`is_disjoint_from(other)` — disponible sur : DFA

Teste si les deux langages n'ont aucun mot en commun.

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `bool` : Vrai si aucun mot n'est accepté par les deux automates.

**Complexité** : O(|Q1| · |Q2| · |Σ|)

**Exemple**

```python
print(pair.is_disjoint_from(pair.complemented()))
print(pair.is_disjoint_from(pair))
```

Résultat :

```text
True
False
```

#### `is_universal`

`is_universal()` — disponible sur : DFA

Teste si l'automate accepte tous les mots de l'alphabet.

**Valeur renvoyée**

- `bool` : Vrai si tous les états accessibles de l'automate complété sont finaux.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
print(pair.is_universal(), pair.union(pair.complemented()).is_universal())
```

Résultat :

```text
False True
```

#### `is_isomorphic_to`

`is_isomorphic_to(other)` — disponible sur : DFA

Teste si deux automates sont identiques au nom des états près.

On lit les deux automates en parallèle depuis leurs états
initiaux, en associant les états un à un. Seules les parties
accessibles sont comparées.

**Paramètres**

- `other` *(DFA)* : L'autre automate.

**Valeur renvoyée**

- `bool` : Vrai s'il existe une bijection des états accessibles qui respecte l'état initial, les états finaux et les transitions.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
copie = ExtendedDFA(
    states={"x", "y"}, input_symbols={"a", "b"},
    transitions={"x": {"a": "y", "b": "x"}, "y": {"a": "x", "b": "y"}},
    initial_state="x", final_states={"x"},
)
print(pair.is_isomorphic_to(copie))   # mêmes états à un renommage près
```

Résultat :

```text
True
```

## 5.8 Graphe, parcours et cycles

#### `successors`

`successors(state)` — disponible sur : DFA, NFA

Donne les états atteignables en une transition.

**Paramètres**

- `state` *(State)* : L'état de départ.

**Valeur renvoyée**

- `frozenset` : Les états q tels qu'une transition mène de state à q.

**Erreurs**

- `ValueError` : Si l'état n'appartient pas à l'automate.

**Complexité** : O(|E|)

**Exemple**

```python
print(sorted(a_puis_b.successors("A")))
```

Résultat :

```text
['A', 'B']
```

#### `predecessors`

`predecessors(state)` — disponible sur : DFA, NFA

Donne les états qui ont une transition vers state.

**Paramètres**

- `state` *(State)* : L'état d'arrivée.

**Valeur renvoyée**

- `frozenset` : Les états p tels qu'une transition mène de p à state.

**Erreurs**

- `ValueError` : Si l'état n'appartient pas à l'automate.

**Complexité** : O(|E|)

**Exemple**

```python
print(sorted(a_puis_b.predecessors("C")))
```

Résultat :

```text
['B', 'C']
```

#### `bfs_order`

`bfs_order()` — disponible sur : DFA, NFA

Liste les états accessibles dans l'ordre d'un parcours en largeur.

Les transitions sont explorées par lettre croissante : le parcours
est donc toujours le même pour un automate donné.

**Valeur renvoyée**

- `list` : Les états accessibles, de l'état initial vers les plus éloignés.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(a_puis_b.bfs_order())
```

Résultat :

```text
['A', 'B', 'C']
```

#### `dfs_order`

`dfs_order()` — disponible sur : DFA, NFA

Liste les états accessibles dans l'ordre d'un parcours en profondeur.

Version avec une pile explicite : elle ne dépend pas de la limite
de récursion de Python.

**Valeur renvoyée**

- `list` : Les états accessibles, dans l'ordre de première visite.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sale.dfs_order())
```

Résultat :

```text
['0', '1', 'mort']
```

#### `dfs_order_recursive`

`dfs_order_recursive()` — disponible sur : DFA, NFA

Liste les états accessibles par un parcours en profondeur récursif.

Donne le même ordre que `dfs_order`. La récursion est limitée par
la profondeur maximale de Python (environ 1000 états à la suite) :
pour de très grands automates, préférer `dfs_order`.

**Valeur renvoyée**

- `list` : Les états accessibles, dans l'ordre de première visite.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(sale.dfs_order_recursive() == sale.dfs_order())
```

Résultat :

```text
True
```

#### `strongly_connected_components`

`strongly_connected_components()` — disponible sur : DFA, NFA

Calcule les composantes fortement connexes (algorithme de Kosaraju).

Deux états sont dans la même composante s'ils sont atteignables
l'un depuis l'autre. Tous les états sont comptés, accessibles ou
non.

**Valeur renvoyée**

- `list of frozenset` : Les composantes, triées par leur plus petit état.

**Complexité** : O(|Q| + |E|)

**Références** : Sharir, M. A strong-connectivity algorithm and its applications in data flow analysis (1981).

**Exemple**

```python
for c in a_puis_b.strongly_connected_components():
    print(sorted(c))
```

Résultat :

```text
['A']
['B']
['C']
```

#### `has_cycle`

`has_cycle()` — disponible sur : DFA, NFA

Teste si le graphe de l'automate contient un cycle.

Un cycle est un chemin non vide qui revient à son point de départ.
Une boucle sur un seul état en est un. Tous les états sont
considérés, accessibles ou non.

**Valeur renvoyée**

- `bool` : Vrai s'il existe un cycle.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(pair.has_cycle(), ab.has_cycle())
```

Résultat :

```text
True False
```

#### `has_cycle_from`

`has_cycle_from(state)` — disponible sur : DFA, NFA

Teste si un cycle est atteignable depuis un état.

**Paramètres**

- `state` *(State)* : L'état de départ, qui peut lui-même être sur le cycle.

**Valeur renvoyée**

- `bool` : Vrai si un cycle est accessible depuis state.

**Erreurs**

- `ValueError` : Si l'état n'appartient pas à l'automate.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(a_puis_b.has_cycle_from("B"), ab.has_cycle_from("2"))
```

Résultat :

```text
True False
```

#### `is_empty`

`is_empty()` — disponible sur : DFA, NFA

Teste si le langage de l'automate est vide.

**Valeur renvoyée**

- `bool` : Vrai si aucun état final n'est accessible.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(ab.is_empty(), ab.sub_automaton({"0", "1"}).is_empty())
```

Résultat :

```text
False True
```

#### `is_infinite`

`is_infinite()` — disponible sur : DFA, NFA

Teste si le langage contient une infinité de mots.

On ne garde que les états utiles (accessibles et coaccessibles).
Le langage est infini si l'un d'eux est sur un cycle qui lit au
moins une lettre : on peut alors répéter ce cycle sans fin.

**Valeur renvoyée**

- `bool` : Vrai si le langage est infini.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(pair.is_infinite(), ab.is_infinite())
```

Résultat :

```text
True False
```

#### `is_finite`

`is_finite()` — disponible sur : DFA, NFA

Teste si le langage est fini (le langage vide est fini).

**Valeur renvoyée**

- `bool` : Vrai si le langage contient un nombre fini de mots.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(ab.is_finite(), pair.is_finite())
```

Résultat :

```text
True False
```

#### `shortest_word`

`shortest_word()` — disponible sur : DFA, NFA

Cherche le plus court mot accepté (DFA ou NFA).

Parcours en largeur sur les états. Une ε-transition ne coûte rien :
elle passe devant dans la file.

**Valeur renvoyée**

- `str or None` : Le plus court mot accepté, ou None si le langage est vide.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(repr(pair.shortest_word()))
print(ab.shortest_word())
print(ab.sub_automaton({"0", "1"}).shortest_word())
```

Résultat :

```text
''
ab
None
```

## 5.9 Propriétés du langage

#### `is_prefix_closed`

`is_prefix_closed()` — disponible sur : DFA

Teste si le langage est clos par préfixe.

Un langage est clos par préfixe si tout préfixe d'un mot du langage
est aussi dans le langage. C'est le cas quand tous les états utiles
(accessibles et coaccessibles) sont finaux.

**Valeur renvoyée**

- `bool` : Vrai si le langage est clos par préfixe.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(a_puis_b.is_prefix_closed(), ab.is_prefix_closed())
```

Résultat :

```text
True False
```

#### `prefix_closed_sublanguage`

`prefix_closed_sublanguage()` — disponible sur : DFA

Construit le plus grand sous-langage clos par préfixe.

C'est l'ensemble des mots dont **tous** les préfixes (le mot lui
même compris) sont dans le langage. On ne garde que les états
finals atteignables depuis l'état initial en ne passant que par
des états finals : toute transition vers un état non final mène
à un puits.

**Valeur renvoyée**

- `DFA` : Un DFA complet du plus grand sous-langage clos par préfixe. Il est vide si l'état initial n'est pas final.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
p = pair.prefix_closed_sublanguage()
print(p.accepts_input("bbb"), p.accepts_input("aa"))   # « aa » : le préfixe « a » est refusé
print(p.is_prefix_closed())
```

Résultat :

```text
True False
True
```

![`pair.prefix_closed_sublanguage()` : seul « b* » reste](docs/images/prefix_closed_pair.png)

*`pair.prefix_closed_sublanguage()` : seul « b* » reste*

#### `quotient_left`

`quotient_left(word)` — disponible sur : DFA

Construit le quotient à gauche : {v | word·v est dans le langage}.

On lit word depuis l'état initial, puis on prend l'état atteint
comme nouvel état initial.

**Paramètres**

- `word` *(str)* : Le mot à retirer au début.

**Valeur renvoyée**

- `DFA` : Un DFA complet du quotient.

**Erreurs**

- `ValueError` : Si word contient une lettre hors de l'alphabet.

**Complexité** : O(|word| + |Q| · |Σ|)

**Exemple**

```python
q = ab.quotient_left("a")   # mots v tels que « a·v » est accepté
print(q.accepts_input("b"), q.accepts_input("ab"))
```

Résultat :

```text
True False
```

#### `quotient_right`

`quotient_right(word)` — disponible sur : DFA

Construit le quotient à droite : {u | u·word est dans le langage}.

Un état devient final si lire word depuis lui mène à un état final.

**Paramètres**

- `word` *(str)* : Le mot à retirer à la fin.

**Valeur renvoyée**

- `DFA` : Un DFA complet du quotient.

**Erreurs**

- `ValueError` : Si word contient une lettre hors de l'alphabet.

**Complexité** : O(|Q| · |word| + |Q| · |Σ|)

**Exemple**

```python
q = ab.quotient_right("b")   # mots u tels que « u·b » est accepté
print(q.accepts_input("a"), q.accepts_input("ab"))
```

Résultat :

```text
True False
```

## 5.10 Opérations sur les langages

#### `concatenate`

`concatenate(other)` — disponible sur : DFA, NFA

Construit un DFA du langage « L1·L2 ».

**Paramètres**

- `other` *(DFA)* : Le second automate, de même alphabet.

**Valeur renvoyée**

- `DFA` : Un DFA qui accepte les mots u·v avec u dans L1 et v dans L2.

**Erreurs**

- `ValueError` : Si les alphabets sont différents.

**Complexité** : O(2^(|Q1| + |Q2|)) au pire, à cause de la déterminisation.

**Exemple**

```python
c = ab.concatenate(ab)
print(c.accepts_input("abab"), c.accepts_input("ab"))
```

Résultat :

```text
True False
```

#### `kleene_star`

`kleene_star()` — disponible sur : DFA, NFA

Construit un DFA du langage « L* ».

**Valeur renvoyée**

- `DFA` : Un DFA qui accepte toute suite (éventuellement vide) de mots de L.

**Complexité** : O(2^|Q|) au pire, à cause de la déterminisation.

**Exemple**

```python
s = ab.kleene_star()
print(s.accepts_input(""), s.accepts_input("ababab"), s.accepts_input("aba"))
```

Résultat :

```text
True True False
```

![`ab.kleene_star()`](docs/images/star_ab.png)

*`ab.kleene_star()`*

#### `reverse`

`reverse()` — disponible sur : DFA, NFA

Construit un DFA du langage miroir.

**Valeur renvoyée**

- `DFA` : Un DFA qui accepte les mots lus à l'envers.

**Complexité** : O(2^|Q|) au pire, à cause de la déterminisation.

**Exemple**

```python
r = ab.reverse()
print(r.accepts_input("ba"), r.accepts_input("ab"))
```

Résultat :

```text
True False
```

#### `mirror`

`mirror()` — disponible sur : DFA, NFA

Construit un NFA qui accepte les mots lus à l'envers.

On inverse toutes les transitions. L'ancien état initial devient
l'unique état final. Un nouvel état initial, nommé « miroir »,
part en ε vers chaque ancien état final.

**Valeur renvoyée**

- `NFA` : Un NFA du langage miroir.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
m = ab.mirror()   # NFA du langage miroir
print(type(m).__name__, m.accepts_input("ba"), m.accepts_input("ab"))
```

Résultat :

```text
ExtendedNFA True False
```

![`ab.mirror()` : transitions inversées, état « miroir » ajouté](docs/images/mirror_ab.png)

*`ab.mirror()` : transitions inversées, état « miroir » ajouté*

#### `product`

`product(other, mode='intersection')` — disponible sur : DFA

Construit le produit cartésien de deux DFA.

Les états du produit sont des couples (p, q). On part de
(initial1, initial2) et on ne construit que les couples accessibles.
Un couple est final selon `mode`, à partir de « p est final » et
« q est final ». Les automates incomplets sont d'abord complétés.

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.
- `mode` *(str, optional)* : « intersection » (par défaut), « union », « difference » (mots de self qui ne sont pas dans other) ou « symmetric_difference ».

**Valeur renvoyée**

- `DFA` : Le produit, complet, dont les états sont des couples.

**Erreurs**

- `ValueError` : Si les alphabets diffèrent ou si le mode est inconnu.

**Complexité** : O(|Q1| · |Q2| · |Σ|)

**Références** : Hopcroft, Motwani, Ullman. Introduction to Automata Theory, Languages and Computation, section 4.2.

**Exemple**

```python
p = pair.product(ab, "union")   # mots pairs en « a », ou égaux à « ab »
print(p.accepts_input("ab"), p.accepts_input("aa"), p.accepts_input("a"))
print(sorted(str(q) for q in p.states)[:3])
print(pair.product(ab).is_empty())   # intersection : « ab » n'a qu'un « a »
```

Résultat :

```text
True True False
["('impair', '1')", "('impair', '2')", "('impair', 'puits')"]
True
```

![`pair.product(ab, "union")` : états = couples](docs/images/product_pair_ab.png)

*`pair.product(ab, "union")` : états = couples*

#### `shuffle`

`shuffle(other)` — disponible sur : DFA, NFA

Construit un NFA du mélange des deux langages.

Le mélange de L1 et L2 est l'ensemble des mots obtenus en
entrelaçant un mot u de L1 et un mot v de L2, sans changer l'ordre
des lettres de u ni celui des lettres de v. Par exemple, le mélange
de {ab} et {c} est {abc, acb, cab}.

Les états sont des couples (p, q). À chaque pas, l'un des deux
automates avance pendant que l'autre reste en place. Un couple est
final si ses deux composantes le sont.

**Paramètres**

- `other` *(FA)* : L'autre automate. Les alphabets peuvent être différents.

**Valeur renvoyée**

- `NFA` : Le NFA du mélange. Ses états sont des couples.

**Complexité** : O((|Q1| · |E2| + |Q2| · |E1|)), avec |E| le nombre de transitions.

**Références** : Hopcroft, Motwani, Ullman. Introduction to Automata Theory, Languages and Computation (exercice sur le mélange).

**Exemple**

```python
c = parse("c").to_dfa({"a", "b", "c"})
m = ab.shuffle(c)   # entrelacements de « ab » et « c »
for mot in ["abc", "acb", "cab", "ab", "bac"]:
    print(mot, m.accepts_input(mot))
```

Résultat :

```text
abc True
acb True
cab True
ab False
bac False
```

![`ab.shuffle(c)` : NFA du mélange](docs/images/shuffle_ab_c.png)

*`ab.shuffle(c)` : NFA du mélange*

## 5.11 Sous-automate

#### `sub_automaton`

`sub_automaton(states)` — disponible sur : DFA, NFA

Construit le sous-automate induit par un ensemble d'états.

On garde ces états et seulement les transitions qui restent entre
eux. L'automate obtenu peut être incomplet.

**Paramètres**

- `states` *(iterable)* : Les états à garder. L'état initial doit en faire partie.

**Valeur renvoyée**

- `FA` : Le sous-automate, du même type que l'automate de départ.

**Erreurs**

- `ValueError` : Si un état est inconnu, ou si l'état initial est absent.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
sous = a_puis_b.sub_automaton({"A", "B"})
print(sorted(sous.states))
print(sous.accepts_input("aab"), sous.is_complete())
```

Résultat :

```text
['A', 'B']
True False
```

## 5.12 Expression régulière d'un automate (Arden et élimination d'états)

#### `solve_arden`

`solve_arden(a, b)` — fonction du module `automata_extensions.fa.mixins.arden`

Résout l'équation « X = a·X | b » par le lemme d'Arden.

Si a ne contient pas le mot vide, la seule solution est « X = a*·b ».
Sinon, c'est la plus petite solution. L'équation « X = a·X | b »
exprime que X est soit b, soit a suivi de X.

**Paramètres**

- `a` *(str or None)* : Le coefficient de X (None pour le langage vide).
- `b` *(str or None)* : Le second membre (None pour le langage vide).

**Valeur renvoyée**

- `str or None` : L'expression « a*·b », ou None si b est vide.

**Complexité** : O(|a| + |b|)

**Références** : Arden, D. N. Delayed-logic and finite-state machines (1961).

**Exemple**

```python
from automata_extensions.fa.mixins.arden import solve_arden
print(solve_arden("a", "b"))        # X = aX | b
print(solve_arden("a|b", "c"))      # X = (a|b)X | c
print(solve_arden("a", None))       # b vide
```

Résultat :

```text
a*b
(a|b)*c
None
```

#### `equation_system`

`equation_system()` — disponible sur : DFA, NFA

Écrit le système d'équations du langage, une équation par état.

Pour chaque état q, « L(q) » est le langage reconnu depuis q :
« L(q) = a·L(p) | ... » avec une alternative par transition
« q -a-> p », plus « ε » si q est final. Résoudre ce système avec
le lemme d'Arden donne `to_regex_arden`.

**Valeur renvoyée**

- `list of str` : Une équation par état, l'état initial en premier.

**Complexité** : O(|Q| + |E| log |E|)

**Exemple**

```python
for ligne in pair.equation_system():
    print(ligne)
```

Résultat :

```text
L(pair) = a·L(impair) | b·L(pair) | ε
L(impair) = a·L(pair) | b·L(impair)
```

#### `to_regex_arden`

`to_regex_arden()` — disponible sur : DFA, NFA

Calcule une expression régulière du langage (lemme d'Arden).

Chaque état q devient l'équation « L(q) = Σ a·L(q') + ε » (le ε
seulement si q est final). On élimine les états un par un : une
équation « X = A·X + B » se résout en « X = A*·B ». L'état
initial est éliminé en dernier, et son équation donne l'expression.

Le mot vide s'écrit « () », comme dans automata-lib.

**Valeur renvoyée**

- `str or None` : L'expression, ou None si le langage est vide.

**Complexité** : O(|Q|³) opérations sur des expressions, dont la taille peut croître vite (jusqu'à exponentiellement dans le pire cas).

**Références** : Arden, D. N. Delayed-logic and finite-state machines (1961).

**Exemple**

```python
print(ab.to_regex_arden())
print(pair.to_regex_arden())
```

Résultat :

```text
ab
(b|ab*a)*
```

#### `to_regex_elimination`

`to_regex_elimination()` — disponible sur : DFA, NFA

Calcule une expression régulière du langage (élimination d'états).

On ajoute un état de départ et un état d'arrivée, reliés à
l'automate par des transitions « () » : c'est un automate
généralisé (GNFA), dont les arêtes portent des expressions.
On supprime ensuite les états d'origine un par un. Pour supprimer
un état s, chaque chemin « p -> s -> q » est remplacé par une
arête directe « p -> q » portant « R(p,s) · R(s,s)* · R(s,q) »,
qu'on réunit avec l'arête déjà présente.

**Valeur renvoyée**

- `str or None` : L'expression, ou None si le langage est vide.

**Complexité** : O(|Q|³) opérations sur des expressions, dont la taille peut croître vite.

**Références** : Sipser, M. Introduction to the Theory of Computation, lemme 1.60.

**Exemple**

```python
print(ab.to_regex_elimination())
print(pair.to_regex_elimination())
```

Résultat :

```text
ab
(b|ab*a)*
```

#### `to_regex`

`to_regex(method='arden')` — disponible sur : DFA, NFA

Donne une expression régulière du langage, lisible par `parse`.

**Paramètres**

- `method` *(str, optional)* : « arden » (par défaut, `to_regex_arden`) ou « elimination » (`to_regex_elimination`).

**Valeur renvoyée**

- `str` : L'expression régulière (« () » pour le mot vide, « ∅ » pour le langage vide).

**Erreurs**

- `ValueError` : Si la méthode est inconnue.

**Complexité** : O(|Q|³) opérations sur des expressions.

**Exemple**

```python
print(ab.to_regex())
print(ab.sub_automaton({"0", "1"}).to_regex())   # langage vide
```

Résultat :

```text
ab
∅
```

## 5.13 Grammaires et arbres de dérivation

#### `to_grammar`

`to_grammar()` — disponible sur : DFA, NFA

Écrit une grammaire régulière linéaire à droite du langage.

Chaque état utile devient un non-terminal : une transition
« p -a-> q » donne la règle « p -> a q », une ε-transition donne
« p -> q », et un état final ajoute « ε ». L'axiome est l'état
initial. Les états inutiles sont retirés d'abord.

**Valeur renvoyée**

- `str` : Une règle par ligne, par exemple « 0 -> a 1 | ε ».

**Complexité** : O(|Q| + |E| log |E|)

**Exemple**

```python
print(ab.to_grammar())
```

Résultat :

```text
0 -> a 1
1 -> b 2
2 -> ε
```

#### `from_grammar`

`from_grammar(text, input_symbols=None)` — disponible sur : NFA

Construit un NFA à partir d'une grammaire régulière.

Les règles acceptées sont « A -> a B », « A -> a », « A -> B » et
« A -> ε », séparées par « | ». Un non-terminal est un mot qui
apparaît à gauche d'une flèche. Une lettre est un seul caractère.
L'axiome est le membre gauche de la première règle.

**Paramètres**

- `text` *(str)* : La grammaire, une règle par ligne.
- `input_symbols` *(iterable of str, optional)* : Alphabet à utiliser. Par défaut, les lettres de la grammaire.

**Valeur renvoyée**

- `NFA` : Un NFA du langage engendré, avec un état final « FIN ».

**Erreurs**

- `ValueError` : Si une règle n'a pas de flèche ou n'est pas régulière (par exemple « S -> a S b »).

**Complexité** : O(taille de la grammaire)

**Exemple**

```python
g = ExtendedNFA.from_grammar("S -> a S | b")
print(g.accepts_input("aab"), g.accepts_input("ba"))
```

Résultat :

```text
True False
```

#### `accepting_path`

`accepting_path(word)` — disponible sur : DFA, NFA

Cherche un chemin acceptant pour un mot.

**Paramètres**

- `word` *(str)* : Le mot à lire.

**Valeur renvoyée**

- `list or None` : Les transitions (p, lettre, q) du plus court chemin acceptant, la lettre valant "" pour une ε-transition. None si le mot est refusé.

**Complexité** : O((|w| + 1) · (|Q| + |E|))

**Exemple**

```python
print(nfa_eps.accepting_path("ba"))
print(nfa_eps.accepting_path("b"))
```

Résultat :

```text
[('i', '', 'p'), ('p', 'b', 'p'), ('p', 'a', 'q')]
None
```

#### `derivation`

`derivation(word)` — disponible sur : DFA, NFA

Écrit la dérivation gauche d'un mot dans la grammaire de l'automate.

Chaque état est un non-terminal (voir `to_grammar`). Une forme
est le début du mot déjà produit, suivi du non-terminal restant.
La dernière forme est le mot lui-même (« ε » pour le mot vide).

**Paramètres**

- `word` *(str)* : Le mot à dériver.

**Valeur renvoyée**

- `list of str or None` : Les formes successives, par exemple ["0", "a1", "ab0", "ab"]. None si le mot n'est pas dans le langage.

**Complexité** : Celle de `accepting_path`.

**Exemple**

```python
print(nfa_eps.derivation("ba"))
print(nfa_eps.derivation("b"))
```

Résultat :

```text
['i', 'p', 'bp', 'baq', 'ba']
None
```

#### `derivation_tree`

`derivation_tree(word)` — disponible sur : DFA, NFA

Dessine l'arbre de dérivation d'un mot.

Chaque non-terminal a pour enfants la lettre lue puis le
non-terminal suivant (ou « ε » à la fin du mot).

**Paramètres**

- `word` *(str)* : Le mot à dériver.

**Valeur renvoyée**

- `str or None` : L'arbre en texte, une ligne par nœud, ou None si le mot est refusé.

**Complexité** : Celle de `accepting_path`.

**Exemple**

```python
print(nfa_eps.derivation_tree("ba"))
```

Résultat :

```text
i
└── p
    ├── b
    └── p
        ├── a
        └── q
            └── ε
```

## 5.14 Classes de Nerode, automate résiduel, morphismes, monoïde

#### `nerode_classes`

`nerode_classes()` — disponible sur : DFA

Calcule les classes de Myhill-Nerode du langage.

Deux mots u et v sont équivalents si, pour tout mot w, uw et vw
sont tous deux dans le langage ou tous deux hors du langage.
Chaque classe correspond à un état du DFA minimal. On la
représente par son plus court mot (le plus petit dans l'ordre
alphabétique à longueur égale) et par le quotient à gauche
« u⁻¹L », qui est le langage reconnu à partir de cette classe.

**Valeur renvoyée**

- `dict` : Pour chaque classe, son mot représentant (clé) et le DFA du quotient « u⁻¹L » (valeur). Le nombre de classes est l'indice du langage.

**Complexité** : O(|Q|² · |Σ|)

**Références** : Nerode, A. Linear automaton transformations (1958).

**Exemple**

```python
for mot, quotient in redondant.nerode_classes().items():
    print(repr(mot), "->", repr(quotient.shortest_word()))
```

Résultat :

```text
'' -> 'a'
'a' -> ''
'aa' -> None
```

#### `nerode_index`

`nerode_index()` — disponible sur : DFA

Donne l'indice du langage : son nombre de classes de Nerode.

**Valeur renvoyée**

- `int` : Le nombre d'états du DFA minimal accessible.

**Complexité** : O(|Q|² · |Σ|)

**Exemple**

```python
print(redondant.nerode_index(), pair.nerode_index())
```

Résultat :

```text
3 2
```

#### `residual_automaton`

`residual_automaton()` — disponible sur : DFA

Construit l'automate résiduel canonique du langage.

Le résiduel d'un état q est le langage L(q) reconnu depuis q.
Dans le DFA minimal, chaque état est un résiduel. Un résiduel est
**composé** s'il est l'union de résiduels strictement plus petits,
et **premier** sinon (le résiduel vide est composé). L'automate
résiduel garde seulement les états premiers :

- un état premier est initial si son résiduel est inclus dans
  celui de l'état initial ;
- il est final si son résiduel contient le mot vide ;
- il y a une transition « p -a-> r » si le résiduel de r est
  inclus dans celui de δ(p, a).

C'est un NFA qui reconnaît le même langage, avec toujours au plus
autant d'états que le DFA minimal, et parfois beaucoup moins.

**Valeur renvoyée**

- `NFA` : Le NFA résiduel canonique, dont les états sont ceux du DFA minimal qui sont premiers.

**Complexité** : O(|Q|⁴ · |Σ|) dans le pire cas, avec |Q| le nombre d'états du DFA minimal.

**Références** : Denis, F., Lemay, A., Terlutte, A. Residual finite state automata (2002).

**Exemple**

```python
dfa = parse("(a|b)*a(a|b)(a|b)").to_dfa({"a", "b"})   # 3e lettre avant la fin = a
r = dfa.residual_automaton()
print(len(dfa.minimized().states), "états pour le DFA minimal,", len(r.states), "pour l'automate résiduel")
print(dfa.is_equivalent(r.determinize()))
```

Résultat :

```text
8 états pour le DFA minimal, 5 pour l'automate résiduel
True
```

![automate résiduel de « 3e lettre avant la fin = a » : 5 états au lieu de 8](docs/images/residual_troisieme.png)

*automate résiduel de « 3e lettre avant la fin = a » : 5 états au lieu de 8*

#### `find_morphism`

`find_morphism(other)` — disponible sur : DFA

Cherche un morphisme de self vers un autre DFA.

Un morphisme est une application f des états accessibles de self
vers ceux de other telle que :

- f envoie l'état initial sur l'état initial ;
- f(δ(q, a)) = δ'(f(q), a) pour toute transition ;
- q est final si et seulement si f(q) est final.

Dans un DFA, f est imposée par l'état initial : on la construit
en parcourant l'automate et on vérifie qu'elle est cohérente.

**Paramètres**

- `other` *(DFA)* : L'automate d'arrivée, de même alphabet.

**Valeur renvoyée**

- `dict or None` : L'application f (état de self -> état de other), ou None s'il n'existe aucun morphisme.

**Erreurs**

- `ValueError` : Si les alphabets diffèrent.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
f = redondant.find_morphism(redondant.minimized())
print(sorted(f.items()))   # les états 1 et 2 ont la même image
print(pair.find_morphism(ab.complete()))
```

Résultat :

```text
[('0', '0'), ('1', '1'), ('2', '1'), ('3', '3')]
None
```

#### `is_morphism`

`is_morphism(mapping, other)` — disponible sur : DFA

Vérifie qu'une application est un morphisme vers un autre DFA.

**Paramètres**

- `mapping` *(dict)* : Une application des états accessibles de self vers ceux de other.
- `other` *(DFA)* : L'automate d'arrivée, de même alphabet.

**Valeur renvoyée**

- `bool` : Vrai si les trois conditions de `find_morphism` sont vérifiées.

**Complexité** : O(|Q| · |Σ|)

**Exemple**

```python
mini = redondant.minimized()
f = redondant.find_morphism(mini)
print(redondant.is_morphism(f, mini))
print(redondant.is_morphism({q: mini.initial_state for q in f}, mini))
```

Résultat :

```text
True
False
```

#### `syntactic_monoid`

`syntactic_monoid()` — disponible sur : DFA

Calcule le monoïde syntaxique du langage.

C'est le monoïde de transitions du DFA minimal complet. Chaque mot
w agit sur les états : « q -> δ(q, w) ». Deux mots qui agissent
pareil sont le même élément du monoïde. On représente chaque
élément par son plus court mot, et par l'image des états (triés
par nom) quand on lit ce mot.

**Valeur renvoyée**

- `dict` : Pour chaque élément, son mot représentant (clé, « » pour l'élément neutre) et la liste des images des états (valeur).

**Complexité** : O(|M| · |Q| · |Σ|), avec |M| la taille du monoïde (au plus |Q|^|Q|).

**Références** : Pin, J.-É. Mathematical Foundations of Automata Theory (2022).

**Exemple**

```python
for mot, image in pair.syntactic_monoid().items():
    print(repr(mot), image)
```

Résultat :

```text
'' ('impair', 'pair')
'a' ('pair', 'impair')
```

#### `syntactic_monoid_size`

`syntactic_monoid_size()` — disponible sur : DFA

Donne le nombre d'éléments du monoïde syntaxique.

**Valeur renvoyée**

- `int` : La taille du monoïde.

**Complexité** : Celle de `syntactic_monoid`.

**Exemple**

```python
print(pair.syntactic_monoid_size())
print(parse("a*b").to_dfa({"a", "b"}).syntactic_monoid_size())
```

Résultat :

```text
2
4
```

#### `is_aperiodic`

`is_aperiodic()` — disponible sur : DFA

Teste si le monoïde syntaxique est apériodique.

Un monoïde est apériodique si chaque élément x vérifie
« x^n = x^(n+1) » pour un entier n. Par le théorème de
Schützenberger, c'est équivalent à dire que le langage est
« sans étoile » : on peut l'écrire avec l'union, le complémentaire
et la concaténation, sans étoile de Kleene.

**Valeur renvoyée**

- `bool` : Vrai si aucun élément n'a de période supérieure à 1.

**Complexité** : O(|M| · |Q|²)

**Références** : Schützenberger, M.-P. On finite monoids having only trivial subgroups (1965).

**Exemple**

```python
print(pair.is_aperiodic())   # Z/2 : pas apériodique
print(parse("a*b").to_dfa({"a", "b"}).is_aperiodic())
```

Résultat :

```text
False
True
```

## 5.15 Export, dessin et animation

#### `to_dot`

`to_dot()` — disponible sur : DFA, NFA

Décrit l'automate dans le langage DOT de Graphviz.

Les états finaux sont dessinés avec un double cercle, et une flèche
entrante marque l'état initial. Les ε-transitions sont étiquetées
« ε ». Plusieurs lettres entre les deux mêmes états sont regroupées
sur une seule flèche.

**Valeur renvoyée**

- `str` : Le texte DOT, que l'on peut passer à la commande `dot`.

**Complexité** : O(|Q| log |Q| + |E| log |E|)

**Exemple**

```python
print(ab.to_dot())
```

Résultat :

```text
digraph {
  rankdir=LR
  start [shape=point]
  s0 [label="0", shape=circle]
  s1 [label="1", shape=circle]
  s2 [label="2", shape=doublecircle]
  start -> s0
  s0 -> s1 [label="a"]
  s1 -> s2 [label="b"]
}
```

#### `save_image`

`save_image(name, fmt='png')` — disponible sur : DFA, NFA

Enregistre un dessin de l'automate avec Graphviz.

Le fichier DOT `name.dot` est toujours écrit. Si la commande `dot`
n'est pas installée, seul ce fichier est créé.

**Paramètres**

- `name` *(str)* : Nom du fichier, sans extension (un dossier peut être inclus).
- `fmt` *({"png", "svg", "pdf"}, default "png")* : Format de l'image.

**Valeur renvoyée**

- `str` : Le chemin de l'image, ou celui du fichier DOT sans Graphviz.

**Erreurs**

- `ValueError` : Si le format n'est pas pris en charge.

**Complexité** : O(|Q| + |E|) pour l'écriture, plus le temps de Graphviz.

**Exemple**

```python
chemin = pair.save_image("pair", "svg")   # écrit pair.dot et pair.svg
print(chemin)
```

Résultat :

```text
pair.svg
```

#### `to_tikz`

`to_tikz(standalone=False)` — disponible sur : DFA, NFA

Décrit l'automate en TikZ, pour l'inclure dans un document LaTeX.

Les états sont placés sur un cercle, l'état initial en haut. Le
code utilise la bibliothèque `automata` de TikZ : l'état initial
porte une flèche d'entrée et les états finaux sont doublement
cerclés. Deux flèches de sens opposés sont courbées pour ne pas se
superposer.

**Paramètres**

- `standalone` *(bool, default False)* : Si vrai, renvoie un document complet qui se compile seul avec `pdflatex`. Sinon, renvoie seulement l'environnement `tikzpicture` (il faut alors charger les bibliothèques `automata` et `arrows.meta`).

**Valeur renvoyée**

- `str` : Le code LaTeX.

**Complexité** : O(|Q| log |Q| + |E| log |E|)

**Exemple**

```python
print(ab.to_tikz())
```

Résultat :

```text
\begin{tikzpicture}[>=Stealth, shorten >=1pt, auto, initial text=]
  \node[state, initial] (s0) at (0.00, 2.00) {0};
  \node[state] (s1) at (1.73, -1.00) {1};
  \node[state, accepting] (s2) at (-1.73, -1.00) {2};
  \path[->]
    (s0) edge[] node {a} (s1)
    (s1) edge[] node {b} (s2)
  ;
\end{tikzpicture}
```

#### `save_tikz`

`save_tikz(name)` — disponible sur : DFA, NFA

Écrit le code TikZ de l'automate dans un document `name.tex`.

**Paramètres**

- `name` *(str)* : Nom du fichier, sans extension.

**Valeur renvoyée**

- `str` : Le chemin du fichier `.tex`, qui se compile avec `pdflatex`.

**Complexité** : O(|Q| + |E|)

**Exemple**

```python
print(ab.save_tikz("ab"))   # écrit ab.tex, à compiler avec pdflatex
```

Résultat :

```text
ab.tex
```

#### `animate`

`animate(word, filename='animation.html')` — disponible sur : DFA, NFA

Écrit une page HTML qui anime la lecture d'un mot.

La page contient le dessin de l'automate (SVG produit par
Graphviz) et quatre boutons : début, précédent, lecture
automatique et suivant. À chaque étape, les états actifs sont
coloriés en jaune et la lettre lue passe en gras. Pour un NFA,
plusieurs états peuvent être actifs en même temps. La page est
autonome : elle s'ouvre dans un navigateur, sans internet.

Si la commande `dot` n'est pas installée, la page est écrite sans
dessin : la ligne d'état donne quand même les états de chaque
étape.

**Paramètres**

- `word` *(str)* : Le mot à lire.
- `filename` *(str, default "animation.html")* : Le fichier à écrire.

**Valeur renvoyée**

- `str` : Le chemin du fichier écrit.

**Complexité** : Celle de `trace`, plus le temps de Graphviz.

**Exemple**

```python
chemin = pair.animate("aab", "animation.html")   # à ouvrir dans un navigateur
print(chemin)
```

Résultat :

```text
animation.html
```

![Capture de la page](docs/images/animation_pair.png)

*Capture de `animation.html` à l'étape 2 : l'état actif est colorié et les lettres déjà lues sont en bleu.*

## 5.16 Noms utilisés par l'énoncé

#### `language_equals`

`language_equals(other)` — disponible sur : DFA

Nom de l'énoncé pour `is_equivalent` : langages égaux ?

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `bool` : Le résultat de `is_equivalent`.

**Complexité** : Celle de `is_equivalent`.

**Exemple**

```python
print(pair.language_equals(pair), pair.language_equals(ab))
```

Résultat :

```text
True False
```

#### `language_subset`

`language_subset(other)` — disponible sur : DFA

Nom de l'énoncé pour `is_included_in` : langage inclus ?

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `bool` : Le résultat de `is_included_in`.

**Complexité** : Celle de `is_included_in`.

**Exemple**

```python
print(ab.language_subset(a_puis_b), a_puis_b.language_subset(ab))
```

Résultat :

```text
True False
```

#### `language_disjoint`

`language_disjoint(other)` — disponible sur : DFA

Nom de l'énoncé pour `is_disjoint_from` : langages disjoints ?

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `bool` : Le résultat de `is_disjoint_from`.

**Complexité** : Celle de `is_disjoint_from`.

**Exemple**

```python
print(pair.language_disjoint(pair.complemented()))
```

Résultat :

```text
True
```

#### `is_isomorphic`

`is_isomorphic(other)` — disponible sur : DFA

Nom de l'énoncé pour `is_isomorphic_to` : isomorphes ?

**Paramètres**

- `other` *(DFA)* : L'autre automate, de même alphabet.

**Valeur renvoyée**

- `bool` : Le résultat de `is_isomorphic_to`.

**Complexité** : Celle de `is_isomorphic_to`.

**Exemple**

```python
print(pair.is_isomorphic(pair), pair.is_isomorphic(a_puis_b))
```

Résultat :

```text
True False
```

#### `minimize`

`minimize()` — disponible sur : DFA

Nom de l'énoncé pour `minimized`.

**Valeur renvoyée**

- `DFA` : Le DFA minimal complet, comme `minimized`.

**Complexité** : O(|Q|² · |Σ|)

**Exemple**

```python
print(len(redondant.minimize().states))
```

Résultat :

```text
3
```

## 5.17 GNFA : élimination d'états

Un GNFA (automate généralisé) est un automate dont les arêtes portent des **expressions régulières**. `ExtendedGNFA` ajoute la construction depuis un DFA ou un NFA, la suppression d'un état et la lecture de l'expression finale : c'est la méthode d'élimination d'états du cours. Les méthodes d'`ExtendedFA` qui ne regardent que les états et les transitions fonctionnent aussi sur un GNFA ; la lecture de mots n'a pas de sens sur un GNFA.

#### `ExtendedGNFA.from_automaton`

`from_automaton(automaton)` — classe `ExtendedGNFA`

Construit un GNFA équivalent à un DFA ou à un NFA.

On ajoute un état initial et un état final, reliés à l'automate
par des arêtes « ε », puis on regroupe les transitions de même
départ et de même arrivée en une seule arête (union des lettres).

**Paramètres**

- `automaton` *(DFA or NFA)* : L'automate de départ.

**Valeur renvoyée**

- `ExtendedGNFA` : Le GNFA du même langage, dont les états sont ceux de l'automate plus « début » et « fin ».

**Complexité** : O(|Q|² + |E|)

**Exemple**

```python
from automata_extensions.fa import ExtendedGNFA
g = ExtendedGNFA.from_automaton(ab)
print(sorted(g.states))
print(g.initial_state, g.final_state)
```

Résultat :

```text
['0', '1', '2', 'début', 'fin']
début fin
```

![`ExtendedGNFA.from_automaton(ab)`](docs/images/gnfa_ab.png)

*`ExtendedGNFA.from_automaton(ab)`*

#### `ExtendedGNFA.eliminate_state`

`eliminate_state(state)` — classe `ExtendedGNFA`

Supprime un état en le remplaçant par des arêtes directes.

Pour chaque chemin « p -> state -> q », l'arête « p -> q » devient
« R(p,q) | R(p,state) · R(state,state)* · R(state,q) ».

**Paramètres**

- `state` *(State)* : L'état à supprimer, ni initial ni final.

**Valeur renvoyée**

- `ExtendedGNFA` : Un GNFA du même langage, avec un état de moins.

**Erreurs**

- `ValueError` : Si l'état est inconnu, initial ou final.

**Complexité** : O(|Q|²) opérations sur des expressions.

**Exemple**

```python
g = ExtendedGNFA.from_automaton(ab)
g2 = g.eliminate_state("1")
print(len(g.states), "->", len(g2.states))
print(g2.to_regex())   # même langage
```

Résultat :

```text
5 -> 4
ab
```

#### `ExtendedGNFA.elimination_steps`

`elimination_steps()` — classe `ExtendedGNFA`

Donne tous les GNFA intermédiaires de l'élimination d'états.

On supprime les états autres que l'initial et le final, dans
l'ordre alphabétique de leur nom.

**Valeur renvoyée**

- `list` : Le GNFA de départ, puis un GNFA après chaque suppression. Le dernier n'a plus que l'état initial et l'état final.

**Complexité** : O(|Q|³) opérations sur des expressions.

**Exemple**

```python
etapes = ExtendedGNFA.from_automaton(pair).elimination_steps()
print([len(e.states) for e in etapes])
for etape in etapes:   # même langage à chaque étape
    print(etape.to_regex())
```

Résultat :

```text
[4, 3, 2]
(b|ab*a)*
(b|ab*a)*
(b|ab*a)*
```

#### `ExtendedGNFA.to_regex`

`to_regex()` — classe `ExtendedGNFA`

Calcule l'expression régulière du langage du GNFA.

On supprime tous les états intermédiaires, puis on lit l'arête
qui va de l'état initial à l'état final.

**Valeur renvoyée**

- `str` : L'expression (« () » pour le mot vide, « ∅ » pour le langage vide).

**Complexité** : O(|Q|³) opérations sur des expressions.

**Exemple**

```python
print(ExtendedGNFA.from_automaton(ab).to_regex())
print(ExtendedGNFA.from_automaton(nfa_eps).to_regex())
```

Résultat :

```text
ab
(a|b)*a
```

## 5.18 Expressions régulières et dérivées de Brzozowski

Ce module est indépendant des automates : il manipule directement des expressions (`from automata_extensions.regex import parse`). Une expression est toujours **simplifiée** (union triée sans doublon, concaténation sans ε, `∅` qui absorbe), ce qui garantit qu'il n'y a qu'un nombre fini de dérivées et donc que `to_dfa` termine.

#### `regex.parse`

`parse(text)` — fonction du module `regex`

Lit une expression régulière.

Syntaxe : lettres, « | » pour l'union, « * » pour l'étoile,
parenthèses, « ε » ou « () » pour le mot vide et « ∅ » pour le langage
vide. Les espaces sont ignorés.

**Paramètres**

- `text` *(str)* : L'expression à lire.

**Valeur renvoyée**

- `Regex` : L'expression, simplifiée.

**Erreurs**

- `ValueError` : Si l'expression utilise un caractère non pris en charge (« + ? . [ ] { } \ »), si une parenthèse manque ou est en trop, ou si une étoile n'a rien devant elle.

**Complexité** : O(|text|)

**Exemple**

```python
r = parse("(a|b)*abb")
print(r)
print(r.matches("aabb"), r.matches("abab"))
```

Résultat :

```text
(a|b)*abb
True False
```

#### `Regex.nullable`

`nullable()` — classe `Regex`

Teste si le mot vide appartient au langage.

**Valeur renvoyée**

- `bool` : Vrai si l'expression accepte le mot vide.

**Complexité** : O(taille de l'expression)

**Exemple**

```python
print(parse("a*").nullable(), parse("a").nullable())
```

Résultat :

```text
True False
```

#### `Regex.derivative`

`derivative(letter)` — classe `Regex`

Calcule la dérivée de Brzozowski par une lettre.

**Paramètres**

- `letter` *(str)* : La lettre.

**Valeur renvoyée**

- `Regex` : L'expression des mots w tels que « letter·w » est accepté.

**Complexité** : O(taille de l'expression)

**Références** : Brzozowski, J. A. Derivatives of regular expressions (1964).

**Exemple**

```python
print(parse("(a|b)*a").derivative("a"))
```

Résultat :

```text
(a|b)*a|ε
```

#### `Regex.derivative_word`

`derivative_word(word)` — classe `Regex`

Calcule la dérivée par un mot, lettre après lettre.

**Paramètres**

- `word` *(str)* : Le mot.

**Valeur renvoyée**

- `Regex` : L'expression des mots w tels que « word·w » est accepté.

**Complexité** : O(|word| · taille de l'expression)

**Exemple**

```python
print(parse("(ab)*").derivative_word("ab"))
```

Résultat :

```text
(ab)*
```

#### `Regex.matches`

`matches(word)` — classe `Regex`

Teste si l'expression accepte un mot.

**Paramètres**

- `word` *(str)* : Le mot à tester.

**Valeur renvoyée**

- `bool` : Vrai si word est dans le langage.

**Complexité** : O(|word| · taille de l'expression)

**Exemple**

```python
print(parse("a*b").matches("aab"), parse("a*b").matches("aba"))
```

Résultat :

```text
True False
```

#### `Regex.trace`

`trace(word)` — classe `Regex`

Donne les expressions obtenues après chaque lettre d'un mot.

**Paramètres**

- `word` *(str)* : Le mot à lire.

**Valeur renvoyée**

- `list of Regex` : L'expression de départ, puis une dérivée par lettre lue.

**Complexité** : O(|word| · taille de l'expression)

**Exemple**

```python
for etape in parse("ab*").trace("abb"):
    print(etape)
```

Résultat :

```text
ab*
b*
b*
b*
```

#### `Regex.print_trace`

`print_trace(word)` — classe `Regex`

Affiche chaque dérivée, puis le verdict.

**Paramètres**

- `word` *(str)* : Le mot à lire.

**Complexité** : O(|word| · taille de l'expression)

**Exemple**

```python
parse("ab*").print_trace("abb")
```

Résultat :

```text
expression : ab*
dérivée par a : b*
dérivée par b : b*
dérivée par b : b*
accepté
```

#### `Regex.to_nfa`

`to_nfa(input_symbols=None)` — classe `Regex`

Construit un NFA du langage par la construction de Thompson.

Chaque opérateur devient un petit automate à un état de départ et
un état d'arrivée, relié aux autres par des ε-transitions :
une lettre est une flèche, l'union ajoute un départ et une
arrivée communs, la concaténation met les automates bout à bout,
l'étoile ajoute un retour en arrière et un court-circuit.

**Paramètres**

- `input_symbols` *(iterable of str, optional)* : L'alphabet. Par défaut, les lettres de l'expression.

**Valeur renvoyée**

- `NFA` : Un NFA avec ε-transitions, de taille au plus 2 fois celle de l'expression. Ses états s'appellent « t0 », « t1 », etc.

**Erreurs**

- `ValueError` : Si l'expression utilise une lettre hors de l'alphabet.

**Complexité** : O(n), avec n la taille de l'expression.

**Références** : Thompson, K. Regular expression search algorithm (1968).

**Exemple**

```python
n = parse("a(b|c)*").to_nfa()
print(len(n.states), "états")
print(n.accepts_input("abcb"), n.accepts_input("b"))
print(any(s == "" for _, _, s in n.iter_transitions()))   # des ε-transitions
```

Résultat :

```text
10 états
True False
True
```

![`parse("a(b|c)*").to_nfa()` : construction de Thompson](docs/images/thompson_exemple.png)

*`parse("a(b|c)*").to_nfa()` : construction de Thompson*

#### `Regex.to_dfa`

`to_dfa(input_symbols=None)` — classe `Regex`

Construit le DFA dont les états sont les dérivées de l'expression.

**Paramètres**

- `input_symbols` *(iterable of str, optional)* : L'alphabet. Par défaut, les lettres de l'expression.

**Valeur renvoyée**

- `DFA` : Un DFA complet du langage. L'état « ∅ » est le puits.

**Erreurs**

- `ValueError` : Si l'expression utilise une lettre hors de l'alphabet.

**Complexité** : O(n · |Σ| · taille), avec n le nombre de dérivées distinctes.

**Exemple**

```python
d = parse("(a|b)*abb").to_dfa()
print(len(d.states), d.accepts_input("aabb"))
```

Résultat :

```text
4 True
```

#### `Regex.letters`

`letters()` — classe `Regex`

Liste les lettres utilisées dans l'expression.

**Valeur renvoyée**

- `set of str` : Les lettres.

**Complexité** : O(taille de l'expression)

**Exemple**

```python
print(sorted(parse("(a|b)*c").letters()))
```

Résultat :

```text
['a', 'b', 'c']
```

#### `regex.union`

`union(*terms)` — fonction du module `regex`

Fait l'union simplifiée de plusieurs expressions.

**Paramètres**

- `*terms` *(Regex)* : Les expressions à réunir.

**Valeur renvoyée**

- `Regex` : L'union mise à plat, sans ∅ ni doublon, triée.

**Complexité** : O(n log n), avec n le nombre de termes.

**Exemple**

```python
from automata_extensions.regex import union, Symbol
print(union(Symbol("b"), Symbol("a"), Symbol("a")))
```

Résultat :

```text
a|b
```

#### `regex.concat`

`concat(*factors)` — fonction du module `regex`

Fait la concaténation simplifiée de plusieurs expressions.

**Paramètres**

- `*factors` *(Regex)* : Les expressions à concaténer.

**Valeur renvoyée**

- `Regex` : La concaténation mise à plat, sans ε, où ∅ absorbe tout.

**Complexité** : O(n), avec n le nombre de facteurs.

**Exemple**

```python
from automata_extensions.regex import concat, Symbol, EPSILON
print(concat(Symbol("a"), EPSILON, Symbol("b")))
```

Résultat :

```text
ab
```

#### `regex.star`

`star(regex)` — fonction du module `regex`

Met une expression sous une étoile, en simplifiant.

**Paramètres**

- `regex` *(Regex)* : L'expression.

**Valeur renvoyée**

- `Regex` : ε si regex est ∅ ou ε, regex si elle est déjà une étoile (car (r*)* = r*), et « regex* » sinon.

**Complexité** : O(1)

**Exemple**

```python
from automata_extensions.regex import star, parse
print(star(star(parse("a"))))   # (a*)* = a*
```

Résultat :

```text
a*
```

# 6. Ce que fournit déjà automata-lib

Ces opérations existent déjà dans automata-lib 9.2.0. Grâce à l'héritage, elles **renvoient des `ExtendedDFA` / `ExtendedNFA`** : on peut donc enchaîner avec toutes les méthodes de ce document.

| Opération | DFA | NFA |
|---|---|---|
| Union | `union` | `union` |
| Intersection | `intersection` | `intersection` |
| Différence | `difference` | — (passer par `determinize()`) |
| Différence symétrique | `symmetric_difference` | — |
| Complément | `complement` (ou `complemented`, qui complète d'abord) | — |
| Concaténation | `concatenate` *(ajoutée ici)* | `concatenate` |
| Étoile de Kleene | `kleene_star` *(ajoutée ici)* | `kleene_star` |
| Langage miroir | `reverse` *(ajoutée ici)* | `reverse` |
| Inclusion, disjonction | `issubset`, `isdisjoint` (et `is_included_in`, `is_disjoint_from` ici) | — |
| Langage vide, fini | `isempty`, `isfinite` (et `is_empty`, `is_finite` ici) | — |
| Expression → NFA | — | `from_regex` (et `Regex.to_nfa`, par Thompson, ici) |
| Automate → expression | — | `GNFA.to_regex` (et `to_regex`, `ExtendedGNFA.to_regex` ici) |
| DFA → NFA | — | `from_dfa` |

```python
a = ExtendedDFA(
    states={"0", "x"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "0", "b": "x"}, "x": {"a": "x", "b": "x"}},
    initial_state="0", final_states={"0"},
)                                   # langage a*
u = a.union(pair)
print(type(u).__name__, u.minimized().is_minimal())
```

Résultat :

```text
ExtendedDFA True
```


# 7. Correspondance avec le cahier des charges

Le cahier des charges numérote 62 algorithmes en trois niveaux. Voici où trouver chacun. Quand l'opération existe déjà dans automata-lib, on écrit un simple *enveloppe* ou on la réutilise : grâce à l'héritage, son résultat est déjà un `ExtendedDFA` ou un `ExtendedNFA` (voir la section 6).

## Niveau 1

|N°|Algorithme demandé|Fonction(s)|
|--|-------------|-----------|
|1|Parcours en profondeur (itératif et récursif)|`dfs_order`, `dfs_order_recursive`|
|2|Parcours en largeur|`bfs_order`|
|3|États accessibles|`accessible_states`|
|4|Test d'accessibilité d'un état|`is_accessible`|
|5|États coaccessibles|`coaccessible_states`|
|6|Test de coaccessibilité|`is_coaccessible`|
|7|États utiles|`useful_states`|
|8|Émondage|`trim`|
|9|Test « automate émondé »|`is_trim`|
|10|Composantes fortement connexes (Kosaraju)|`strongly_connected_components`|
|11|Existence d'un cycle|`has_cycle`|
|12|Existence d'un cycle depuis un état|`has_cycle_from`|
|13|Langage vide|`is_empty`|
|14|Langage infini|`is_infinite`, `is_finite`|
|15|Reconnaissance d'un mot|`accepts_input` (automata-lib), `run`|
|16|Trace d'exécution|`trace`, `print_trace`|
|17|États atteignables depuis un état|`reachable_from`|
|18|Prédécesseurs d'un état|`predecessors`|
|19|Sous-automate induit|`sub_automaton`|
|20|Test « automate complet »|`is_complete`|
|21|Complétion|`complete`|
|22|Complément|`complemented` (complète d'abord), `complement` (automata-lib)|
|23|Produit cartésien paresseux|`product`|
|24|Inclusion de langages|`is_included_in`, `language_subset`|
|25|Égalité de langages|`is_equivalent`, `language_equals`, `distinguishing_word`|
|26|Isomorphisme|`is_isomorphic_to`, `is_isomorphic`|
|27|Langage préfixe-clos|`is_prefix_closed`|
|28|Plus grand sous-langage préfixe-clos|`prefix_closed_sublanguage`|
|29|États distinguables|`distinguishable_pairs`, `states_distinguishing_word`|
|30|Classes d'équivalence de Myhill–Nerode (états)|`equivalence_classes`, `are_equivalent_states`|
|31|Test « automate minimal »|`is_minimal`|
|32|Minimisation|`minimized`, `minimize`|
|33|Test « automate déterministe »|`is_deterministic`|
|34|ε-fermeture|`epsilon_closure`, `epsilon_closure_of_set`|
|35|Déterminisation|`determinize`|
|36|Renversement|`reverse` (DFA), `mirror` (DFA et NFA)|
|37|Suppression des ε-transitions|`without_epsilon`|
|38|Langage universel|`is_universal`|
|39|Élimination des états (ε-AFEND)|`to_regex_elimination`, `ExtendedGNFA`|
|40|Export DOT|`to_dot`|
|41|Export SVG, PDF, TikZ|`save_image`, `to_tikz`, `save_tikz`|

## Niveau 2

|N°|Algorithme demandé|Fonction(s)|
|--|-------------|-----------|
|42|Union|`union` (automata-lib), `product(autre, "union")`|
|43|Intersection|`intersection` (automata-lib), `product`|
|44|Différence|`difference` (automata-lib), `product(autre, "difference")`|
|45|Concaténation|`concatenate`|
|46|Étoile de Kleene|`kleene_star`|
|47|Quotient à gauche|`quotient_left`|
|48|Quotient à droite|`quotient_right`|
|49|Dérivées de Brzozowski|`Regex.derivative`, `Regex.derivative_word`, `parse`|
|50|Automate de Brzozowski|`brzozowski_minimized`, `Regex.to_dfa`|
|51|Regex → NFA (Thompson)|`Regex.to_nfa`|
|52|NFA → DFA|`determinize`|
|53|DFA → regex par élimination d'états|`to_regex(method="elimination")`, `ExtendedGNFA.to_regex`|
|54|DFA → regex par système d'équations (Arden)|`to_regex_arden`, `to_regex`|

## Niveau 3

|N°|Algorithme demandé|Fonction(s)|
|--|-------------|-----------|
|55|Automate ↔ grammaire régulière|`to_grammar`, `from_grammar`|
|56|Arbres de dérivation|`derivation`, `derivation_tree`, `accepting_path`|
|57|Lemme d'Arden|`solve_arden`|
|58|Systèmes d'équations rationnelles|`equation_system`, `to_regex_arden`|
|59|Classes de Myhill–Nerode (quotients du langage)|`nerode_classes`, `nerode_index`|
|60|Automate résiduel|`residual_automaton`|
|61|Morphismes d'automates|`find_morphism`, `is_morphism`|
|62|Monoïde syntaxique|`syntactic_monoid`, `syntactic_monoid_size`, `is_aperiodic`|

## Fonctionnalités supplémentaires

Plusieurs fonctionnalités « souhaitées » par le cahier des charges sont aussi fournies : `run` (exécution résumée en une ligne), `animate` (animation HTML), `shuffle` (mélange de langages), `distinguishing_word` (contre-exemple quand deux automates ne sont pas équivalents) et les noms `language_equals`, `language_subset`, `language_disjoint`, `is_isomorphic`, `minimize`.

## Ce qui n'est pas traité

Le cahier des charges mentionne aussi des idées qui ne figurent pas dans les 62 algorithmes numérotés et que cette extension ne couvre pas : une interface `Language` commune, `firstpos` et `followpos` sur les expressions régulières, une fonction `simplify` publique (la simplification est faite automatiquement par `union`, `concat` et `star`), les grammaires algébriques (`ContextFreeGrammar`) et les extensions pour les automates à pile et les machines de Turing.


# 8. Tableau des complexités

|Fonction|Complexité|
|---|---|
|`trace`|O(\|w\|) pour un DFA, O(\|w\| · \|Q\|²) pour un NFA.|
|`run`|Celle de `trace`.|
|`print_trace`|Celle de `trace`.|
|`is_complete`|O(\|Q\| · \|Σ\|)|
|`complete`|O(\|Q\| · \|Σ\|)|
|`complemented`|O(\|Q\| · \|Σ\|)|
|`accessible_states`|O(\|Q\| + \|E\|), avec \|E\| le nombre de transitions.|
|`is_accessible`|O(\|Q\| + \|E\|)|
|`reachable_from`|O(\|Q\| + \|E\|)|
|`coaccessible_states`|O(\|Q\| + \|E\|)|
|`is_coaccessible`|O(\|Q\| + \|E\|)|
|`useful_states`|O(\|Q\| + \|E\|)|
|`trim`|O(\|Q\| + \|E\|)|
|`is_trim`|O(\|Q\| + \|E\|)|
|`epsilon_closure`|O(\|Q\| + \|E\|)|
|`epsilon_closure_of_set`|O(\|Q\| + \|E\|)|
|`is_deterministic`|O(1)|
|`determinize`|O(2^\|Q\| · \|Σ\|) au pire.|
|`without_epsilon`|O(\|Q\|³ · \|Σ\|)|
|`minimized`|O(\|Q\|² · \|Σ\|)|
|`is_minimal`|O(\|Q\|² · \|Σ\|)|
|`brzozowski_minimized`|O(2^\|Q\| · \|Σ\|) au pire, à cause des deux déterminisations.|
|`equivalence_classes`|O(\|Q\|² · \|Σ\|) : au plus \|Q\| tours de raffinement.|
|`are_equivalent_states`|O(\|Q\|² · \|Σ\|)|
|`states_distinguishing_word`|O(\|Q\|² · \|Σ\|) : parcours en largeur des couples d'états.|
|`distinguishable_pairs`|O(\|Q\|² · \|Σ\|)|
|`distinguishing_word`|O(\|Q1\| · \|Q2\| · \|Σ\|)|
|`is_equivalent`|O(\|Q1\| · \|Q2\| · \|Σ\|)|
|`is_included_in`|O(\|Q1\| · \|Q2\| · \|Σ\|)|
|`is_disjoint_from`|O(\|Q1\| · \|Q2\| · \|Σ\|)|
|`is_universal`|O(\|Q\| · \|Σ\|)|
|`is_isomorphic_to`|O(\|Q\| · \|Σ\|)|
|`successors`|O(\|E\|)|
|`predecessors`|O(\|E\|)|
|`bfs_order`|O(\|Q\| + \|E\|)|
|`dfs_order`|O(\|Q\| + \|E\|)|
|`dfs_order_recursive`|O(\|Q\| + \|E\|)|
|`strongly_connected_components`|O(\|Q\| + \|E\|)|
|`has_cycle`|O(\|Q\| + \|E\|)|
|`has_cycle_from`|O(\|Q\| + \|E\|)|
|`is_empty`|O(\|Q\| + \|E\|)|
|`is_infinite`|O(\|Q\| + \|E\|)|
|`is_finite`|O(\|Q\| + \|E\|)|
|`shortest_word`|O(\|Q\| + \|E\|)|
|`is_prefix_closed`|O(\|Q\| + \|E\|)|
|`prefix_closed_sublanguage`|O(\|Q\| · \|Σ\|)|
|`quotient_left`|O(\|word\| + \|Q\| · \|Σ\|)|
|`quotient_right`|O(\|Q\| · \|word\| + \|Q\| · \|Σ\|)|
|`concatenate`|O(2^(\|Q1\| + \|Q2\|)) au pire, à cause de la déterminisation.|
|`kleene_star`|O(2^\|Q\|) au pire, à cause de la déterminisation.|
|`reverse`|O(2^\|Q\|) au pire, à cause de la déterminisation.|
|`mirror`|O(\|Q\| + \|E\|)|
|`product`|O(\|Q1\| · \|Q2\| · \|Σ\|)|
|`shuffle`|O((\|Q1\| · \|E2\| + \|Q2\| · \|E1\|)), avec \|E\| le nombre de transitions.|
|`sub_automaton`|O(\|Q\| + \|E\|)|
|`solve_arden`|O(\|a\| + \|b\|)|
|`equation_system`|O(\|Q\| + \|E\| log \|E\|)|
|`to_regex_arden`|O(\|Q\|³) opérations sur des expressions, dont la taille peut croître vite (jusqu'à exponentiellement dans le pire cas).|
|`to_regex_elimination`|O(\|Q\|³) opérations sur des expressions, dont la taille peut croître vite.|
|`to_regex`|O(\|Q\|³) opérations sur des expressions.|
|`to_grammar`|O(\|Q\| + \|E\| log \|E\|)|
|`from_grammar`|O(taille de la grammaire)|
|`accepting_path`|O((\|w\| + 1) · (\|Q\| + \|E\|))|
|`derivation`|Celle de `accepting_path`.|
|`derivation_tree`|Celle de `accepting_path`.|
|`nerode_classes`|O(\|Q\|² · \|Σ\|)|
|`nerode_index`|O(\|Q\|² · \|Σ\|)|
|`residual_automaton`|O(\|Q\|⁴ · \|Σ\|) dans le pire cas, avec \|Q\| le nombre d'états du DFA minimal.|
|`find_morphism`|O(\|Q\| · \|Σ\|)|
|`is_morphism`|O(\|Q\| · \|Σ\|)|
|`syntactic_monoid`|O(\|M\| · \|Q\| · \|Σ\|), avec \|M\| la taille du monoïde (au plus \|Q\|^\|Q\|).|
|`syntactic_monoid_size`|Celle de `syntactic_monoid`.|
|`is_aperiodic`|O(\|M\| · \|Q\|²)|
|`to_dot`|O(\|Q\| log \|Q\| + \|E\| log \|E\|)|
|`save_image`|O(\|Q\| + \|E\|) pour l'écriture, plus le temps de Graphviz.|
|`to_tikz`|O(\|Q\| log \|Q\| + \|E\| log \|E\|)|
|`save_tikz`|O(\|Q\| + \|E\|)|
|`animate`|Celle de `trace`, plus le temps de Graphviz.|
|`language_equals`|Celle de `is_equivalent`.|
|`language_subset`|Celle de `is_included_in`.|
|`language_disjoint`|Celle de `is_disjoint_from`.|
|`is_isomorphic`|Celle de `is_isomorphic_to`.|
|`minimize`|O(\|Q\|² · \|Σ\|)|
|`ExtendedGNFA.from_automaton`|O(\|Q\|² + \|E\|)|
|`ExtendedGNFA.eliminate_state`|O(\|Q\|²) opérations sur des expressions.|
|`ExtendedGNFA.elimination_steps`|O(\|Q\|³) opérations sur des expressions.|
|`ExtendedGNFA.to_regex`|O(\|Q\|³) opérations sur des expressions.|
|`regex.parse`|O(\|text\|)|
|`Regex.nullable`|O(taille de l'expression)|
|`Regex.derivative`|O(taille de l'expression)|
|`Regex.derivative_word`|O(\|word\| · taille de l'expression)|
|`Regex.matches`|O(\|word\| · taille de l'expression)|
|`Regex.trace`|O(\|word\| · taille de l'expression)|
|`Regex.print_trace`|O(\|word\| · taille de l'expression)|
|`Regex.to_nfa`|O(n), avec n la taille de l'expression.|
|`Regex.to_dfa`|O(n · \|Σ\| · taille), avec n le nombre de dérivées distinctes.|
|`Regex.letters`|O(taille de l'expression)|
|`regex.union`|O(n log n), avec n le nombre de termes.|
|`regex.concat`|O(n), avec n le nombre de facteurs.|
|`regex.star`|O(1)|

*Notation : |Q| nombre d'états, |Σ| taille de l'alphabet, |E| nombre de transitions.*

# 9. Tests et qualité

Les tests sont écrits avec **pytest**, un fichier par thème dans `tests/`. Chaque algorithme est testé sur les cas demandés par le cahier des charges : cas minimal (un seul état), cas classique, cas limite (automate incomplet), langage vide, état inaccessible, état puits, plusieurs composantes connexes. Les erreurs attendues (`ValueError`) sont testées aussi.

```bash
python -m pytest -q                                              # 274 tests
python -m pycodestyle --max-line-length=79 automata_extensions tests
python -m pyflakes automata_extensions tests
```

| Fichier de tests | Thème |
|---|---|
| `test_execution.py` | trace d'un mot |
| `test_completion.py` | complétion, complément |
| `test_accessibility.py` | accessibilité, émondage |
| `test_determinization.py` | ε-fermeture, déterminisation, suppression des ε |
| `test_minimization.py` | minimisation (Moore et Brzozowski) |
| `test_equivalence.py` | états équivalents |
| `test_comparison.py` | équivalence, inclusion, isomorphisme |
| `test_graph.py` | parcours, cycles, composantes connexes |
| `test_language.py` | préfixe-clos, quotients |
| `test_operations.py` | concaténation, étoile, miroir, opérations d'automata-lib |
| `test_reverse.py` | miroir |
| `test_subautomaton.py` | sous-automate |
| `test_arden.py` | expression régulière d'un automate |
| `test_grammar.py` | grammaires |
| `test_regex.py` | expressions régulières et dérivées |
| `test_export.py` | DOT, images, TikZ |
| `test_product.py` | produit cartésien |
| `test_elimination.py` | regex par élimination d'états, `run`, noms de l'énoncé |
| `test_thompson.py` | construction de Thompson |
| `test_derivation.py` | dérivations, arbres de dérivation, système d'équations |
| `test_nerode.py` | classes de Myhill–Nerode |
| `test_residual.py` | automate résiduel |
| `test_morphism.py` | morphismes |
| `test_monoid.py` | monoïde syntaxique |
| `test_gnfa.py` | GNFA et élimination d'états |
| `test_shuffle.py` | mélange de langages |
| `test_animation.py` | animation HTML |

Les algorithmes ont aussi été comparés à des vérifications indépendantes sur des milliers d'automates tirés au hasard (par exemple : minimisation de Moore contre Brzozowski, dérivées contre le module `re` de Python, produit et sous-langage préfixe-clos contre un calcul mot par mot, expressions régulières obtenues par Arden et par élimination d'états contre l'automate de départ, mélange contre un calcul par force brute).

## Limites connues

- Les dessins PNG, SVG et PDF demandent Graphviz (l'animation HTML aussi, pour le dessin de l'automate : sans Graphviz, la page s'affiche sans dessin). Les fichiers TikZ demandent LaTeX.
- `dfs_order_recursive` est limité par la profondeur de récursion de Python (environ 1000 états à la suite) ; `dfs_order` n'a pas cette limite.
- `to_regex_arden` et `to_regex_elimination` peuvent produire de grandes expressions (la taille peut croître exponentiellement dans le pire cas).
- `residual_automaton` a une complexité en O(|Q|⁴·|Σ|) : il est destiné à de petits automates.
- Sur un `ExtendedGNFA`, la lecture de mots (`accepts_input`, `trace`, `run`, `animate`) n'a pas de sens et n'est pas supportée.
- `determinize`, `concatenate`, `kleene_star` et `reverse` sur les DFA passent par une construction des sous-ensembles dont la taille peut être exponentielle.
- Les lettres des alphabets sont des caractères uniques ; les expressions régulières ne gèrent pas `+ ? . [ ] { }`.

## Licence

MIT. Le projet s'appuie sur automata-lib, © Caleb Evans, également sous licence MIT.
