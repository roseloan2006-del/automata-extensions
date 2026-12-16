"""Tests de l'export DOT, image et TikZ."""

import shutil

import pytest


def test_dot_structure(parity):
    """Le DOT décrit états, état initial et transitions."""
    text = parity.to_dot()
    assert text.startswith("digraph")
    assert text.count("doublecircle") == 1
    assert "start -> " in text
    assert text.strip().endswith("}")


def test_dot_shows_epsilon(epsilon_nfa):
    """Les ε-transitions sont étiquetées « ε »."""
    assert "ε" in epsilon_nfa.to_dot()


def test_dot_groups_letters(messy):
    """Deux lettres entre les mêmes états : une seule flèche."""
    assert '"a,b"' in messy.to_dot()


def test_dot_escapes_quotes():
    """Cas limite : un guillemet dans un nom d'état est protégé."""
    from automata_extensions.fa import ExtendedDFA

    dfa = ExtendedDFA(
        states={'q"1'},
        input_symbols={"a"},
        transitions={'q"1': {"a": 'q"1'}},
        initial_state='q"1',
        final_states={'q"1'},
    )
    assert 'q\\"1' in dfa.to_dot()


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz absent")
@pytest.mark.parametrize("fmt", ["png", "svg", "pdf"])
def test_save_image_formats(parity, tmp_path, fmt):
    """Chaque format produit un fichier non vide."""
    path = parity.save_image(str(tmp_path / "automate"), fmt)
    assert path.endswith("." + fmt)
    assert (tmp_path / f"automate.{fmt}").stat().st_size > 0


def test_save_image_unknown_format(parity, tmp_path):
    """Un format inconnu lève une ValueError."""
    with pytest.raises(ValueError):
        parity.save_image(str(tmp_path / "automate"), "jpg")


def test_save_image_without_graphviz(parity, tmp_path, monkeypatch):
    """Sans Graphviz, seul le fichier DOT est écrit."""
    monkeypatch.setattr(shutil, "which", lambda name: None)
    path = parity.save_image(str(tmp_path / "automate"), "svg")
    assert path.endswith(".dot")
    assert (tmp_path / "automate.dot").exists()


def test_tikz_structure(parity):
    """Le TikZ contient les états, initial, final et les arêtes."""
    text = parity.to_tikz()
    assert text.startswith("\\begin{tikzpicture}")
    assert text.strip().endswith("\\end{tikzpicture}")
    assert "initial" in text and "accepting" in text
    assert text.count("\\node") == 2


def test_tikz_styles(messy):
    """Boucle, courbe et état inaccessible."""
    text = messy.to_tikz()
    assert "loop above" in text
    assert text.count("\\node") == 4


def test_tikz_bends_opposite_arrows(parity):
    """Deux flèches de sens opposés sont courbées."""
    assert "bend left" in parity.to_tikz()


def test_tikz_epsilon_and_escape(epsilon_nfa):
    """ε devient \\varepsilon et « _ » est protégé."""
    assert "\\varepsilon" in epsilon_nfa.to_tikz()
    from automata_extensions.fa import ExtendedDFA

    dfa = ExtendedDFA(
        states={"a_b"},
        input_symbols={"x"},
        transitions={"a_b": {"x": "a_b"}},
        initial_state="a_b",
        final_states={"a_b"},
    )
    assert "a\\_b" in dfa.to_tikz()


def test_tikz_standalone(one_state):
    """Le document autonome contient le préambule."""
    text = one_state.to_tikz(standalone=True)
    assert "\\documentclass" in text
    assert "\\usetikzlibrary{automata" in text
    assert text.strip().endswith("\\end{document}")


def test_save_tikz(parity, tmp_path):
    """Le fichier .tex est écrit."""
    path = parity.save_tikz(str(tmp_path / "automate"))
    assert path.endswith(".tex")
    assert "tikzpicture" in (tmp_path / "automate.tex").read_text("utf-8")
