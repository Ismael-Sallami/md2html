"""Tests for the conversion, with no window in sight.

They run over examples/questions.md, which is the file the README documents, so
a change that breaks the documented syntax breaks a test.

@author Ismael Sallami Moreno
"""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from md2html import core  # noqa: E402

EXAMPLE = ROOT / "examples" / "questions.md"


def convert(tmp_path, source=EXAMPLE, template=None, shuffle=False, sections=True):
    tmp_path.mkdir(parents=True, exist_ok=True)
    out = tmp_path / "quiz.html"
    core.generar_html_final(str(source), str(out), "", sections, shuffle, template)
    return out.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def quiz(tmp_path_factory):
    return convert(tmp_path_factory.mktemp("quiz"))


def test_core_needs_no_display():
    """The point of the split: importing the conversion must not pull tkinter in."""
    assert "tkinter" not in sys.modules


def test_every_question_in_the_example_is_rendered(quiz):
    assert quiz.count('class="question"') == 8


def test_questions_are_renumbered_in_order(quiz):
    # The source repeats numbers on purpose (1, 2, 3, 4, 2, 3, 4, 1). The tool
    # ignores them and numbers the output ascending.
    numbers = re.findall(r'<div class="enunciado"><strong>(\d+)\.</strong>', quiz)
    assert numbers == [str(n) for n in range(1, 9)]


def test_the_right_option_is_the_one_marked_with_x(quiz):
    # Question 2 of the example marks the second option, index 1.
    block = re.search(r'<div class="question" id="q2"[^>]*data-correct="([^"]*)"', quiz)
    assert block.group(1) == "1"
    # Question 3 is multiple choice: two options carry the (x).
    block = re.search(r'<div class="question" id="q3"[^>]*data-correct="([^"]*)"', quiz)
    assert block.group(1) == "0,1"


def test_markdown_inside_an_option_survives(quiz):
    assert "<strong>negritas</strong>" in quiz
    assert "<code>código</code>" in quiz


def test_a_fenced_code_block_in_the_statement_is_kept(quiz):
    """A fence in the statement keeps its own lines, so it becomes a real block.

    Options are still joined into one line, so a fence or a table there stays
    as plain text; the README says so.
    """
    assert '<pre><code class="language-python">print(&quot;Hola mundo&quot;)' in quiz


def test_a_table_inside_an_option_stays_as_pipes(quiz):
    """Options are joined into one line, so a table there never becomes <table>."""
    assert "| Lenguaje | Sintaxis" in quiz


def test_latex_survives_markdown(tmp_path):
    """Subscripts and backslashes inside $...$ must reach MathJax untouched."""
    source = tmp_path / "math.md"
    source.write_text(
        "1. Si $G_{k+1} = R(G_k)$ y $L_k = G_k - E(G_{k+1})$, ¿cuánto vale $\\{a\\}$?\n\n"
        "- (x) $x_1 * y_2$\n- ( ) Nada\n\n"
        "> Porque $\\hat{G}_k = L_k + E(\\hat{G}_{k+1})$ y $$\\begin{bmatrix} 1 & 0 \\\\ 0 & 1 \\end{bmatrix}$$\n",
        encoding="utf-8",
    )
    html = convert(tmp_path / "out", source)
    assert "$G_{k+1} = R(G_k)$" in html
    assert "$L_k = G_k - E(G_{k+1})$" in html
    assert "$\\{a\\}$" in html
    assert "$x_1 * y_2$" in html
    assert "$\\hat{G}_k = L_k + E(\\hat{G}_{k+1})$" in html
    assert "$$\\begin{bmatrix} 1 &amp; 0 \\\\ 0 &amp; 1 \\end{bmatrix}$$" in html
    assert "<em>" not in html


def test_html_comments_become_sections_when_asked(tmp_path):
    with_sections = convert(tmp_path / "a", sections=True)
    without = convert(tmp_path / "b", sections=False)
    assert "<h2" in with_sections
    # With the option off the comments are dropped instead of becoming headings.
    assert without.count("<h2") < with_sections.count("<h2")


def test_an_explanation_produces_its_button(tmp_path):
    source = tmp_path / "one.md"
    source.write_text(
        "# T\n\n"
        "1. With an explanation\n\n"
        "    - (x) Right\n"
        "    - ( ) Wrong\n\n"
        "    > Because of this.\n\n"
        "2. Without one\n\n"
        "    - (x) Right\n"
        "    - ( ) Wrong\n",
        encoding="utf-8",
    )
    out = convert(tmp_path / "exp", source=source)
    # Counting the onclick and not the class: the class also appears in the
    # template's stylesheet, where it says nothing about the questions.
    assert out.count('onclick="toggleExplicacion(') == 1
    assert "Because of this." in out


def test_the_chosen_template_is_the_one_used(tmp_path):
    default = convert(tmp_path / "pro")
    terminal = convert(tmp_path / "term", template=core.ruta_plantilla("Terminal oscuro"))
    assert default != terminal
    # Same questions either way: only the shell around them changes.
    assert default.count('class="question"') == terminal.count('class="question"')


def test_every_theme_resolves_to_a_file_that_exists():
    for name in core.TEMAS:
        assert Path(core.ruta_plantilla(name)).is_file(), name


def test_audio_and_video_become_players(quiz):
    """`![audio](x)` and `![video](x)` are the reason the alt keyword is fixed."""
    assert '<audio controls src="media/audio1.mp3"></audio>' in quiz
    assert '<video controls src="media/video1.mp4" style="max-width:100%"></video>' in quiz
    # Nothing left pointing a browser at an mp3 through an <img>.
    assert 'alt="audio"' not in quiz and 'alt="video"' not in quiz


def test_an_ordinary_image_is_left_alone(quiz):
    """Only those two keywords are special. Every other alt stays an image."""
    assert '<img alt="Diagrama" src="media/ugr-rojo.png" />' in quiz
    assert '<img alt="GitHub Logo"' in quiz


def test_every_quiz_gets_the_error_review_mode(quiz):
    # The review mode is injected once, inside <body>, whatever the theme.
    assert quiz.count("md2html-errores::") == 1
    assert quiz.index("md2html-errores::") < quiz.rindex("</body>")
