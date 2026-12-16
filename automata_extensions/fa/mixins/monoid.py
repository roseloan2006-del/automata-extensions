"""Monoïde syntaxique d'un langage régulier."""

from __future__ import annotations

from .._types import State


class MonoidMixin:
    """Monoïde de transitions d'un automate déterministe."""

    def syntactic_monoid(self) -> dict[str, tuple[State, ...]]:
        """
        Calcule le monoïde syntaxique du langage.

        C'est le monoïde de transitions du DFA minimal complet. Chaque mot
        w agit sur les états : « q -> δ(q, w) ». Deux mots qui agissent
        pareil sont le même élément du monoïde. On représente chaque
        élément par son plus court mot, et par l'image des états (triés
        par nom) quand on lit ce mot.

        Returns
        -------
        dict
            Pour chaque élément, son mot représentant (clé, « » pour
            l'élément neutre) et la liste des images des états (valeur).

        Complexity
        ----------
        O(|M| · |Q| · |Σ|), avec |M| la taille du monoïde (au plus |Q|^|Q|).

        References
        ----------
        Pin, J.-É. Mathematical Foundations of Automata Theory (2022).
        """
        dfa = self.minimized()
        order = sorted(dfa.states, key=str)
        identity = tuple(order)
        elements = {identity: ""}
        queue = [identity]
        for element in queue:
            word = elements[element]
            for symbol in sorted(dfa.input_symbols):
                image = tuple(dfa.transitions[q][symbol] for q in element)
                if image not in elements:
                    elements[image] = word + symbol
                    queue.append(image)
        return {word: image for image, word in elements.items()}

    def syntactic_monoid_size(self) -> int:
        """
        Donne le nombre d'éléments du monoïde syntaxique.

        Returns
        -------
        int
            La taille du monoïde.

        Complexity
        ----------
        Celle de `syntactic_monoid`.
        """
        return len(self.syntactic_monoid())

    def is_aperiodic(self) -> bool:
        """
        Teste si le monoïde syntaxique est apériodique.

        Un monoïde est apériodique si chaque élément x vérifie
        « x^n = x^(n+1) » pour un entier n. Par le théorème de
        Schützenberger, c'est équivalent à dire que le langage est
        « sans étoile » : on peut l'écrire avec l'union, le complémentaire
        et la concaténation, sans étoile de Kleene.

        Returns
        -------
        bool
            Vrai si aucun élément n'a de période supérieure à 1.

        Complexity
        ----------
        O(|M| · |Q|²)

        References
        ----------
        Schützenberger, M.-P. On finite monoids having only trivial
        subgroups (1965).
        """
        dfa = self.minimized()
        order = sorted(dfa.states, key=str)
        position = {q: i for i, q in enumerate(order)}
        for image in self.syntactic_monoid().values():
            current = image
            seen = []
            while current not in seen:
                seen.append(current)
                current = tuple(current[position[q]] for q in image)
            cycle = len(seen) - seen.index(current)
            if cycle > 1:
                return False
        return True
