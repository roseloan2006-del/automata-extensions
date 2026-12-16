"""Alias de types partagés par les extensions."""

from __future__ import annotations

from collections.abc import Hashable
from typing import TypeVar

State = Hashable
"""Un état : une chaîne, ou un ensemble d'états après déterminisation."""

SelfT = TypeVar("SelfT")
"""Type de self, pour les méthodes qui renvoient un automate de même classe."""
