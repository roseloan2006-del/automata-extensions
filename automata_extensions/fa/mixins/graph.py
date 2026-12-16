from collections import deque


class GraphMixin:
    """Parcours, composantes fortement connexes et mots les plus courts."""

    def successors(self, state):
        """États atteignables en une transition depuis state."""
        return {q for p, q, _ in self.iter_transitions() if p == state}

    def predecessors(self, state):
        """États qui ont une transition vers state."""
        return {p for p, q, _ in self.iter_transitions() if q == state}

    def bfs_order(self):
        """États accessibles, dans l'ordre d'un parcours en largeur."""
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

    def dfs_order(self):
        """États accessibles, dans l'ordre d'un parcours en profondeur."""
        adjacency = self._adjacency()
        order = []
        seen = set()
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

    def strongly_connected_components(self):
        """Composantes fortement connexes (Kosaraju), sous forme d'ensembles."""
        edges = [(p, q) for p, q, _ in self.iter_transitions()]
        return self._components(self.states, edges)

    def is_infinite(self):
        """Vrai si le langage contient une infinité de mots."""
        useful = self.useful_states()
        edges = [
            (p, q, s) for p, q, s in self.iter_transitions()
            if p in useful and q in useful
        ]
        components = self._components(useful, [(p, q) for p, q, _ in edges])
        number = {s: i for i, c in enumerate(components) for s in c}
        # un cycle qui lit au moins une lettre peut être répété sans fin
        return any(s != "" and number[p] == number[q] for p, q, s in edges)

    def shortest_word(self):
        """Plus court mot accepté (DFA ou NFA), ou None si le langage est vide."""
        adjacency = self._adjacency()
        queue = deque([(self.initial_state, "")])
        seen = set()
        while queue:
            state, word = queue.popleft()
            if state in seen:
                continue
            seen.add(state)
            if state in self.final_states:
                return word
            for symbol, target in adjacency[state]:
                if symbol == "":  # une ε ne coûte rien : on passe devant
                    queue.appendleft((target, word))
                else:
                    queue.append((target, word + symbol))
        return None

    def _adjacency(self):
        """Pour chaque état, la liste triée des couples (lettre, état suivant)."""
        adjacency = {state: [] for state in self.states}
        for p, q, symbol in self.iter_transitions():
            adjacency[p].append((symbol, q))
        for state in adjacency:
            adjacency[state].sort(key=lambda edge: (edge[0], str(edge[1])))
        return adjacency

    @staticmethod
    def _components(nodes, edges):
        """Composantes fortement connexes du graphe (nodes, edges)."""
        forward = {n: [] for n in nodes}
        backward = {n: [] for n in nodes}
        for p, q in edges:
            forward[p].append(q)
            backward[q].append(p)

        # 1er passage : ordre de fin de visite
        order = []
        seen = set()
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
        components = []
        assigned = set()
        for root in reversed(order):
            if root in assigned:
                continue
            assigned.add(root)
            component = set()
            stack = [root]
            while stack:
                node = stack.pop()
                component.add(node)
                for previous in backward[node]:
                    if previous not in assigned:
                        assigned.add(previous)
                        stack.append(previous)
            components.append(frozenset(component))
        return sorted(components, key=lambda c: min(map(str, c)))
