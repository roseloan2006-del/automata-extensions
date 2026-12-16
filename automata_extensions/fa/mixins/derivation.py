"""Dérivations et arbres de dérivation d'un mot dans la grammaire."""

from __future__ import annotations

from collections import deque

from .._types import State


class DerivationMixin:
    """Comment la grammaire de l'automate engendre un mot."""

    def accepting_path(
        self, word: str
    ) -> list[tuple[State, str, State]] | None:
        """
        Cherche un chemin acceptant pour un mot.

        Parameters
        ----------
        word : str
            Le mot à lire.

        Returns
        -------
        list or None
            Les transitions (p, lettre, q) du plus court chemin acceptant,
            la lettre valant "" pour une ε-transition. None si le mot est
            refusé.

        Complexity
        ----------
        O((|w| + 1) · (|Q| + |E|))
        """
        edges: dict[State, list[tuple[str, State]]] = {}
        for p, q, symbol in self.iter_transitions():
            edges.setdefault(p, []).append((symbol or "", q))
        start = (self.initial_state, 0)
        parent: dict = {start: None}
        queue = deque([start])
        while queue:
            node = queue.popleft()
            state, index = node
            if index == len(word) and state in self.final_states:
                path = []
                while parent[node] is not None:
                    before, step = parent[node]
                    path.append((before[0], step, state))
                    node, state = before, before[0]
                path.reverse()
                return path
            for symbol, target in edges.get(state, []):
                if symbol == "":
                    following = (target, index)
                elif index < len(word) and word[index] == symbol:
                    following = (target, index + 1)
                else:
                    continue
                if following not in parent:
                    parent[following] = (node, symbol)
                    queue.append(following)
        return None

    def derivation(self, word: str) -> list[str] | None:
        """
        Écrit la dérivation gauche d'un mot dans la grammaire de l'automate.

        Chaque état est un non-terminal (voir `to_grammar`). Une forme
        est le début du mot déjà produit, suivi du non-terminal restant.
        La dernière forme est le mot lui-même (« ε » pour le mot vide).

        Parameters
        ----------
        word : str
            Le mot à dériver.

        Returns
        -------
        list of str or None
            Les formes successives, par exemple ["0", "a1", "ab0", "ab"].
            None si le mot n'est pas dans le langage.

        Complexity
        ----------
        Celle de `accepting_path`.
        """
        path = self.accepting_path(word)
        if path is None:
            return None
        forms = [self._name(self.initial_state)]
        produced = ""
        for _, symbol, target in path:
            produced += symbol
            forms.append(produced + self._name(target))
        forms.append(produced or "ε")
        return forms

    def derivation_tree(self, word: str) -> str | None:
        """
        Dessine l'arbre de dérivation d'un mot.

        Chaque non-terminal a pour enfants la lettre lue puis le
        non-terminal suivant (ou « ε » à la fin du mot).

        Parameters
        ----------
        word : str
            Le mot à dériver.

        Returns
        -------
        str or None
            L'arbre en texte, une ligne par nœud, ou None si le mot est
            refusé.

        Complexity
        ----------
        Celle de `accepting_path`.
        """
        path = self.accepting_path(word)
        if path is None:
            return None
        lines = [self._name(self.initial_state)]
        prefix = ""
        for _, symbol, target in path:
            if symbol:
                lines.append(f"{prefix}├── {symbol}")
            lines.append(f"{prefix}└── {self._name(target)}")
            prefix += "    "
        lines.append(f"{prefix}└── ε")
        return "\n".join(lines)

    def _name(self, state: State) -> str:
        """Nom d'un état comme non-terminal, sans espace."""
        return self._show(state).replace(" ", "")
