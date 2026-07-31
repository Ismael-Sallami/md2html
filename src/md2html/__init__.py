"""Markdown to self-marking HTML quiz.

`core` parses and renders and needs no display. `gui` is the tkinter window.

@author Ismael Sallami Moreno
"""
from .core import TEMAS, generar_html_final, parsear_preguntas, procesar_texto_md

__all__ = ["TEMAS", "generar_html_final", "parsear_preguntas", "procesar_texto_md"]
