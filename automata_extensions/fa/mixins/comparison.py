from collections import deque


class ComparisonMixin:
    """Comparaison des langages de deux DFA."""

    def distinguishing_word(self, other):
        """Plus court mot accepté par un seul des deux DFA, sinon None."""
        return self._search(other, lambda x, y: x != y)

    def is_equivalent(self, other):
        """Vrai si les deux DFA acceptent les mêmes mots."""
        return self.distinguishing_word(other) is None

    def is_included_in(self, other):
        """Vrai si tout mot accepté par self l'est aussi par other."""
        return self._search(other, lambda x, y: x and not y) is None

    def _search(self, other, is_wanted):
        """Parcours en largeur des couples d'états des deux DFA."""
        if self.input_symbols != other.input_symbols:
            raise ValueError("les deux automates doivent avoir le même alphabet")
        first, second = self.complete(), other.complete()

        start = (first.initial_state, second.initial_state)
        queue = deque([(start, "")])
        visited = {start}
        while queue:
            (p, q), word = queue.popleft()
            if is_wanted(p in first.final_states, q in second.final_states):
                return word
            for symbol in sorted(first.input_symbols):
                pair = (first.transitions[p][symbol], second.transitions[q][symbol])
                if pair not in visited:
                    visited.add(pair)
                    queue.append((pair, word + symbol))
        return None