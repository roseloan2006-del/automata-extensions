"""Exécution d'un mot sur un automate fini."""

from __future__ import annotations

from automata.base.exceptions import RejectionException

from .._types import State


class ExecutionMixin:
    """Lecture d'un mot état par état, pour un DFA ou un NFA."""

    def trace(self, word: str) -> list[State]:
        """
        Calcule les états traversés en lisant un mot.

        Parameters
        ----------
        word : str
            Le mot à lire.

        Returns
        -------
        list
            Les états visités, en commençant par l'état initial. Pour un
            NFA, chaque élément est un ensemble d'états. La liste s'arrête
            à la dernière étape possible si le mot est refusé avant sa fin.

        Complexity
        ----------
        O(|w|) pour un DFA, O(|w| · |Q|²) pour un NFA.
        """
        states: list[State] = []
        try:
            for state in self.read_input_stepwise(word):
                if state is None:
                    break  # aucune transition possible
                states.append(state)
        except RejectionException:
            pass  # mot refusé : on garde le chemin parcouru
        return states

    def run(self, word: str) -> str:
        """
        Résume l'exécution d'un mot sur une seule ligne.

        Parameters
        ----------
        word : str
            Le mot à lire.

        Returns
        -------
        str
            Les états traversés séparés par « → », suivis de « accepté »
            ou « refusé ». Exemple : « q0 → q1 → q0 → accepté ».

        Complexity
        ----------
        Celle de `trace`.
        """
        path = " → ".join(self._show(state) for state in self.trace(word))
        verdict = "accepté" if self.accepts_input(word) else "refusé"
        return f"{path} → {verdict}"

    def print_trace(self, word: str) -> None:
        """
        Affiche chaque étape de la lecture d'un mot, puis le verdict.

        Parameters
        ----------
        word : str
            Le mot à lire.

        Complexity
        ----------
        Celle de `trace`.
        """
        states = self.trace(word)
        print("départ :", self._show(states[0]))
        for symbol, state in zip(word, states[1:]):
            print(f"lit {symbol} -> {self._show(state)}")
        print("accepté" if self.accepts_input(word) else "refusé")

    @staticmethod
    def _show(state: State) -> str:
        """Rend lisible un état (DFA) ou un ensemble d'états (NFA)."""
        if isinstance(state, frozenset):
            return "{" + ", ".join(sorted(map(str, state))) + "}"
        return str(state)
