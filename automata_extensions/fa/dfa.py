from automata.fa.dfa import DFA

from .mixins.execution import ExecutionMixin


class ExtendedDFA(ExecutionMixin, DFA):
    """DFA d'automata-lib enrichi avec nos méthodes."""