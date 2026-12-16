class ReverseMixin:
    """Langage miroir."""

    def mirror(self):
        """NFA acceptant les mots de self lus à l'envers."""
        from ..nfa import ExtendedNFA  # import ici pour éviter une boucle

        start = "miroir"
        while start in self.states:
            start += "_"

        transitions = {start: {"": set(self.final_states)}}
        for source, target, symbol in self.iter_transitions():
            row = transitions.setdefault(target, {})
            row.setdefault(symbol, set()).add(source)

        return ExtendedNFA(
            states=set(self.states) | {start},
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=start,
            final_states={self.initial_state},
        )
