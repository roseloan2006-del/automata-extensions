class AccessibilityMixin:
    """États accessibles, coaccessibles, utiles et émondage."""

    def accessible_states(self):
        """États atteignables depuis l'état initial."""
        edges = [(p, q) for p, q, _ in self.iter_transitions()]
        return self._explore({self.initial_state}, edges)

    def coaccessible_states(self):
        """États depuis lesquels on peut atteindre un état final."""
        reversed_edges = [(q, p) for p, q, _ in self.iter_transitions()]
        return self._explore(self.final_states, reversed_edges)

    def useful_states(self):
        """États à la fois accessibles et coaccessibles."""
        return self.accessible_states() & self.coaccessible_states()

    def trim(self):
        """Renvoie l'automate émondé (l'état initial est toujours gardé)."""
        keep = self.useful_states() | {self.initial_state}
        return self._restrict(keep)

    @staticmethod
    def _explore(starts, edges):
        """Parcours du graphe à partir des états de départ."""
        visited = set(starts)
        stack = list(starts)
        while stack:
            state = stack.pop()
            for source, target in edges:
                if source == state and target not in visited:
                    visited.add(target)
                    stack.append(target)
        return visited