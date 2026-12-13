class MinimizationMixin:
    """Minimisation d'un DFA."""

    def minimized(self):
        """Renvoie le DFA minimal (algorithme d'automata-lib)."""
        return self.minify()

    def is_minimal(self):
        """Vrai si le DFA a déjà le nombre minimal d'états."""
        return len(self.states) == len(self.minify().states)