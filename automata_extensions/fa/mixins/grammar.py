class GrammarExportMixin:
    """Automate vers grammaire régulière."""

    def to_grammar(self):
        """Grammaire linéaire à droite, une règle par ligne."""
        fa = self.trim()
        names = {q: fa._show(q).replace(" ", "") for q in fa.states}
        rules = {q: [] for q in fa.states}
        for p, q, symbol in fa.iter_transitions():
            rules[p].append(f"{symbol} {names[q]}" if symbol else names[q])
        for q in fa.final_states:
            rules[q].append("ε")

        others = sorted(fa.states - {fa.initial_state}, key=str)
        lines = []
        for q in [fa.initial_state] + others:
            # une règle X -> X ne produit aucun mot (langage vide)
            right = sorted(rules[q]) or [names[q]]
            lines.append(f"{names[q]} -> " + " | ".join(right))
        return "\n".join(lines)


class GrammarImportMixin:
    """Grammaire régulière vers automate."""

    @classmethod
    def from_grammar(cls, text, input_symbols=None):
        """NFA d'une grammaire linéaire à droite.

        La première règle donne l'axiome. Les symboles sont séparés par
        des espaces : "S -> a S | b | ε".
        """
        rules = []
        for line in text.strip().splitlines():
            head, arrow, body = line.partition("->")
            if not arrow:
                raise ValueError(f"règle sans flèche : {line}")
            rules.append((head.strip(), [part.split() for part in body.split("|")]))

        heads = {head for head, _ in rules}
        final = "FIN"
        while final in heads:
            final += "_"

        transitions = {final: {}}
        letters = set(input_symbols or ())
        for head, alternatives in rules:
            row = transitions.setdefault(head, {})
            for tokens in alternatives:
                if tokens == ["ε"]:
                    symbol, target = "", final
                elif len(tokens) == 1 and tokens[0] in heads:
                    symbol, target = "", tokens[0]
                elif len(tokens) == 1 and len(tokens[0]) == 1:
                    symbol, target = tokens[0], final
                elif len(tokens) == 2 and len(tokens[0]) == 1 and tokens[1] in heads:
                    symbol, target = tokens
                else:
                    raise ValueError(f"règle non régulière : {head} -> {tokens}")
                letters.add(symbol)
                row.setdefault(symbol, set()).add(target)

        return cls(
            states=set(transitions),
            input_symbols=letters - {""},
            transitions=transitions,
            initial_state=rules[0][0],
            final_states={final},
        )
