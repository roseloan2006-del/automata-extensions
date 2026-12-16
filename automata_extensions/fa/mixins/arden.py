END = object()  # terme constant d'une équation
EPSILON = "()"


def union(a, b):
    """a ou b ; None représente le langage vide."""
    if a is None:
        return b
    if b is None or a == b:
        return a
    return f"{a}|{b}"


def concat(a, b):
    """a suivi de b."""
    if a is None or b is None:
        return None
    if a == EPSILON:
        return b
    if b == EPSILON:
        return a
    a = f"({a})" if "|" in a else a
    b = f"({b})" if "|" in b else b
    return a + b


def star(a):
    """Étoile de a."""
    if a is None or a == EPSILON:
        return EPSILON
    return f"{a}*" if len(a) == 1 else f"({a})*"


class ArdenMixin:
    """Conversion en expression régulière par le lemme d'Arden."""

    def to_regex_arden(self):
        """Expression régulière du langage, ou None s'il est vide."""
        # Une équation par état : X_p = a.X_q | ... (| ε si p est final)
        equations = {state: {} for state in self.states}
        for state in self.final_states:
            equations[state][END] = EPSILON
        for p, q, symbol in sorted(self.iter_transitions(), key=str):
            old = equations[p].get(q)
            equations[p][q] = union(old, symbol or EPSILON)

        start = self.initial_state
        others = sorted(self.states - {start}, key=str)
        for state in others + [start]:
            # Lemme d'Arden : X = A.X | B  donne  X = A*B
            loop = star(equations[state].pop(state, None))
            equations[state] = {
                key: concat(loop, value) for key, value in equations[state].items()
            }
            # On remplace X dans les autres équations
            for other, row in equations.items():
                if other != state and state in row:
                    factor = row.pop(state)
                    for key, value in equations[state].items():
                        row[key] = union(row.get(key), concat(factor, value))

        return equations[start].get(END)
