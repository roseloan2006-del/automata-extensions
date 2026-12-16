from automata.fa.dfa import DFA

from .mixins.accessibility import AccessibilityMixin
from .mixins.completion import CompletionMixin
from .mixins.execution import ExecutionMixin
from .mixins.minimization import MinimizationMixin
from .mixins.comparison import ComparisonMixin
from .mixins.export import ExportMixin
from .mixins.language import LanguageMixin
from .mixins.reverse import ReverseMixin
from .mixins.arden import ArdenMixin
from .mixins.grammar import GrammarExportMixin
from .mixins.equivalence import EquivalenceMixin
from .mixins.graph import GraphMixin


class ExtendedDFA(AccessibilityMixin, CompletionMixin, ExecutionMixin, MinimizationMixin, ComparisonMixin, ExportMixin, LanguageMixin, ReverseMixin, ArdenMixin, GrammarExportMixin, EquivalenceMixin, GraphMixin, DFA):
    """DFA d'automata-lib enrichi avec nos méthodes."""

    def _restrict(self, keep):
        """Sous-automate limité aux états de keep."""
        transitions = {
            p: {a: q for a, q in self.transitions.get(p, {}).items() if q in keep}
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