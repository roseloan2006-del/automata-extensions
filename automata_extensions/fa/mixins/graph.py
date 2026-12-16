"""Parcours, cycles, composantes connexes et mots les plus courts."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable

from .._types import State


class GraphMixin:
    """Vue « graphe » d'un automate : états = sommets, transitions = arcs."""

    def successors(self, state: State) -> frozenset[State]:
        """
        Donne les états atteignables en une transition.

        Parameters
        ----------
        state : State
            L'état de départ.

        Returns
        -------
        frozenset
            Les états q tels qu'une transition mène de state à q.

        Raises
        ------
        ValueError
            Si l'état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|E|)
        """
        self._check_state(state)
        return frozenset(
            q for p, q, _ in self.iter_transitions() if p == state
        )

    def predecessors(self, state: State) -> frozenset[State]:
        """
        Donne les états qui ont une transition vers state.

        Parameters
        ----------
        state : State
            L'état d'arrivée.

        Returns
        -------
        frozenset
            Les états p tels qu'une transition mène de p à state.

        Raises
        ------
        ValueError
            Si l'état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|E|)
        """
        self._check_state(state)
        return frozenset(
            p for p, q, _ in self.iter_transitions() if q == state
        )

    def bfs_order(self) -> list[State]:
        """
        Liste les états accessibles dans l'ordre d'un parcours en largeur.

        Les transitions sont explorées par lettre croissante : le parcours
        est donc toujours le même pour un automate donné.

        Returns
        -------
        list
            Les états accessibles, de l'état initial vers les plus
            éloignés.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        adjacency = self._adjacency()
        order = [self.initial_state]
        seen = {self.initial_state}
        queue = deque(order)
        while queue:
            for _, target in adjacency[queue.popleft()]:
                if target not in seen:
                    seen.add(target)
                    order.append(target)
                    queue.append(target)
        return order

    def dfs_order(self) -> list[State]:
        """
        Liste les états accessibles dans l'ordre d'un parcours en profondeur.

        Version avec une pile explicite : elle ne dépend pas de la limite
        de récursion de Python.

        Returns
        -------
        list
            Les états accessibles, dans l'ordre de première visite.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        adjacency = self._adjacency()
        order: list[State] = []
        seen: set[State] = set()
        stack = [self.initial_state]
        while stack:
            state = stack.pop()
            if state in seen:
                continue
            seen.add(state)
            order.append(state)
            # on empile à l'envers pour visiter les premiers voisins d'abord
            for _, target in reversed(adjacency[state]):
                stack.append(target)
        return order

    def dfs_order_recursive(self) -> list[State]:
        """
        Liste les états accessibles par un parcours en profondeur récursif.

        Donne le même ordre que `dfs_order`. La récursion est limitée par
        la profondeur maximale de Python (environ 1000 états à la suite) :
        pour de très grands automates, préférer `dfs_order`.

        Returns
        -------
        list
            Les états accessibles, dans l'ordre de première visite.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        adjacency = self._adjacency()
        order: list[State] = []
        seen: set[State] = set()

        def visit(state: State) -> None:
            seen.add(state)
            order.append(state)
            for _, target in adjacency[state]:
                if target not in seen:
                    visit(target)

        visit(self.initial_state)
        return order

    def strongly_connected_components(self) -> list[frozenset[State]]:
        """
        Calcule les composantes fortement connexes (algorithme de Kosaraju).

        Deux états sont dans la même composante s'ils sont atteignables
        l'un depuis l'autre. Tous les états sont comptés, accessibles ou
        non.

        Returns
        -------
        list of frozenset
            Les composantes, triées par leur plus petit état.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Sharir, M. A strong-connectivity algorithm and its applications
        in data flow analysis (1981).
        """
        edges = [(p, q) for p, q, _ in self.iter_transitions()]
        return self._components(self.states, edges)

    def has_cycle(self) -> bool:
        """
        Teste si le graphe de l'automate contient un cycle.

        Un cycle est un chemin non vide qui revient à son point de départ.
        Une boucle sur un seul état en est un. Tous les états sont
        considérés, accessibles ou non.

        Returns
        -------
        bool
            Vrai s'il existe un cycle.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return bool(self._cyclic_states())

    def has_cycle_from(self, state: State) -> bool:
        """
        Teste si un cycle est atteignable depuis un état.

        Parameters
        ----------
        state : State
            L'état de départ, qui peut lui-même être sur le cycle.

        Returns
        -------
        bool
            Vrai si un cycle est accessible depuis state.

        Raises
        ------
        ValueError
            Si l'état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return bool(self.reachable_from(state) & self._cyclic_states())

    def is_empty(self) -> bool:
        """
        Teste si le langage de l'automate est vide.

        Returns
        -------
        bool
            Vrai si aucun état final n'est accessible.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return not (self.accessible_states() & self.final_states)

    def is_infinite(self) -> bool:
        """
        Teste si le langage contient une infinité de mots.

        On ne garde que les états utiles (accessibles et coaccessibles).
        Le langage est infini si l'un d'eux est sur un cycle qui lit au
        moins une lettre : on peut alors répéter ce cycle sans fin.

        Returns
        -------
        bool
            Vrai si le langage est infini.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        useful = self.useful_states()
        edges = [
            (p, q, s)
            for p, q, s in self.iter_transitions()
            if p in useful and q in useful
        ]
        components = self._components(useful, [(p, q) for p, q, _ in edges])
        number = {s: i for i, c in enumerate(components) for s in c}
        return any(s != "" and number[p] == number[q] for p, q, s in edges)

    def is_finite(self) -> bool:
        """
        Teste si le langage est fini (le langage vide est fini).

        Returns
        -------
        bool
            Vrai si le langage contient un nombre fini de mots.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return not self.is_infinite()

    def shortest_word(self) -> str | None:
        """
        Cherche le plus court mot accepté (DFA ou NFA).

        Parcours en largeur sur les états. Une ε-transition ne coûte rien :
        elle passe devant dans la file.

        Returns
        -------
        str or None
            Le plus court mot accepté, ou None si le langage est vide.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        adjacency = self._adjacency()
        queue = deque([(self.initial_state, "")])
        seen: set[State] = set()
        while queue:
            state, word = queue.popleft()
            if state in seen:
                continue
            seen.add(state)
            if state in self.final_states:
                return word
            for symbol, target in adjacency[state]:
                if symbol == "":
                    queue.appendleft((target, word))
                else:
                    queue.append((target, word + symbol))
        return None

    def _cyclic_states(self) -> frozenset[State]:
        """
        Trouve les états situés sur au moins un cycle.

        Returns
        -------
        frozenset
            Les états d'une composante de plus d'un état, ou ayant une
            boucle sur eux-mêmes.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        loops = {p for p, q, _ in self.iter_transitions() if p == q}
        cyclic = set(loops)
        for component in self.strongly_connected_components():
            if len(component) > 1:
                cyclic |= component
        return frozenset(cyclic)

    def _adjacency(self) -> dict[State, list[tuple[str, State]]]:
        """
        Construit la liste d'adjacence de l'automate.

        Returns
        -------
        dict
            Pour chaque état, la liste triée des couples
            (lettre, état suivant).

        Complexity
        ----------
        O(|E| log |E|)
        """
        adjacency: dict[State, list[tuple[str, State]]] = {
            state: [] for state in self.states
        }
        for p, q, symbol in self.iter_transitions():
            adjacency[p].append((symbol, q))
        for state in adjacency:
            adjacency[state].sort(key=lambda edge: (edge[0], str(edge[1])))
        return adjacency

    @staticmethod
    def _components(
        nodes: Iterable[State], edges: Iterable[tuple[State, State]]
    ) -> list[frozenset[State]]:
        """
        Calcule les composantes fortement connexes d'un graphe (Kosaraju).

        Parameters
        ----------
        nodes : iterable
            Les sommets.
        edges : iterable
            Les arcs, sous forme de couples (départ, arrivée).

        Returns
        -------
        list of frozenset
            Les composantes, triées par leur plus petit sommet.

        Complexity
        ----------
        O(|nodes| + |edges|)
        """
        nodes = list(nodes)
        forward: dict[State, list[State]] = {n: [] for n in nodes}
        backward: dict[State, list[State]] = {n: [] for n in nodes}
        for p, q in edges:
            forward[p].append(q)
            backward[q].append(p)

        # 1er passage : ordre de fin de visite
        order: list[State] = []
        seen: set[State] = set()
        for root in sorted(nodes, key=str):
            if root in seen:
                continue
            seen.add(root)
            stack = [(root, iter(forward[root]))]
            while stack:
                node, neighbours = stack[-1]
                for nxt in neighbours:
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append((nxt, iter(forward[nxt])))
                        break
                else:
                    order.append(node)
                    stack.pop()

        # 2e passage : on remonte les flèches en partant du dernier fini
        components: list[frozenset[State]] = []
        assigned: set[State] = set()
        for root in reversed(order):
            if root in assigned:
                continue
            assigned.add(root)
            component: set[State] = set()
            stack2 = [root]
            while stack2:
                node = stack2.pop()
                component.add(node)
                for previous in backward[node]:
                    if previous not in assigned:
                        assigned.add(previous)
                        stack2.append(previous)
            components.append(frozenset(component))
        return sorted(components, key=lambda c: min(map(str, c)))
