"""Classe commune aux automates finis étendus."""

from __future__ import annotations

from collections.abc import Iterable

from automata.fa.fa import FA

from ._types import SelfT, State

from .mixins.accessibility import AccessibilityMixin
from .mixins.animation import AnimationMixin
from .mixins.arden import ArdenMixin
from .mixins.derivation import DerivationMixin
from .mixins.elimination import StateEliminationMixin
from .mixins.execution import ExecutionMixin
from .mixins.export import ExportMixin
from .mixins.grammar import GrammarExportMixin
from .mixins.graph import GraphMixin
from .mixins.reverse import ReverseMixin
from .mixins.shuffle import ShuffleMixin


class ExtendedFA(
    AccessibilityMixin,
    AnimationMixin,
    ArdenMixin,
    DerivationMixin,
    ExecutionMixin,
    ExportMixin,
    GrammarExportMixin,
    GraphMixin,
    ReverseMixin,
    ShuffleMixin,
    StateEliminationMixin,
    FA,
):
    """
    Automate fini étendu : les algorithmes communs aux DFA et aux NFA.

    Les méthodes qui dépendent du déterminisme ou des ε-transitions
    sont dans `ExtendedDFA` et `ExtendedNFA`.
    """

    def sub_automaton(self: SelfT, states: Iterable[State]) -> SelfT:
        """
        Construit le sous-automate induit par un ensemble d'états.

        On garde ces états et seulement les transitions qui restent entre
        eux. L'automate obtenu peut être incomplet.

        Parameters
        ----------
        states : iterable
            Les états à garder. L'état initial doit en faire partie.

        Returns
        -------
        FA
            Le sous-automate, du même type que l'automate de départ.

        Raises
        ------
        ValueError
            Si un état est inconnu, ou si l'état initial est absent.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        keep = frozenset(states)
        unknown = keep - self.states
        if unknown:
            raise ValueError(f"états inconnus : {sorted(map(str, unknown))}")
        if self.initial_state not in keep:
            raise ValueError("l'état initial doit être conservé")
        return self._restrict(keep)
