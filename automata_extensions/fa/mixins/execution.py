from automata.base.exceptions import RejectionException

class ExecutionMixin:
    """Exécution d'un mot pas à pas."""

    def trace(self, word):
        """Renvoie la liste des états traversés en lisant word."""
        states = []
        try:
            for state in self.read_input_stepwise(word):
                if state is None:
                    break # aucune transition possible
                states.append(state)
        except RejectionException:
            pass # mot refusé : on garde le chemin parcouru
        return states

    def print_trace(self, word):
        """Affiche chaque étape de la lecture puis le verdict."""
        states = self.trace(word)
        print("départ :", self._show(states[0]))
        for symbol, state in zip(word, states[1:]):
            print(f"lit {symbol} -> {self._show(state)}")
        print("accepté" if self.accepts_input(word) else "refusé")

    @staticmethod
    def _show(state):
        """Rend lisible un état (DFA) ou un ensemble d'états (NFA)."""
        if isinstance(state, frozenset):
            return "{" + ", " .join(sorted(map(str, state))) + "}"
        return str(state)
