"""Export d'un automate : Graphviz (DOT, PNG, SVG, PDF) et TikZ."""

from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

from .._types import State

IMAGE_FORMATS = ("png", "svg", "pdf")

_LATEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


class ExportMixin:
    """Dessin d'un automate, pour l'écran, une page web ou un rapport."""

    def to_dot(self) -> str:
        """
        Décrit l'automate dans le langage DOT de Graphviz.

        Les états finaux sont dessinés avec un double cercle, et une flèche
        entrante marque l'état initial. Les ε-transitions sont étiquetées
        « ε ». Plusieurs lettres entre les deux mêmes états sont regroupées
        sur une seule flèche.

        Returns
        -------
        str
            Le texte DOT, que l'on peut passer à la commande `dot`.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|)
        """
        states = sorted(self.states, key=str)
        ids = {state: f"s{i}" for i, state in enumerate(states)}
        lines = ["digraph {", "  rankdir=LR", "  start [shape=point]"]
        for state in states:
            shape = "doublecircle" if state in self.final_states else "circle"
            label = self._quote(self._show(state))
            lines.append(f"  {ids[state]} [label={label}, shape={shape}]")
        lines.append(f"  start -> {ids[self.initial_state]}")
        edges = self._edge_labels()
        for (source, target), symbols in sorted(
            edges.items(), key=lambda e: str(e[0])
        ):
            label = self._quote(",".join(symbols))
            lines.append(f"  {ids[source]} -> {ids[target]} [label={label}]")
        lines.append("}")
        return "\n".join(lines)

    def save_image(self, name: str, fmt: str = "png") -> str:
        """
        Enregistre un dessin de l'automate avec Graphviz.

        Le fichier DOT `name.dot` est toujours écrit. Si la commande `dot`
        n'est pas installée, seul ce fichier est créé.

        Parameters
        ----------
        name : str
            Nom du fichier, sans extension (un dossier peut être inclus).
        fmt : {"png", "svg", "pdf"}, default "png"
            Format de l'image.

        Returns
        -------
        str
            Le chemin de l'image, ou celui du fichier DOT sans Graphviz.

        Raises
        ------
        ValueError
            Si le format n'est pas pris en charge.

        Complexity
        ----------
        O(|Q| + |E|) pour l'écriture, plus le temps de Graphviz.
        """
        if fmt not in IMAGE_FORMATS:
            raise ValueError(f"format inconnu : {fmt} {IMAGE_FORMATS}")
        dot_file = Path(f"{name}.dot")
        dot_file.write_text(self.to_dot(), encoding="utf-8")
        if shutil.which("dot") is None:
            return str(dot_file)
        image = f"{name}.{fmt}"
        subprocess.run(
            ["dot", f"-T{fmt}", str(dot_file), "-o", image], check=True
        )
        return image

    def to_tikz(self, standalone: bool = False) -> str:
        """
        Décrit l'automate en TikZ, pour l'inclure dans un document LaTeX.

        Les états sont placés sur un cercle, l'état initial en haut. Le
        code utilise la bibliothèque `automata` de TikZ : l'état initial
        porte une flèche d'entrée et les états finaux sont doublement
        cerclés. Deux flèches de sens opposés sont courbées pour ne pas se
        superposer.

        Parameters
        ----------
        standalone : bool, default False
            Si vrai, renvoie un document complet qui se compile seul avec
            `pdflatex`. Sinon, renvoie seulement l'environnement
            `tikzpicture` (il faut alors charger les bibliothèques
            `automata` et `arrows.meta`).

        Returns
        -------
        str
            Le code LaTeX.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|)
        """
        others = sorted(self.states - {self.initial_state}, key=str)
        states = [self.initial_state] + others
        ids = {state: f"s{i}" for i, state in enumerate(states)}
        count = len(states)
        radius = 0 if count == 1 else max(2.0, 1.8 * count / math.pi)

        lines = [
            r"\begin{tikzpicture}[>=Stealth, shorten >=1pt, auto,"
            r" initial text=]"
        ]
        for i, state in enumerate(states):
            angle = math.pi / 2 - 2 * math.pi * i / count
            x, y = radius * math.cos(angle), radius * math.sin(angle)
            options = ["state"]
            if state == self.initial_state:
                options.append("initial")
            if state in self.final_states:
                options.append("accepting")
            label = self._latex(self._show(state))
            lines.append(
                f"  \\node[{', '.join(options)}] ({ids[state]}) "
                f"at ({x:.2f}, {y:.2f}) {{{label}}};"
            )

        edges = self._edge_labels()
        lines.append(r"  \path[->]")
        for (source, target), symbols in sorted(
            edges.items(), key=lambda e: str(e[0])
        ):
            if source == target:
                style = "loop above"
            elif (target, source) in edges:
                style = "bend left"
            else:
                style = ""
            label = ", ".join(self._latex_symbol(s) for s in symbols)
            lines.append(
                f"    ({ids[source]}) edge[{style}] node {{{label}}} "
                f"({ids[target]})"
            )
        lines.append("  ;")
        lines.append(r"\end{tikzpicture}")
        body = "\n".join(lines)
        if not standalone:
            return body
        return (
            "\\documentclass[border=5pt]{standalone}\n"
            "\\usepackage[utf8]{inputenc}\n"
            "\\usepackage{tikz}\n"
            "\\usetikzlibrary{automata, arrows.meta}\n"
            "\\begin{document}\n" + body + "\n\\end{document}\n"
        )

    def save_tikz(self, name: str) -> str:
        """
        Écrit le code TikZ de l'automate dans un document `name.tex`.

        Parameters
        ----------
        name : str
            Nom du fichier, sans extension.

        Returns
        -------
        str
            Le chemin du fichier `.tex`, qui se compile avec `pdflatex`.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        path = Path(f"{name}.tex")
        path.write_text(self.to_tikz(standalone=True), encoding="utf-8")
        return str(path)

    def _edge_labels(self) -> dict[tuple[State, State], list[str]]:
        """
        Regroupe les lettres des transitions qui relient les mêmes états.

        Returns
        -------
        dict
            Pour chaque couple (départ, arrivée), la liste triée des
            lettres, avec « ε » pour une ε-transition.

        Complexity
        ----------
        O(|E| log |E|)
        """
        edges: dict[tuple[State, State], list[str]] = {}
        for source, target, symbol in self.iter_transitions():
            edges.setdefault((source, target), []).append(symbol or "ε")
        return {pair: sorted(symbols) for pair, symbols in edges.items()}

    @staticmethod
    def _quote(text: str) -> str:
        """Met un texte entre guillemets pour le langage DOT."""
        return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'

    @staticmethod
    def _latex(text: str) -> str:
        """Protège les caractères spéciaux de LaTeX dans un texte."""
        return "".join(_LATEX_ESCAPES.get(c, c) for c in text)

    @classmethod
    def _latex_symbol(cls, symbol: str) -> str:
        """Écrit une lettre pour TikZ, avec ε en mode mathématique."""
        return r"$\varepsilon$" if symbol == "ε" else cls._latex(symbol)
