# Documentation de automata-extensions

Les exemples se lancent depuis la racine du projet et utilisent `exemples.py` :
- `dfa` accepte uniquement « ab » ; son état `x` est inatteignable.
- `nfa` accepte les mots finissant par « a » et contient une ε-transition.

## Classes

### ExtendedDFA
Automate déterministe d'automata-lib, avec les méthodes ci-dessous.
```python
from exemples import dfa
print(type(dfa).__name__)  # ExtendedDFA
```

### ExtendedNFA
Automate non déterministe d'automata-lib, avec les méthodes ci-dessous.
```python
from exemples import nfa
print(type(nfa).__name__)  # ExtendedNFA
```

## Exécution (DFA et NFA)

### trace(word)
Liste des états traversés. Temps linéaire en la longueur du mot pour un DFA.
```python
from exemples import dfa
print(dfa.trace("ab"))  # ['0', '1', '2']
```

### print_trace(word)
Affiche chaque étape et le verdict.
```python
from exemples import nfa
nfa.print_trace("ba")
```

## Complétion (DFA)
Pour n états et k lettres, ces opérations sont en O(n·k).

### is_complete()
Vrai si chaque état a une transition pour chaque lettre.
```python
from exemples import dfa
print(dfa.is_complete())  # False
```

### complete(sink="puits")
Ajoute les transitions manquantes vers un état puits.
```python
from exemples import dfa
print(dfa.complete().is_complete())  # True
```

### complemented()
Complète, puis échange états finaux et non finaux.
```python
from exemples import dfa
print(dfa.complemented().accepts_input("ab"))  # False
```

## Accessibilité (DFA et NFA)
Parcours du graphe avec une pile, en O(n·m) pour n états et m transitions.

### accessible_states()
États atteignables depuis l'état initial.
```python
from exemples import dfa
print(sorted(dfa.accessible_states()))  # ['0', '1', '2']
```

### coaccessible_states()
États menant à un état final (parcours à l'envers).
```python
from exemples import dfa
print(sorted(dfa.coaccessible_states()))  # ['0', '1', '2', 'x']
```

### useful_states()
Intersection des deux ensembles précédents.
```python
from exemples import dfa
print(sorted(dfa.useful_states()))  # ['0', '1', '2']
```

### trim()
Supprime les états inutiles (l'état initial est toujours gardé).
```python
from exemples import dfa
print(sorted(dfa.trim().states))  # ['0', '1', '2']
```

## Transformations

### determinize() (NFA)
Construction des sous-ensembles (d'automata-lib). Jusqu'à 2^n états.
```python
from exemples import nfa
print(len(nfa.determinize().states))  # 3
```

### without_epsilon() (NFA)
Remplace les ε-transitions par des transitions directes, en temps polynomial.
```python
from exemples import nfa
print(nfa.without_epsilon().accepts_input("ba"))  # True
```

### minimized() (DFA)
Automate minimal, calculé par automata-lib.
```python
from exemples import nfa
print(len(nfa.determinize().minimized().states))  # 2
```

### is_minimal() (DFA)
Vrai si le nombre d'états est déjà minimal.
```python
from exemples import nfa
print(nfa.determinize().minimized().is_minimal())  # True
```

## Comparaison (DFA)
Parcours des couples d'états, en O(n1·n2·k). Les alphabets doivent être identiques.

### distinguishing_word(other)
Plus court mot accepté par un seul des deux automates, sinon None.
```python
from exemples import dfa
print(dfa.distinguishing_word(dfa.complemented()) == "")  # True (mot vide)
```

### is_equivalent(other)
```python
from exemples import dfa
print(dfa.is_equivalent(dfa.complete()))  # True
```

### is_included_in(other)
```python
from exemples import dfa
print(dfa.is_included_in(dfa))  # True
```

## Export (DFA et NFA)

### to_dot()
Description Graphviz de l'automate.
```python
from exemples import nfa
print(nfa.to_dot())
```

### save_image(name, fmt="png")
Écrit le fichier DOT, puis l'image si Graphviz est installé.
```python
from exemples import dfa
print(dfa.save_image("mon_dfa"))  # mon_dfa.png avec Graphviz
```

## Opérations sur le langage

### mirror() (DFA et NFA)
NFA des mots lus à l'envers.
```python
from exemples import dfa
print(dfa.mirror().accepts_input("ba"))  # True
```

### is_prefix_closed() (DFA)
```python
from exemples import dfa
print(dfa.is_prefix_closed())  # False
```

### quotient_left(word) (DFA)
```python
from exemples import dfa
print(dfa.quotient_left("a").accepts_input("b"))  # True
```

### quotient_right(word) (DFA)
```python
from exemples import dfa
print(dfa.quotient_right("b").accepts_input("a"))  # True
```

### to_regex_arden() (DFA et NFA)
Expression régulière par le lemme d'Arden, non simplifiée (sa taille peut croître exponentiellement). Les lettres ne doivent pas être des symboles d'expression régulière.
```python
from exemples import dfa
print(dfa.to_regex_arden())  # ab
```

## Grammaires régulières

### to_grammar() (DFA et NFA)
Grammaire linéaire à droite de l'automate émondé.
```python
from exemples import dfa
print(dfa.to_grammar())
```

### from_grammar(text, input_symbols=None) (NFA)
NFA construit depuis une grammaire. Symboles séparés par des espaces.
```python
from automata_extensions.fa.nfa import ExtendedNFA
print(ExtendedNFA.from_grammar("S -> a S | b").accepts_input("aab"))  # True
```

## États équivalents (DFA)
Deux états sont équivalents s'ils acceptent les mêmes mots. Partition de Moore, en O(n²·k) au pire pour n états et k lettres. Un automate incomplet est d'abord complété.

### equivalence_classes()
Liste des classes d'états équivalents.
```python
from exemples import td6
print([sorted(c) for c in td6.equivalence_classes()])  # [['1'], ['2'], ['3', '4']]
```

### are_equivalent_states(p, q)
```python
from exemples import td6
print(td6.are_equivalent_states("3", "4"))  # True
```

### states_distinguishing_word(p, q)
Plus court mot accepté depuis un seul des deux états, sinon None.
```python
from exemples import td6
print(td6.states_distinguishing_word("1", "2"))  # b
```

## Graphe (DFA et NFA)
Les parcours et les composantes sont en O(n + m) pour n états et m transitions.

### successors(state) et predecessors(state)
États atteints en une transition, et états qui y mènent.
```python
from exemples import td6
print(sorted(td6.successors("2")))    # ['2', '3']
print(sorted(td6.predecessors("2")))  # ['1', '2']
```

### bfs_order() et dfs_order()
États accessibles, en parcours en largeur et en profondeur.
```python
from exemples import td6
print(td6.bfs_order())  # ['1', '2', '3', '4']
print(td6.dfs_order())  # ['1', '2', '3', '4']
```

### strongly_connected_components()
Groupes d'états qui s'atteignent tous mutuellement (algorithme de Kosaraju).
```python
from exemples import td6
print([sorted(c) for c in td6.strongly_connected_components()])
# [['1'], ['2'], ['3', '4']]
```

### is_infinite()
Vrai si le langage est infini : un état utile doit être sur un cycle qui lit au moins une lettre. Un cycle d'ε-transitions seules ne compte pas. Complexité O(n·m).
```python
from exemples import td6
print(td6.is_infinite())  # True
```

### shortest_word()
Plus court mot accepté, ou None si le langage est vide. Les ε ne comptent pas dans la longueur.
```python
from exemples import nfa
print(nfa.shortest_word())  # a
```

## Expressions régulières par dérivées (module regex)
La dérivée d'une expression par une lettre `a` décrit ce qu'il reste à lire après `a`. Syntaxe : lettres, `|`, `*`, parenthèses, `ε` ou `()` pour le mot vide, `∅` pour le langage vide. Les opérateurs `+`, `?`, `.`, `[]`, `{}` et `\` ne sont pas pris en charge. Les expressions sont simplifiées à chaque étape. Le nombre de dérivées est fini, mais peut être exponentiel dans la taille de l'expression.

### parse(texte)
Lit une expression. Lève `ValueError` si la syntaxe est incorrecte.
```python
from automata_extensions.regex import parse
print(parse("a|a"), parse("a∅"), parse("(a*)*"))  # a ∅ a*
```

### nullable()
Vrai si le mot vide est accepté.
```python
from automata_extensions.regex import parse
print(parse("(a|b)*a").nullable())  # False
```

### derivative(lettre) et derivative_word(mot)
```python
from automata_extensions.regex import parse
print(parse("(a|b)*a").derivative("a"))         # (a|b)*a|ε
print(parse("(a|b)*a").derivative_word("ba"))   # (a|b)*a|ε
```

### matches(mot)
```python
from automata_extensions.regex import parse
print(parse("(a|b)*a").matches("bba"))  # True
```

### trace(mot) et print_trace(mot)
Dérivées successives, puis verdict.
```python
from automata_extensions.regex import parse
parse("(a|b)*a").print_trace("ba")
```

### to_dfa(input_symbols=None)
DFA dont les états sont les dérivées. Renvoie un `ExtendedDFA` : toutes les autres méthodes s'y appliquent. L'alphabet par défaut est celui de l'expression.
```python
from automata_extensions.regex import parse
print(len(parse("(a|b)*abb").to_dfa().states))  # 4
```