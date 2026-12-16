import shutil
import subprocess
from pathlib import Path


class ExportMixin:
    """Export d'un automate au format DOT et en image."""

    def to_dot(self):
        """Renvoie la description Graphviz (DOT) de l'automate."""
        states = sorted(self.states, key=str)
        ids = {state: f"s{i}" for i, state in enumerate(states)}

        lines = ["digraph {", "  rankdir=LR", "  start [shape=point]"]
        for state in states:
            shape = "doublecircle" if state in self.final_states else "circle"
            label = self._quote(self._show(state))
            lines.append(f"  {ids[state]} [label={label}, shape={shape}]")
        lines.append(f"  start -> {ids[self.initial_state]}")

        edges = {}
        for source, target, symbol in self.iter_transitions():
            edges.setdefault((ids[source], ids[target]), []).append(symbol or "ε")
        for (source, target), symbols in sorted(edges.items()):
            label = self._quote(",".join(sorted(symbols)))
            lines.append(f"  {source} -> {target} [label={label}]")

        lines.append("}")
        return "\n".join(lines)

    def save_image(self, name, fmt="png"):
        """Écrit name.dot, puis l'image si Graphviz est installé.

        Renvoie le chemin du fichier le plus abouti qui a été créé.
        """
        dot_file = Path(f"{name}.dot")
        dot_file.write_text(self.to_dot(), encoding="utf-8")
        if shutil.which("dot") is None:
            return str(dot_file)
        image = f"{name}.{fmt}"
        subprocess.run(["dot", f"-T{fmt}", str(dot_file), "-o", image], check=True)
        return image

    @staticmethod
    def _quote(text):
        """Met un texte entre guillemets pour le format DOT."""
        return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
