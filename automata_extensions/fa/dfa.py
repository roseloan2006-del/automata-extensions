from automata.fa.dfa import DFA
from .mixins.completion import CompletionMixin

from .mixins.execution import ExecutionMixin


class ExtendedDFA(CompletionMixin, ExecutionMixin, DFA):
    """DFA d'automata-lib enrichi avec nos méthodes."""