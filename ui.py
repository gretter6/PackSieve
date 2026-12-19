"""Interface graphique de PackSieve."""
from __future__ import annotations

import queue
import threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD

from zip_service import create_zip

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class PackSieveApp(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()
        self.title("PackSieve")
        self.geometry("760x700")
        self.minsize(620, 620)
        self.configure(bg="#10141d")

        self.source_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.rule_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Prêt à compresser")
        self.events = queue.Queue()
        self.busy = False
        self.rules = [".venv", ".git", "__pycache__", "*.pyc"]

        self._build_ui()
        self._refresh_rules()
        self.after(120, self._poll_events)

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = ctk.CTkFrame(self, corner_radius=0, fg_color=("gray95", "#10141d"))
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(page, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 16))
        ctk.CTkLabel(header, text="PackSieve", font=ctk.CTkFont(size=28, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(
            header, text="Compressez un dossier. Gardez uniquement ce dont vous avez besoin.",
            font=ctk.CTkFont(size=13), text_color=("gray40", "gray65")
        ).pack(anchor="w", pady=(3, 0))

        content = ctk.CTkFrame(page, corner_radius=16)
        content.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        content.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(content, text="1. Dossier à compresser", font=ctk.CTkFont(size=16, weight="bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        drop = ctk.CTkFrame(content, height=116, corner_radius=12,
                            border_width=1, border_color=("#b8c5d6", "#34445b"),
                            fg_color=("#f3f7fc", "#182333"))
        drop.pack(fill="x", padx=20)
        drop.pack_propagate(False)
        ctk.CTkLabel(drop, text="↓", font=ctk.CTkFont(size=28, weight="bold"),
                     text_color=("#2878d0", "#69aaf5")).pack(pady=(13, 0))
        ctk.CTkLabel(drop, text="Glissez-déposez un dossier ici",
                     font=ctk.CTkFont(size=14, weight="bold")).pack()
        ctk.CTkLabel(drop, text="ou sélectionnez-le avec le bouton ci-dessous",
                     font=ctk.CTkFont(size=11), text_color=("gray45", "gray65")).pack(pady=(2, 0))
        drop.drop_target_register(DND_FILES)
        drop.dnd_bind("<<Drop>>", self._on_drop)

        source_row = ctk.CTkFrame(content, fg_color="transparent")
        source_row.pack(fill="x", padx=20, pady=(10, 4))
        source_row.grid_columnconfigure(0, weight=1)
        self.source_entry = ctk.CTkEntry(source_row, textvariable=self.source_var,
                                         placeholder_text="Aucun dossier sélectionné", height=36)
        self.source_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(source_row, text="Parcourir…", width=112, height=36,
                      command=self._browse_source).grid(row=0, column=1)

        ctk.CTkLabel(content, text="2. Éléments à exclure", font=ctk.CTkFont(size=16, weight="bold")).pack(
            anchor="w", padx=20, pady=(22, 8)
        )
        ctk.CTkLabel(
            content, text="Nom, motif ou chemin relatif (ex. .venv, *.log, data/cache)",
            font=ctk.CTkFont(size=11), text_color=("gray45", "gray65")
        ).pack(anchor="w", padx=20, pady=(0, 8))

        rule_row = ctk.CTkFrame(content, fg_color="transparent")
        rule_row.pack(fill="x", padx=20)
        rule_row.grid_columnconfigure(0, weight=1)
        self.rule_entry = ctk.CTkEntry(rule_row, textvariable=self.rule_var,
                                       placeholder_text="Ajouter une règle d'exclusion…", height=36)
        self.rule_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.rule_entry.bind("<Return>", lambda _event: self._add_rule())
        ctk.CTkButton(rule_row, text="Ajouter", width=90, height=36,
                      command=self._add_rule).grid(row=0, column=1)

        self.rules_frame = ctk.CTkScrollableFrame(content, height=105, corner_radius=10)
        self.rules_frame.pack(fill="x", padx=20, pady=(10, 0))

        ctk.CTkLabel(content, text="3. Archive de destination", font=ctk.CTkFont(size=16, weight="bold")).pack(
            anchor="w", padx=20, pady=(20, 8)
        )
        output_row = ctk.CTkFrame(content, fg_color="transparent")
        output_row.pack(fill="x", padx=20)
        output_row.grid_columnconfigure(0, weight=1)
        self.output_entry = ctk.CTkEntry(output_row, textvariable=self.output_var,
                                         placeholder_text="Emplacement du fichier .zip", height=36)
        self.output_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(output_row, text="Choisir…", width=112, height=36,
                      command=self._browse_output).grid(row=0, column=1)

        footer = ctk.CTkFrame(page, fg_color="transparent")
        footer.pack(fill="x", padx=30, pady=(0, 24))
        self.progress = ctk.CTkProgressBar(footer, height=8)
        self.progress.pack(fill="x", pady=(0, 9))
        self.progress.set(0)
        self.status_label = ctk.CTkLabel(footer, textvariable=self.status_var,
                                         font=ctk.CTkFont(size=11), text_color=("gray40", "gray65"))
        self.status_label.pack(anchor="w", pady=(0, 10))
        self.zip_button = ctk.CTkButton(footer, text="Créer l’archive ZIP", height=44,
                                        font=ctk.CTkFont(size=14, weight="bold"),
                                        command=self._start_compression)
        self.zip_button.pack(fill="x")

    def _on_drop(self, event):
        try:
            paths = self.tk.splitlist(event.data)
            if paths:
                candidate = Path(paths[0])
                if candidate.is_dir():
                    self._set_source(candidate)
                else:
                    messagebox.showwarning("PackSieve", "Déposez un dossier, pas un fichier.")
        except Exception as exc:
            messagebox.showerror("Erreur", str(exc))

    def _browse_source(self):
        selected = filedialog.askdirectory(title="Choisir le dossier à compresser")
        if selected:
            self._set_source(Path(selected))

    def _set_source(self, folder: Path):
        self.source_var.set(str(folder))
        if not self.output_var.get().strip():
            self.output_var.set(str(folder.parent / f"{folder.name}.zip"))

    def _browse_output(self):
        initial = self.output_var.get().strip() or "archive.zip"
        selected = filedialog.asksaveasfilename(
            title="Enregistrer l'archive ZIP", defaultextension=".zip",
            initialfile=Path(initial).name, filetypes=[("Archive ZIP", "*.zip")]
        )
        if selected:
            self.output_var.set(selected)

    def _add_rule(self):
        rule = self.rule_var.get().strip()
        if rule and rule not in self.rules:
            self.rules.append(rule)
            self._refresh_rules()
        self.rule_var.set("")

    def _remove_rule(self, rule):
        if rule in self.rules:
            self.rules.remove(rule)
            self._refresh_rules()

    def _refresh_rules(self):
        for child in self.rules_frame.winfo_children():
            child.destroy()
        if not self.rules:
            ctk.CTkLabel(self.rules_frame, text="Aucune règle d’exclusion").pack(anchor="w", padx=8, pady=5)
            return
        for rule in self.rules:
            row = ctk.CTkFrame(self.rules_frame, fg_color="transparent")
            row.pack(fill="x", padx=4, pady=2)
            ctk.CTkLabel(row, text=f"•  {rule}", anchor="w").pack(side="left", fill="x", expand=True)
            ctk.CTkButton(row, text="Retirer", width=68, height=26, fg_color="transparent",
                          border_width=1, text_color=("gray20", "gray85"),
                          command=lambda item=rule: self._remove_rule(item)).pack(side="right")

    def _start_compression(self):
        if self.busy:
            return
        source = self.source_var.get().strip()
        output = self.output_var.get().strip()
        if not source or not Path(source).is_dir():
            messagebox.showwarning("Dossier manquant", "Sélectionnez un dossier valide.")
            return
        if not output:
            messagebox.showwarning("Destination manquante", "Choisissez le fichier ZIP de destination.")
            return

        self.busy = True
        self.zip_button.configure(state="disabled", text="Compression en cours…")
        self.progress.set(0)
        self.status_var.set("Préparation de l’archive…")
        rules = list(self.rules)

        def worker():
            try:
                def on_progress(done, total, relative):
                    self.events.put(("progress", done, total, relative))
                count = create_zip(source, output, rules, on_progress)
                self.events.put(("success", count, output))
            except Exception as exc:
                self.events.put(("error", str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _poll_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                if event[0] == "progress":
                    _, done, total, relative = event
                    self.progress.set(done / total if total else 1)
                    self.status_var.set(f"{done}/{total} fichiers — {relative}")
                elif event[0] == "success":
                    _, count, output = event
                    self.progress.set(1)
                    self.status_var.set(f"Terminé — {count} fichier(s) ajouté(s)")
                    self._finish()
                    messagebox.showinfo("Archive créée", f"Votre archive a été créée :\n{output}")
                elif event[0] == "error":
                    self._finish()
                    self.status_var.set("Une erreur est survenue.")
                    messagebox.showerror("Erreur de compression", event[1])
        except queue.Empty:
            pass
        self.after(120, self._poll_events)

    def _finish(self):
        self.busy = False
        self.zip_button.configure(state="normal", text="Créer l’archive ZIP")


if __name__ == "__main__":
    PackSieveApp().mainloop()
