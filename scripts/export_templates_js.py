#!/usr/bin/env python3
"""
export_templates_js.py
======================

Genera `templates.js` para la web publica (el conversor que corre en el
navegador) a partir de las plantillas de este repo. Aqui esta la fuente: el
script las exporta embebidas como cadenas JavaScript para que la web no tenga
que hacer fetch, lo que evita CORS y funciona tambien en file://.

Uso:
    python3 scripts/export_templates_js.py [RUTA_SALIDA]

Sin RUTA_SALIDA intenta escribir en la carpeta de la web
(ElblogdeIsmael.github.io/md2html/js/templates.js) si existe, y si no en
./templates.js junto al repo.

Cuando cambies una plantilla, vuelve a ejecutar esto y haz commit del
templates.js resultante en el repo de la web.

@author Ismael Sallami Moreno
"""
import json
import os
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(REPO_DIR, "src", "md2html", "templates")

# clave JS -> (nombre visible, fichero en src/md2html/templates/)
TEMAS = [
    ("pro",       "PRO (Azul clásico)",  "pro.html"),
    ("navy",      "Navy (azul marino)",  "navy.html"),
    ("burdeos",   "Burdeos académico",   "burgundy.html"),
    ("verde",     "Verde pizarra",       "green.html"),
    ("indigo",    "Índigo",              "indigo.html"),
    ("grafito",   "Grafito",             "graphite.html"),
    ("ambar",     "Ámbar",               "amber.html"),
    ("academico", "Académico (paper)",   "academic.html"),
    ("terminal",  "Terminal oscuro",     "terminal.html"),
    ("mono",      "Minimal mono",        "mono.html"),
    ("teal",      "Teal / menta",        "teal.html"),
    ("rosa",      "Rosa / magenta",      "pink.html"),
]


def leer_plantilla(fichero):
    ruta = os.path.join(TEMPLATES_DIR, fichero)
    with open(ruta, "r", encoding="utf-8") as f:
        return f.read()


def construir():
    """Devuelve el contenido de templates.js como cadena."""
    templates = {clave: leer_plantilla(fichero) for clave, _, fichero in TEMAS}
    meta = [{"key": clave, "name": nombre} for clave, nombre, _ in TEMAS]

    # JSON es valido como literal JS (cadenas con \n escapados, etc.)
    return (
        "// === AUTO-GENERADO por scripts/export_templates_js.py (repo md2html) ===\n"
        "// No editar a mano: regenera con  python3 scripts/export_templates_js.py\n"
        "// y copia el resultado al repo de la web.\n"
        "window.MD2HTML_TEMPLATES = " + json.dumps(templates, ensure_ascii=False) + ";\n"
        "window.MD2HTML_TEMAS = " + json.dumps(meta, ensure_ascii=False) + ";\n"
    )


def main():
    body = construir()

    if len(sys.argv) > 1:
        out = sys.argv[1]
    else:
        candidato = os.path.normpath(os.path.join(
            REPO_DIR, "..", "..", "ElblogdeIsmael.github.io", "md2html", "js", "templates.js"))
        out = candidato if os.path.isdir(os.path.dirname(candidato)) else os.path.join(REPO_DIR, "templates.js")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"templates.js escrito en: {out}  ({len(TEMAS)} plantillas)")


if __name__ == "__main__":
    main()
