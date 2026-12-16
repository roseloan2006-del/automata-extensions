"""DFA étendu."""

from __future__ import annotations

from automata.fa.dfa import DFA

from ._types import State
from .base import ExtendedFA
from .mixins.comparison import ComparisonMixin
from .mixins.completion import CompletionMixin
from .mixins.equivalence import EquivalenceMixin
from .mixins.language import LanguageMixin
from .mixins.minimization import MinimizationMixin
from .mixins.nerode import NerodeMixin
from .mixins.operations import OperationsMixin
from .mixins.product import ProductMixin


class ExtendedDFA(
    CompletionMixin,
    ComparisonMixin,
    EquivalenceMixin,
    LanguageMixin,
    MinimizationMixin,
    NerodeMixin,
    OperationsMixin,
    ProductMixin,
    ExtendedFA,
    DFA,
):
    """DFA d'automata-lib enrichi avec nos méthodes."""
    def is_deterministic(self) -> bool:
        """ Teste si l'automate est déterministe.

        Returns
        -------
        bool
            Toujours vrai pour un DFA.

        Complexity
        ----------
        O(1)
        """
        return True

    def _restrict(self, keep: frozenset[State]) -> ExtendedDFA:
        """Sous-automate induit par les états de keep."""
        transitions = {
            p: {
                a: q
                for a, q in self.transitions.get(p, {}).items()
                if q in keep
            }
            for p in keep
        }
        return self.__class__(
            states=keep,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states & keep,
            allow_partial=True,
        )
