"""Classes de Myhill-Nerode et quotients du langage."""

from __future__ import annotations

from .._types import SelfT


class NerodeMixin:
    """Quotients du langage d'un automate déterministe."""

    def nerode_classes(self: SelfT) -> dict[str, SelfT]:
        """
        Calcule les classes de Myhill-Nerode du langage.

        Deux mots u et v sont équivalents si, pour tout mot w, uw et vw
        sont tous deux dans le langage ou tous deux hors du langage.
        Chaque classe correspond à un état du DFA minimal. On la
        représente par son plus court mot (le plus petit dans l'ordre
        alphabétique à longueur égale) et par le quotient à gauche
        « u⁻¹L », qui est le langage reconnu à partir de cette classe.

        Returns
        -------
        dict
            Pour chaque classe, son mot représentant (clé) et le DFA du
            quotient « u⁻¹L » (valeur). Le nombre de classes est l'indice
            du langage.

        Complexity
        ----------
        O(|Q|² · |Σ|)

        References
        ----------
        Nerode, A. Linear automaton transformations (1958).
        """
        dfa = self.complete()
        index = {}
        for number, block in enumerate(dfa.equivalence_classes()):
            for state in block:
                index[state] = number
        found: dict[int, str] = {}
        seen = {dfa.initial_state: ""}
        queue = [dfa.initial_state]
        for state in queue:
            word = seen[state]
            found.setdefault(index[state], word)
            for symbol in sorted(dfa.input_symbols):
                target = dfa.transitions[state][symbol]
                if target not in seen:
                    seen[target] = word + symbol
                    queue.append(target)
        words = sorted(found.values(), key=lambda w: (len(w), w))
        return {word: dfa.quotient_left(word) for word in words}

    def nerode_index(self) -> int:
        """
        Donne l'indice du langage : son nombre de classes de Nerode.

        Returns
        -------
        int
            Le nombre d'états du DFA minimal accessible.

        Complexity
        ----------
        O(|Q|² · |Σ|)
        """
        return len(self.nerode_classes())
