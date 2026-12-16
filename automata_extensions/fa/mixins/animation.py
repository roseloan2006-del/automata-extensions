"""Animation HTML de la lecture d'un mot."""

from __future__ import annotations

import html
import json
import shutil
import subprocess
from pathlib import Path

from .._types import State

_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>Lecture de « {word} »</title>
<style>
  body {{ font-family: sans-serif; margin: 2em; text-align: center; }}
  #word {{ font-size: 2em; letter-spacing: 0.2em; margin: 0.5em; }}
  #word .done {{ color: #1565c0; font-weight: bold; }}
  #status {{ font-size: 1.2em; min-height: 1.5em; }}
  #status.ok {{ color: #2e7d32; }}
  #status.ko {{ color: #c62828; }}
  button {{ font-size: 1em; margin: 0.5em; padding: 0.4em 1em; }}
  svg {{ max-width: 95%; height: auto; }}
</style>
</head>
<body>
<h1>Lecture de « {word} »</h1>
<div id="word"></div>
<div id="status"></div>
<div>
  <button id="first">⏮ Début</button>
  <button id="prev">◀ Précédent</button>
  <button id="play">▶ Lecture</button>
  <button id="next">Suivant ▶</button>
</div>
<div id="drawing">{svg}</div>
<script>
const word = {word_json};
const steps = {steps_json};
const names = {names_json};
const accepted = {accepted_json};
const complete = steps.length === word.length + 1;
let index = Math.min(parseInt(location.hash.slice(1)) || 0, steps.length - 1);
let timer = null;

function show() {{
  document.querySelectorAll("svg g.node").forEach(function (node) {{
    const id = node.querySelector("title").textContent;
    const on = steps[index].indexOf(id) >= 0;
    node.querySelectorAll("ellipse").forEach(function (shape) {{
      shape.style.fill = on ? "#ffd54f" : "white";
    }});
  }});
  const read = word.slice(0, index);
  document.getElementById("word").innerHTML =
    '<span class="done">' + read + "</span>" + word.slice(index);
  const status = document.getElementById("status");
  const current = steps[index].map(function (id) {{ return names[id]; }});
  let text = index === 0 ? "départ" : "lit « " + word[index - 1] + " »";
  text += " → {{" + current.join(", ") + "}}";
  status.className = "";
  if (index === steps.length - 1) {{
    if (complete) {{
      text += accepted ? " : mot accepté ✔" : " : mot refusé ✘";
      status.className = accepted ? "ok" : "ko";
    }} else {{
      text += " : bloqué, mot refusé ✘";
      status.className = "ko";
    }}
  }}
  status.textContent = text;
}}
function go(delta) {{
  index = Math.max(0, Math.min(steps.length - 1, index + delta));
  show();
}}
function stop() {{
  clearInterval(timer);
  timer = null;
  document.getElementById("play").textContent = "▶ Lecture";
}}
document.getElementById("first").onclick = function () {{
  stop(); index = 0; show();
}};
document.getElementById("prev").onclick = function () {{ stop(); go(-1); }};
document.getElementById("next").onclick = function () {{ stop(); go(1); }};
document.getElementById("play").onclick = function () {{
  if (timer) {{ stop(); return; }}
  if (index === steps.length - 1) index = 0;
  show();
  document.getElementById("play").textContent = "⏸ Pause";
  timer = setInterval(function () {{
    if (index >= steps.length - 1) {{ stop(); return; }}
    go(1);
  }}, 900);
}};
show();
</script>
</body>
</html>
"""


class AnimationMixin:
    """Page web qui rejoue la lecture d'un mot, étape par étape."""

    def animate(self, word: str, filename: str = "animation.html") -> str:
        """
        Écrit une page HTML qui anime la lecture d'un mot.

        La page contient le dessin de l'automate (SVG produit par
        Graphviz) et quatre boutons : début, précédent, lecture
        automatique et suivant. À chaque étape, les états actifs sont
        coloriés en jaune et la lettre lue passe en gras. Pour un NFA,
        plusieurs états peuvent être actifs en même temps. La page est
        autonome : elle s'ouvre dans un navigateur, sans internet.

        Si la commande `dot` n'est pas installée, la page est écrite sans
        dessin : la ligne d'état donne quand même les états de chaque
        étape.

        Parameters
        ----------
        word : str
            Le mot à lire.
        filename : str, default "animation.html"
            Le fichier à écrire.

        Returns
        -------
        str
            Le chemin du fichier écrit.

        Complexity
        ----------
        Celle de `trace`, plus le temps de Graphviz.
        """
        states = sorted(self.states, key=str)
        ids = {state: f"s{i}" for i, state in enumerate(states)}
        steps = [self._active(step, ids) for step in self.trace(word)]
        svg = self._svg()
        page = _PAGE.format(
            word=html.escape(word),
            svg=svg,
            word_json=self._json(word),
            steps_json=self._json(steps),
            names_json=self._json(
                {ids[s]: self._show(s) for s in states}
            ),
            accepted_json="true" if self.accepts_input(word) else "false",
        )
        Path(filename).write_text(page, encoding="utf-8")
        return str(filename)

    @staticmethod
    def _active(step, ids: dict[State, str]) -> list[str]:
        """Liste les identifiants des états actifs à une étape."""
        if isinstance(step, frozenset):
            return sorted(ids[state] for state in step)
        return [ids[step]]

    def _svg(self) -> str:
        """Dessin SVG de l'automate, ou texte vide sans Graphviz."""
        if shutil.which("dot") is None:
            return "<p><em>Graphviz absent : pas de dessin.</em></p>"
        result = subprocess.run(
            ["dot", "-Tsvg"], input=self.to_dot().encode("utf-8"),
            capture_output=True, check=True,
        )
        svg = result.stdout.decode("utf-8")
        return svg[svg.index("<svg"):]

    @staticmethod
    def _json(value) -> str:
        """Écrit une valeur en JSON sûr à placer dans une balise script."""
        return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")
