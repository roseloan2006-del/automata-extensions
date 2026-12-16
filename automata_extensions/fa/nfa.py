from automata.fa.nfa import NFA

from .mixins.accessibility import AccessibilityMixin
from .mixins.execution import ExecutionMixin
from .mixins.determinization import DeterminizationMixin
from .mixins.export import ExportMixin
from .mixins.reverse import ReverseMixin
from .mixins.arden import ArdenMixin
from .mixins.grammar import GrammarExportMixin
from .mixins.grammar import GrammarImportMixin
from .mixins.graph import GraphMixin


class ExtendedNFA(AccessibilityMixin, ExecutionMixin, DeterminizationMixin, ExportMixin, ReverseMixin, ArdenMixin, GrammarExportMixin, GrammarImportMixin, GraphMixin, NFA):
    """NFA d'automata-lib enrichi avec nos méthodes."""

    def _restrict(self, keep):
        """Sous-automate limité aux états de keep."""
        transitions = {
            p: {a: set(qs) & keep for a, qs in self.transitions.get(p, {}).items()}
            for p in keep
        }
        return self.__class__(
            states=keep,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states & keep,
        )