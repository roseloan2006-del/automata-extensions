from automata.fa.nfa import NFA

from .mixins.execution import ExecutionMixin


class ExtendedNFA(ExecutionMixin, NFA):
    """NFA d'automata-lib enrichi avec nos méthodes."""