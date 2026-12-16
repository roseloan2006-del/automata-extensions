"""Grammaires régulières linéaires à droite."""

from __future__ import annotations

from .._types import State


class GrammarExportMixin:
    """Écriture d'un automate comme grammaire régulière."""

    def to_grammar(self) -> str:
        """
        Écrit une grammaire régulière linéaire à droite du langage.

        Chaque état utile devient un non-terminal : une transition
        « p -a-> q » donne la règle « p -> a q », une ε-transition donne
        « p -> q », et un état final ajoute « ε ». L'axiome est l'état
        initial. Les états inutiles sont retirés d'abord.

        Returns
        -------
        str
            Une règle par ligne, par exemple « 0 -> a 1 | ε ».

        Complexity
        ----------
        O(|Q| + |E| log |E|)
        """
        fa = self.trim()
        names = {q: fa._show(q).replace(" ", "") for q in fa.states}
        rules: dict[State, list[str]] = {q: [] for q in fa.states}
        for p, q, symbol in fa.iter_transitions():
            rules[p].append(f"{symbol} {names[q]}" if symbol else names[q])
        for q in fa.final_states:
            rules[q].append("ε")
        others = sorted(fa.states - {fa.initial_state}, key=str)
        lines = []
        for q in [fa.initial_state] + others:
            right = sorted(rules[q]) or [names[q]]
            lines.append(f"{names[q]} -> " + " | ".join(right))
        return "\n".join(lines)


class GrammarImportMixin:
    """Lecture d'une grammaire régulière comme automate."""

    @classmethod
    def from_grammar(cls, text: str, input_symbols=None):
        """
        Construit un NFA à partir d'une grammaire régulière.

        Les règles acceptées sont « A -> a B », « A -> a », « A -> B » et
        « A -> ε », séparées par « | ». Un non-terminal est un mot qui
        apparaît à gauche d'une flèche. Une lettre est un seul caractère.
        L'axiome est le membre gauche de la première règle.

        Parameters
        ----------
        text : str
            La grammaire, une règle par ligne.
        input_symbols : iterable of str, optional
            Alphabet à utiliser. Par défaut, les lettres de la grammaire.

        Returns
        -------
        NFA
            Un NFA du langage engendré, avec un état final « FIN ».

        Raises
        ------
        ValueError
            Si une règle n'a pas de flèche ou n'est pas régulière
            (par exemple « S -> a S b »).

        Complexity
        ----------
        O(taille de la grammaire)
        """
        rules = []
        for line in text.strip().splitlines():
            head, arrow, body = line.partition("->")
            if not arrow:
                raise ValueError(f"règle sans flèche : {line}")
            alternatives = [part.split() for part in body.split("|")]
            rules.append((head.strip(), alternatives))
        heads = {head for head, _ in rules}
        final = "FIN"
        while final in heads:
            final += "_"
        transitions: dict[State, dict[str, set[State]]] = {final: {}}
        letters = set(input_symbols or ())
        for head, alternatives in rules:
            row = transitions.setdefault(head, {})
            for tokens in alternatives:
                symbol, target = cls._read_rule(head, tokens, heads, final)
                letters.add(symbol)
                row.setdefault(symbol, set()).add(target)
        return cls(
            states=set(transitions),
            input_symbols=letters - {""},
            transitions=transitions,
            initial_state=rules[0][0],
            final_states={final},
        )

    @staticmethod
    def _read_rule(
        head: str, tokens: list[str], heads: set[str], final: str
    ) -> tuple[str, State]:
        """
        Traduit une alternative d'une règle en transition.

        Parameters
        ----------
        head : str
            Le non-terminal de gauche (pour le message d'erreur).
        tokens : list of str
            Les symboles de l'alternative, par exemple ["a", "B"].
        heads : set of str
            Les non-terminaux de la grammaire.
        final : str
            Le nom de l'état final ajouté.

        Returns
        -------
        tuple
            (lettre ou "" pour ε, état d'arrivée).

        Raises
        ------
        ValueError
            Si l'alternative n'est pas régulière.

        Complexity
        ----------
        O(1)
        """
        if tokens == ["ε"]:
            return "", final
        if len(tokens) == 1 and tokens[0] in heads:
            return "", tokens[0]
        if len(tokens) == 1 and len(tokens[0]) == 1:
            return tokens[0], final
        if len(tokens) == 2 and len(tokens[0]) == 1 and tokens[1] in heads:
            return tokens[0], tokens[1]
        raise ValueError(f"règle non régulière : {head} -> {tokens}")
