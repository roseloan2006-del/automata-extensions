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