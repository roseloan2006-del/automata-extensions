"""Classe commune aux automates finis étendus."""

from __future__ import annotations

from automata.fa.fa import FA

from .mixins.accessibility import AccessibilityMixin
from .mixins.arden import ArdenMixin
from .mixins.execution import ExecutionMixin
from .mixins.export import ExportMixin
from .mixins.grammar import GrammarExportMixin
from .mixins.graph import GraphMixin
from .mixins.reverse import ReverseMixin


class ExtendedFA(
    AccessibilityMixin,
    ArdenMixin,
    ExecutionMixin,
    ExportMixin,
    GrammarExportMixin,
    GraphMixin,
    ReverseMixin,
    FA,
):
    """
    Automate fini étendu : les algorithmes communs aux DFA et aux NFA.

    Les méthodes qui dépendent du déterminisme ou des ε-transitions
    sont dans `ExtendedDFA` et `ExtendedNFA`.
    """
