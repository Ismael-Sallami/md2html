"""The tkinter window.

Everything that needs a display lives here, so core.py stays importable on a
machine without one, which is what lets the CI test it.

@author Ismael Sallami Moreno
"""
import tkinter as tk
import traceback
from tkinter import filedialog, messagebox, ttk

from .core import TEMAS, generar_html_final, ruta_plantilla


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Conversor Markdown a HTML - PRO")
        self.geometry("650x620")

        self.md_path = tk.StringVar()
        self.html_path = tk.StringVar()
        self.extra_path = tk.StringVar()
        self.plantilla_path = tk.StringVar()
        self.use_sections = tk.BooleanVar(value=True)
        self.shuffle = tk.BooleanVar(value=True)
        self.usar_plantilla_propia = tk.BooleanVar(value=False)
        self.tema = tk.StringVar(value="PRO (Azul clásico)")

        self.crear_widgets()

    def crear_widgets(self):
        p = 20
        frame = ttk.Frame(self, padding=p)
        frame.pack(fill='both', expand=True)

        ttk.Label(frame, text="Generador de Test", font=("Arial", 16, "bold")).pack(pady=(0, 20))

        ttk.Label(frame, text="1. Archivo Markdown (.md) del Test:").pack(anchor='w')
        f1 = ttk.Frame(frame)
        f1.pack(fill='x', pady=5)
        ttk.Entry(f1, textvariable=self.md_path).pack(side='left', fill='x', expand=True, padx=(0,5))
        ttk.Button(f1, text="Examinar", command=lambda: self.buscar_archivo(self.md_path)).pack(side='left')

        ttk.Label(frame, text="2. Archivo de Instrucciones/Lista Extra (.md) [Opcional]:").pack(anchor='w', pady=(10,0))
        f_ex = ttk.Frame(frame)
        f_ex.pack(fill='x', pady=5)
        ttk.Entry(f_ex, textvariable=self.extra_path).pack(side='left', fill='x', expand=True, padx=(0,5))
        ttk.Button(f_ex, text="Examinar", command=lambda: self.buscar_archivo(self.extra_path)).pack(side='left')

        ttk.Label(frame, text="3. Guardar HTML como:").pack(anchor='w', pady=(10,0))
        f2 = ttk.Frame(frame)
        f2.pack(fill='x', pady=5)
        ttk.Entry(f2, textvariable=self.html_path).pack(side='left', fill='x', expand=True, padx=(0,5))
        ttk.Button(f2, text="Guardar en...", command=self.buscar_html).pack(side='left')

        ttk.Separator(frame, orient='horizontal').pack(fill='x', pady=15)

        # Selector de tema / plantilla predefinida
        ttk.Label(frame, text="Tema / plantilla:").pack(anchor='w')
        self.combo_tema = ttk.Combobox(
            frame,
            textvariable=self.tema,
            values=list(TEMAS.keys()),
            state='readonly'
        )
        self.combo_tema.pack(fill='x', pady=5)

        ttk.Separator(frame, orient='horizontal').pack(fill='x', pady=15)

        # Nueva sección de plantilla personalizada
        chk_plantilla = ttk.Checkbutton(
            frame,
            text="Usar plantilla HTML personalizada",
            variable=self.usar_plantilla_propia,
            command=self.toggle_plantilla_custom
        )
        chk_plantilla.pack(anchor='w', pady=2)

        self.frame_plantilla = ttk.Frame(frame)
        self.frame_plantilla.pack(fill='x', pady=5)
        ttk.Label(self.frame_plantilla, text="Ruta de la plantilla personalizada:").pack(anchor='w')
        f_plantilla = ttk.Frame(self.frame_plantilla)
        f_plantilla.pack(fill='x', pady=2)
        self.entry_plantilla = ttk.Entry(f_plantilla, textvariable=self.plantilla_path, state='disabled')
        self.entry_plantilla.pack(side='left', fill='x', expand=True, padx=(0,5))
        self.btn_plantilla = ttk.Button(f_plantilla, text="Examinar", command=self.buscar_plantilla, state='disabled')
        self.btn_plantilla.pack(side='left')

        ttk.Separator(frame, orient='horizontal').pack(fill='x', pady=10)

        chk_sec = ttk.Checkbutton(
            frame,
            text="Usar Comentarios HTML como Secciones (<!-- Título -->)",
            variable=self.use_sections,
        )
        chk_sec.pack(anchor='w', pady=2)

        chk_shuf = ttk.Checkbutton(frame, text="Desordenar preguntas (respetando secciones)", variable=self.shuffle)
        chk_shuf.pack(anchor='w', pady=2)

        btn = ttk.Button(frame, text="GENERAR TEST HTML", command=self.generar)
        btn.pack(fill='x', pady=30, ipady=5)

    def buscar_archivo(self, var_store):
        f = filedialog.askopenfilename(filetypes=[("Markdown", "*.md")])
        if f:
            var_store.set(f)

    def buscar_html(self):
        f = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML", "*.html")])
        if f:
            self.html_path.set(f)

    def buscar_plantilla(self):
        f = filedialog.askopenfilename(filetypes=[("HTML", "*.html")])
        if f:
            self.plantilla_path.set(f)

    def toggle_plantilla_custom(self):
        if self.usar_plantilla_propia.get():
            self.entry_plantilla.config(state='normal')
            self.btn_plantilla.config(state='normal')
        else:
            self.entry_plantilla.config(state='disabled')
            self.btn_plantilla.config(state='disabled')
            self.plantilla_path.set("")

    def generar(self):
        md = self.md_path.get()
        out = self.html_path.get()
        extra = self.extra_path.get()
        if self.usar_plantilla_propia.get():
            plantilla_custom = self.plantilla_path.get()
        else:
            # Resolver el tema elegido en el desplegable.
            plantilla_custom = ruta_plantilla(self.tema.get())

        if not md or not out:
            messagebox.showwarning("Faltan datos", "Selecciona archivo de entrada y salida.")
            return

        if self.usar_plantilla_propia.get() and not plantilla_custom:
            messagebox.showwarning("Falta plantilla", "Debes seleccionar una plantilla HTML personalizada.")
            return

        try:
            generar_html_final(md, out, extra, self.use_sections.get(), self.shuffle.get(), plantilla_custom)
            messagebox.showinfo("Éxito", "Archivo generado correctamente.")
        except Exception as e:
            traceback.print_exc()
            messagebox.showerror("Error", f"Ocurrió un error:\n{e}")


def main():
    app = App()
    app.mainloop()
