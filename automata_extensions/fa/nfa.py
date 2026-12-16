"""NFA étendu."""

from __future__ import annotations

from automata.fa.nfa import NFA

from ._types import State
from .base import ExtendedFA
from .mixins.determinization import DeterminizationMixin
from .mixins.grammar import GrammarImportMixin


class ExtendedNFA(
    DeterminizationMixin,
    GrammarImportMixin,
    ExtendedFA,
    NFA,
):
    """NFA d'automata-lib enrichi avec nos méthodes."""

    def _restrict(self, keep: frozenset[State]) -> ExtendedNFA:
        """Sous-automate induit par les états de keep."""
        transitions = {
            p: {
                a: set(qs) & keep
                for a, qs in self.transitions.get(p, {}).items()
            }
            for p in keep
        }
        return self.__class__(
            states=keep,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states & keep,
        )
