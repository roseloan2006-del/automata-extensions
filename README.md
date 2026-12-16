# automata-extensions

Extension de la bibliothèque [automata-lib](https://github.com/caleb531/automata) de Caleb Evans (licence MIT), inspirée du logiciel [AUDE](https://aude.imag.fr/).

## Fonctionnalités
- Trace d'exécution d'un mot (DFA et NFA)
- Complétion et complément (DFA)
- États accessibles, coaccessibles, utiles, et émondage
- Déterminisation, minimisation, suppression des ε-transitions
- Comparaison, inclusion et contre-exemple
- Export DOT et image
- Miroir, préfixe-clos, quotients
- Expression régulière par le lemme d'Arden
- Grammaires régulières

## Installation
Python 3.10 ou plus, automata-lib 9.2.0.

```
git clone https://github.com/TON_COMPTE/automata-extensions.git
cd automata-extensions
python -m pip install -r requirements.txt
```

## Exemple
Mots contenant un nombre pair de « a » (voir `demo.py`) :

```mermaid
stateDiagram-v2
    [*] --> pair
    pair --> impair: a
    impair --> pair: a
    pair --> pair: b
    impair --> impair: b
    pair --> [*]
```

Autres exemples : `demo2.py` à `demo9.py`. Documentation : `DOCUMENTATION.pdf`.

## Tests
```
python -m pytest
```

Projet réalisé avec l'aide d'une IA, comme le prévoit le sujet.