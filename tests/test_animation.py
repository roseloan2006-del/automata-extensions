"""Tests de l'animation HTML."""

import shutil

import pytest


def test_animate_writes_page(parity, tmp_path):
    """Cas classique : la page existe et contient le mot et les étapes."""
    fichier = tmp_path / "anim.html"
    chemin = parity.animate("aab", str(fichier))
    texte = fichier.read_text(encoding="utf-8")
    assert chemin == str(fichier)
    assert "Lecture de « aab »" in texte
    assert 'const steps = [["s1"], ["s0"], ["s1"], ["s1"]];' in texte
    assert "const accepted = true;" in texte


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz absent")
def test_animate_embeds_drawing(parity, tmp_path):
    """Avec Graphviz, le dessin SVG est dans la page."""
    fichier = tmp_path / "anim.html"
    parity.animate("a", str(fichier))
    assert "<svg" in fichier.read_text(encoding="utf-8")


def test_animate_without_graphviz(parity, tmp_path, monkeypatch):
    """Sans Graphviz, la page est écrite sans dessin."""
    monkeypatch.setattr(shutil, "which", lambda name: None)
    fichier = tmp_path / "anim.html"
    parity.animate("a", str(fichier))
    texte = fichier.read_text(encoding="utf-8")
    assert "Graphviz absent" in texte
    assert "<svg" not in texte


def test_animate_empty_word(parity, tmp_path):
    """Cas limite : le mot vide donne une seule étape."""
    fichier = tmp_path / "anim.html"
    parity.animate("", str(fichier))
    texte = fichier.read_text(encoding="utf-8")
    assert 'const steps = [["s1"]];' in texte
    assert "const accepted = true;" in texte


def test_animate_blocked_word(partial, tmp_path):
    """Un mot bloqué en route : moins d'étapes que de lettres."""
    fichier = tmp_path / "anim.html"
    partial.animate("bbbb", str(fichier))
    texte = fichier.read_text(encoding="utf-8")
    assert "const accepted = false;" in texte


def test_animate_nfa_active_sets(epsilon_nfa, tmp_path):
    """Pour un NFA, une étape peut contenir plusieurs états actifs."""
    fichier = tmp_path / "anim.html"
    epsilon_nfa.animate("ba", str(fichier))
    texte = fichier.read_text(encoding="utf-8")
    assert '["s1", "s2"]' in texte
    assert "const accepted = true;" in texte


def test_animate_escapes_word(parity, tmp_path):
    """Le mot est échappé : pas de balise injectée dans la page."""
    fichier = tmp_path / "anim.html"
    parity.animate("<b>", str(fichier))
    texte = fichier.read_text(encoding="utf-8")
    assert "<h1>Lecture de « &lt;b&gt; »</h1>" in texte
