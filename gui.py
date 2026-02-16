# -*- coding: utf-8 -*-
"""
Module : gui.py
Description : Interface graphique (GUI) pour le Moteur de Recherche
              Morphologique et Générateur de Dérivation Arabe.

Utilise tkinter avec ttk pour un rendu moderne.
Supporte l'affichage correct de l'arabe (RTL, polices adaptées).

Année universitaire : 2025-2026
Département : GLSI – 1ING

Usage :
    python gui.py
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from avl_tree import AVLTree
from hash_table import HashTable, Scheme
from morphology import MorphologyEngine, strip_tashkeel


# ====================================================================== #
#                         Configuration                                   #
# ====================================================================== #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOTS_FILE = os.path.join(BASE_DIR, "data", "roots.txt")
SCHEMES_FILE = os.path.join(BASE_DIR, "data", "schemes.txt")

# Police pour le texte arabe
# Use Noto Sans Arabic for proper RTL and Arabic character support
ARABIC_FONT_FAMILY = "Noto Sans Arabic"
ARABIC_FONT_SIZE = 11
ARABIC_FONT = (ARABIC_FONT_FAMILY, ARABIC_FONT_SIZE)
ARABIC_FONT_BOLD = (ARABIC_FONT_FAMILY, ARABIC_FONT_SIZE, "bold")
ARABIC_FONT_LARGE = (ARABIC_FONT_FAMILY, 15, "bold")
LABEL_FONT = (ARABIC_FONT_FAMILY, 10)
BUTTON_FONT = (ARABIC_FONT_FAMILY, 9)

# Couleurs
BG_COLOR = "#f5f6fa"
HEADER_BG = "#2c3e50"
HEADER_FG = "#ecf0f1"
ACCENT = "#2980b9"
SUCCESS = "#27ae60"
ERROR = "#e74c3c"
CARD_BG = "#ffffff"


# ====================================================================== #
#                        Application principale                           #
# ====================================================================== #

class MorphologyApp(tk.Tk):
    """Fenêtre principale de l'application."""

    def __init__(self):
        super().__init__()

        self.title("محرك البحث الصرفي العربي — Moteur Morphologique Arabe")
        self.geometry("950x700")
        self.minsize(850, 600)
        self.configure(bg=BG_COLOR)

        # Icône (optionnel)
        try:
            self.iconbitmap(default="")
        except Exception:
            pass

        # --- Initialiser les structures de données ---
        self.tree = AVLTree()
        self.table = HashTable()
        self.engine: MorphologyEngine | None = None
        self._load_data()

        # --- Construire l'interface ---
        self._build_header()
        self._build_statusbar()
        self._build_notebook()

    # ------------------------------------------------------------------ #
    #                    Chargement des données                           #
    # ------------------------------------------------------------------ #

    def _load_data(self):
        """Charge les racines et les schèmes depuis les fichiers."""
        n_roots = self.tree.load_from_file(ROOTS_FILE)
        n_schemes = self.table.load_from_file(SCHEMES_FILE)
        self.engine = MorphologyEngine(self.tree, self.table)
        self._roots_loaded = n_roots
        self._schemes_loaded = n_schemes

    # ------------------------------------------------------------------ #
    #                         En-tête                                     #
    # ------------------------------------------------------------------ #

    def _build_header(self):
        """Construit la barre d'en-tête."""
        header = tk.Frame(self, bg=HEADER_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_ar = tk.Label(
            header,
            text="محرك البحث الصرفي ومولد الاشتقاق العربي",
            font=ARABIC_FONT_LARGE, bg=HEADER_BG, fg=HEADER_FG,
        )
        title_ar.pack(side="right", padx=20, pady=10)

        title_fr = tk.Label(
            header,
            text="Moteur Morphologique Arabe",
            font=(ARABIC_FONT_FAMILY, 14), bg=HEADER_BG, fg="#bdc3c7",
        )
        title_fr.pack(side="left", padx=20, pady=10)

    # ------------------------------------------------------------------ #
    #                         Onglets                                     #
    # ------------------------------------------------------------------ #

    def _build_notebook(self):
        """Construit le widget Notebook (onglets)."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=BG_COLOR)
        style.configure("TNotebook.Tab", font=(ARABIC_FONT_FAMILY, 11, "bold"),
                        padding=[14, 6])
        style.configure("Treeview", font=ARABIC_FONT, rowheight=32)
        style.configure("Treeview.Heading", font=(ARABIC_FONT_FAMILY, 11, "bold"))
        style.configure("TButton", font=BUTTON_FONT, padding=6)
        style.configure("TLabel", font=LABEL_FONT, background=BG_COLOR)
        style.configure("TEntry", font=ARABIC_FONT)
        style.configure("Accent.TButton", font=BUTTON_FONT, foreground="white",
                        background=ACCENT)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=(4, 0))

        # Créer chaque onglet
        self._tab_roots = ttk.Frame(self.notebook)
        self._tab_schemes = ttk.Frame(self.notebook)
        self._tab_generation = ttk.Frame(self.notebook)
        self._tab_validation = ttk.Frame(self.notebook)
        self._tab_exploration = ttk.Frame(self.notebook)
        self._tab_stats = ttk.Frame(self.notebook)

        self.notebook.add(self._tab_roots, text="  الجذور  Racines  ")
        self.notebook.add(self._tab_schemes, text="  الأوزان  Schèmes  ")
        self.notebook.add(self._tab_generation, text="  الاشتقاق  Génération  ")
        self.notebook.add(self._tab_validation, text="  التحقق  Validation  ")
        self.notebook.add(self._tab_exploration, text="  الاستكشاف  Exploration  ")
        self.notebook.add(self._tab_stats, text="  إحصائيات  Stats  ")

        self._build_tab_roots()
        self._build_tab_schemes()
        self._build_tab_generation()
        self._build_tab_validation()
        self._build_tab_exploration()
        self._build_tab_stats()

    # ------------------------------------------------------------------ #
    #                      Barre d'état                                   #
    # ------------------------------------------------------------------ #

    def _build_statusbar(self):
        """Barre d'état en bas de la fenêtre."""
        self.statusbar = tk.Label(
            self, text=f"  ✓ {self._roots_loaded} racines  |  "
                       f"{self._schemes_loaded} schèmes  |  "
                       f"{self.tree.size * self.table.count} dérivations possibles",
            anchor="w", bg="#34495e", fg="#ecf0f1",
            font=(ARABIC_FONT_FAMILY, 10), padx=10, pady=4,
        )
        self.statusbar.pack(fill="x", side="bottom")

    def _update_statusbar(self):
        if not hasattr(self, 'statusbar'):
            return
        self.statusbar.config(
            text=f"  ✓ {self.tree.size} racines  |  "
                 f"{self.table.count} schèmes  |  "
                 f"{self.tree.size * self.table.count} dérivations possibles"
        )

    # ================================================================== #
    #               ONGLET 1 : GESTION DES RACINES                       #
    # ================================================================== #

    def _build_tab_roots(self):
        tab = self._tab_roots

        # --- Barre d'outils ---
        toolbar = ttk.Frame(tab)
        toolbar.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(toolbar, text="Racine :").pack(side="left")
        self._root_entry = ttk.Entry(toolbar, width=15, font=ARABIC_FONT,
                                     justify="right")
        self._root_entry.pack(side="left", padx=5)

        ttk.Button(toolbar, text="🔍 Rechercher",
                   command=self._search_root).pack(side="left", padx=3)
        ttk.Button(toolbar, text="➕ Ajouter",
                   command=self._add_root).pack(side="left", padx=3)
        ttk.Button(toolbar, text="🗑️ Supprimer",
                   command=self._delete_root).pack(side="left", padx=3)
        ttk.Button(toolbar, text="🔄 Actualiser",
                   command=self._refresh_roots_table).pack(side="right", padx=3)

        # --- Tableau (Treeview) ---
        tree_frame = ttk.Frame(tab)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        cols = ("root", "n_derived", "derivatives")
        self._roots_tv = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                      selectmode="browse")
        self._roots_tv.heading("root", text="الجذر — Racine", anchor="center")
        self._roots_tv.heading("n_derived", text="عدد المشتقات — Nb dérivés",
                               anchor="center")
        self._roots_tv.heading("derivatives", text="المشتقات — Dérivés",
                               anchor="center")

        self._roots_tv.column("root", width=120, anchor="center")
        self._roots_tv.column("n_derived", width=100, anchor="center")
        self._roots_tv.column("derivatives", width=500, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical",
                                  command=self._roots_tv.yview)
        self._roots_tv.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self._roots_tv.pack(fill="both", expand=True)

        # Charger les données initiales
        self._refresh_roots_table()

    def _refresh_roots_table(self):
        """Actualise le tableau des racines."""
        for item in self._roots_tv.get_children():
            self._roots_tv.delete(item)

        for node in self.tree.inorder():
            derivs = "  ،  ".join(node.derived_words) if node.derived_words else "—"
            self._roots_tv.insert("", "end", values=(
                node.root_word,
                len(node.derived_words),
                derivs,
            ))
        self._update_statusbar()

    def _search_root(self):
        root_word = self._root_entry.get().strip()
        if not root_word:
            messagebox.showwarning("تنبيه", "أدخل جذرًا للبحث\nEntrez une racine.")
            return
        node = self.tree.search(root_word)
        if node:
            # Sélectionner dans le treeview
            for item in self._roots_tv.get_children():
                if self._roots_tv.item(item, "values")[0] == root_word:
                    self._roots_tv.selection_set(item)
                    self._roots_tv.see(item)
                    break
            derivs = "  ،  ".join(node.derived_words) if node.derived_words else "aucun"
            messagebox.showinfo(
                "نتيجة البحث",
                f"✓ الجذر  « {root_word} »  موجود\n"
                f"Racine « {root_word} » trouvée.\n\n"
                f"المشتقات / Dérivés ({len(node.derived_words)}) :\n{derivs}"
            )
        else:
            messagebox.showinfo(
                "نتيجة البحث",
                f"✗ الجذر  « {root_word} »  غير موجود\n"
                f"Racine « {root_word} » non trouvée."
            )

    def _add_root(self):
        root_word = self._root_entry.get().strip()
        if not root_word:
            messagebox.showwarning("تنبيه", "أدخل جذرًا\nEntrez une racine.")
            return
        root_clean = strip_tashkeel(root_word)
        if len(root_clean) != 3:
            messagebox.showwarning(
                "تنبيه",
                "الجذر يجب أن يكون ثلاثي الأحرف\n"
                "La racine doit comporter exactement 3 lettres."
            )
            return
        if self.tree.insert(root_clean):
            self._refresh_roots_table()
            messagebox.showinfo("نجاح", f"✓ تمت إضافة الجذر « {root_clean} »\n"
                                         f"Racine « {root_clean} » ajoutée.")
        else:
            messagebox.showinfo("تنبيه", f"الجذر « {root_clean} » موجود مسبقًا\n"
                                          f"Racine « {root_clean} » existe déjà.")

    def _delete_root(self):
        root_word = self._root_entry.get().strip()
        if not root_word:
            # Essayer la sélection du treeview
            sel = self._roots_tv.selection()
            if sel:
                root_word = self._roots_tv.item(sel[0], "values")[0]
            else:
                messagebox.showwarning("تنبيه", "اختر جذرًا أو أدخله\n"
                                                "Sélectionnez ou entrez une racine.")
                return
        if self.tree.delete(root_word):
            self._refresh_roots_table()
            messagebox.showinfo("نجاح", f"✓ تم حذف الجذر « {root_word} »\n"
                                         f"Racine « {root_word} » supprimée.")
        else:
            messagebox.showinfo("تنبيه", f"الجذر « {root_word} » غير موجود\n"
                                          f"Racine « {root_word} » non trouvée.")

    # ================================================================== #
    #               ONGLET 2 : GESTION DES SCHÈMES                      #
    # ================================================================== #

    def _build_tab_schemes(self):
        tab = self._tab_schemes

        # --- Barre d'outils ---
        toolbar = ttk.Frame(tab)
        toolbar.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(toolbar, text="Schème :").pack(side="left")
        self._scheme_entry = ttk.Entry(toolbar, width=15, font=ARABIC_FONT,
                                       justify="right")
        self._scheme_entry.pack(side="left", padx=5)

        ttk.Label(toolbar, text="Description :").pack(side="left")
        self._scheme_desc_entry = ttk.Entry(toolbar, width=25, font=LABEL_FONT)
        self._scheme_desc_entry.pack(side="left", padx=5)

        ttk.Label(toolbar, text="Catégorie :").pack(side="left")
        self._scheme_cat_var = tk.StringVar(value="nom")
        cat_combo = ttk.Combobox(toolbar, textvariable=self._scheme_cat_var,
                                 values=["nom", "verbe", "adjectif"], width=10,
                                 state="readonly")
        cat_combo.pack(side="left", padx=5)

        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill="x", padx=10, pady=2)
        ttk.Button(btn_frame, text="🔍 Rechercher",
                   command=self._search_scheme).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="➕ Ajouter",
                   command=self._add_scheme).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="🗑️ Supprimer",
                   command=self._delete_scheme).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="🔄 Actualiser",
                   command=self._refresh_schemes_table).pack(side="right", padx=3)

        # --- Tableau ---
        tree_frame = ttk.Frame(tab)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        cols = ("scheme", "category", "description")
        self._schemes_tv = ttk.Treeview(tree_frame, columns=cols,
                                        show="headings", selectmode="browse")
        self._schemes_tv.heading("scheme", text="الوزن — Schème", anchor="center")
        self._schemes_tv.heading("category", text="الفئة — Catégorie",
                                 anchor="center")
        self._schemes_tv.heading("description", text="الوصف — Description",
                                 anchor="center")

        self._schemes_tv.column("scheme", width=130, anchor="center")
        self._schemes_tv.column("category", width=100, anchor="center")
        self._schemes_tv.column("description", width=450, anchor="w")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical",
                                  command=self._schemes_tv.yview)
        self._schemes_tv.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self._schemes_tv.pack(fill="both", expand=True)

        self._refresh_schemes_table()

    def _refresh_schemes_table(self):
        for item in self._schemes_tv.get_children():
            self._schemes_tv.delete(item)
        for scheme in self.table.get_all():
            self._schemes_tv.insert("", "end", values=(
                scheme.name, scheme.category, scheme.description,
            ))
        self._update_statusbar()

    def _search_scheme(self):
        name = self._scheme_entry.get().strip()
        if not name:
            messagebox.showwarning("تنبيه", "أدخل اسم الوزن\nEntrez un nom de schème.")
            return
        scheme = self.table.search(name)
        if scheme:
            for item in self._schemes_tv.get_children():
                if self._schemes_tv.item(item, "values")[0] == name:
                    self._schemes_tv.selection_set(item)
                    self._schemes_tv.see(item)
                    break
            messagebox.showinfo("نتيجة", f"✓ الوزن « {name} » موجود\n"
                                          f"Catégorie : {scheme.category}\n"
                                          f"Description : {scheme.description}")
        else:
            messagebox.showinfo("نتيجة", f"✗ الوزن « {name} » غير موجود\n"
                                          f"Schème « {name} » non trouvé.")

    def _add_scheme(self):
        name = self._scheme_entry.get().strip()
        desc = self._scheme_desc_entry.get().strip()
        cat = self._scheme_cat_var.get()
        if not name:
            messagebox.showwarning("تنبيه", "أدخل اسم الوزن\nEntrez un nom de schème.")
            return
        scheme = Scheme(name, desc, cat)
        is_new = self.table.insert(name, scheme)
        self._refresh_schemes_table()
        if is_new:
            messagebox.showinfo("نجاح", f"✓ تمت إضافة الوزن « {name} »\n"
                                         f"Schème « {name} » ajouté.")
        else:
            messagebox.showinfo("تحديث", f"تم تحديث الوزن « {name} »\n"
                                          f"Schème « {name} » mis à jour.")

    def _delete_scheme(self):
        name = self._scheme_entry.get().strip()
        if not name:
            sel = self._schemes_tv.selection()
            if sel:
                name = self._schemes_tv.item(sel[0], "values")[0]
            else:
                messagebox.showwarning("تنبيه", "اختر وزنًا أو أدخله\n"
                                                "Sélectionnez ou entrez un schème.")
                return
        if self.table.delete(name):
            self._refresh_schemes_table()
            messagebox.showinfo("نجاح", f"✓ تم حذف الوزن « {name} »")
        else:
            messagebox.showinfo("تنبيه", f"الوزن « {name} » غير موجود")

    # ================================================================== #
    #            ONGLET 3 : GÉNÉRATION MORPHOLOGIQUE                     #
    # ================================================================== #

    def _build_tab_generation(self):
        tab = self._tab_generation

        # --- Formulaire ---
        form = ttk.LabelFrame(tab, text="  توليد كلمة — Générer un mot  ",
                              padding=15)
        form.pack(fill="x", padx=15, pady=10)

        row1 = ttk.Frame(form)
        row1.pack(fill="x", pady=5)
        ttk.Label(row1, text="الجذر / Racine :").pack(side="left")
        self._gen_root_entry = ttk.Entry(row1, width=12, font=ARABIC_FONT,
                                         justify="right")
        self._gen_root_entry.pack(side="left", padx=10)

        ttk.Label(row1, text="الوزن / Schème :").pack(side="left")
        self._gen_scheme_var = tk.StringVar()
        self._gen_scheme_combo = ttk.Combobox(
            row1, textvariable=self._gen_scheme_var,
            values=self.table.get_all_keys(),
            width=15, font=ARABIC_FONT, justify="right",
        )
        self._gen_scheme_combo.pack(side="left", padx=10)

        row2 = ttk.Frame(form)
        row2.pack(fill="x", pady=5)
        ttk.Button(row2, text="⚡ توليد — Générer",
                   command=self._generate_word).pack(side="left", padx=5)
        ttk.Button(row2, text="📋 توليد الكل — Générer famille",
                   command=self._generate_family).pack(side="left", padx=5)
        ttk.Button(row2, text="💾 توليد + حفظ — Générer & Enregistrer",
                   command=self._generate_and_save).pack(side="left", padx=5)

        # --- Zone de résultat unique ---
        res_frame = ttk.LabelFrame(tab, text="  النتيجة — Résultat  ", padding=10)
        res_frame.pack(fill="x", padx=15, pady=(0, 5))

        self._gen_result_label = tk.Label(
            res_frame, text="—", font=(ARABIC_FONT_FAMILY, 22, "bold"),
            fg=ACCENT, bg=BG_COLOR, anchor="center",
        )
        self._gen_result_label.pack(fill="x", pady=5)

        # --- Table pour la famille morphologique ---
        family_frame = ttk.LabelFrame(tab, text="  العائلة الصرفية — Famille morphologique  ",
                                      padding=5)
        family_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        cols = ("scheme", "derived", "category")
        self._gen_tv = ttk.Treeview(family_frame, columns=cols, show="headings",
                                    height=10)
        self._gen_tv.heading("scheme", text="الوزن — Schème", anchor="center")
        self._gen_tv.heading("derived", text="المشتق — Mot dérivé", anchor="center")
        self._gen_tv.heading("category", text="الفئة — Catégorie", anchor="center")
        self._gen_tv.column("scheme", width=150, anchor="center")
        self._gen_tv.column("derived", width=200, anchor="center")
        self._gen_tv.column("category", width=150, anchor="center")

        sb = ttk.Scrollbar(family_frame, orient="vertical",
                           command=self._gen_tv.yview)
        self._gen_tv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._gen_tv.pack(fill="both", expand=True)

    def _generate_word(self):
        root_word = strip_tashkeel(self._gen_root_entry.get().strip())
        scheme_name = self._gen_scheme_var.get().strip() or \
                      self._gen_scheme_combo.get().strip()
        if not root_word or not scheme_name:
            messagebox.showwarning("تنبيه", "أدخل الجذر والوزن\n"
                                            "Entrez la racine et le schème.")
            return

        derived = self.engine.generate_word(root_word, scheme_name)
        if derived:
            self._gen_result_label.config(
                text=f"{root_word}  +  {scheme_name}  →  {derived}",
                fg=SUCCESS,
            )
        else:
            self._gen_result_label.config(
                text="⚠ جذر أو وزن غير صالح — Racine ou schème invalide",
                fg=ERROR,
            )

    def _generate_family(self):
        root_word = strip_tashkeel(self._gen_root_entry.get().strip())
        if not root_word:
            messagebox.showwarning("تنبيه", "أدخل الجذر\nEntrez la racine.")
            return

        # Vider le tableau
        for item in self._gen_tv.get_children():
            self._gen_tv.delete(item)

        derivatives = self.engine.generate_all_derivatives(root_word)
        if not derivatives:
            self._gen_result_label.config(
                text=f"⚠ الجذر « {root_word} » غير موجود — Racine non trouvée",
                fg=ERROR,
            )
            return

        self._gen_result_label.config(
            text=f"العائلة الصرفية لـ « {root_word} »  —  "
                 f"{len(derivatives)} مشتق",
            fg=ACCENT,
        )

        for scheme_name, derived in derivatives:
            scheme_obj = self.table.search(scheme_name)
            cat = scheme_obj.category if scheme_obj else ""
            self._gen_tv.insert("", "end", values=(scheme_name, derived, cat))

    def _generate_and_save(self):
        root_word = strip_tashkeel(self._gen_root_entry.get().strip())
        scheme_name = self._gen_scheme_var.get().strip() or \
                      self._gen_scheme_combo.get().strip()
        if not root_word or not scheme_name:
            messagebox.showwarning("تنبيه", "أدخل الجذر والوزن\n"
                                            "Entrez la racine et le schème.")
            return

        derived = self.engine.generate_and_register(root_word, scheme_name)
        if derived:
            self._gen_result_label.config(
                text=f"✓  {root_word} + {scheme_name} → {derived}  (تم الحفظ — enregistré)",
                fg=SUCCESS,
            )
            self._refresh_roots_table()
        else:
            self._gen_result_label.config(
                text="⚠ جذر أو وزن غير صالح — Racine ou schème invalide",
                fg=ERROR,
            )

    # ================================================================== #
    #            ONGLET 4 : VALIDATION MORPHOLOGIQUE                     #
    # ================================================================== #

    def _build_tab_validation(self):
        tab = self._tab_validation

        # --- Vérification mot → racine ---
        frame1 = ttk.LabelFrame(tab, text="  التحقق — Vérification mot → racine  ",
                                padding=15)
        frame1.pack(fill="x", padx=15, pady=10)

        row = ttk.Frame(frame1)
        row.pack(fill="x", pady=5)
        ttk.Label(row, text="الكلمة / Mot :").pack(side="left")
        self._val_word_entry = ttk.Entry(row, width=15, font=ARABIC_FONT,
                                         justify="right")
        self._val_word_entry.pack(side="left", padx=10)

        ttk.Label(row, text="الجذر / Racine :").pack(side="left")
        self._val_root_entry = ttk.Entry(row, width=12, font=ARABIC_FONT,
                                         justify="right")
        self._val_root_entry.pack(side="left", padx=10)

        ttk.Button(row, text="✓ تحقق — Vérifier",
                   command=self._validate_word).pack(side="left", padx=10)

        self._val_result = tk.Label(
            frame1, text="", font=(ARABIC_FONT_FAMILY, 16, "bold"),
            bg=BG_COLOR, anchor="center",
        )
        self._val_result.pack(fill="x", pady=8)

        # --- Identification d'un mot ---
        frame2 = ttk.LabelFrame(tab, text="  التعرف — Identification d'un mot  ",
                                padding=15)
        frame2.pack(fill="x", padx=15, pady=(0, 5))

        row2 = ttk.Frame(frame2)
        row2.pack(fill="x", pady=5)
        ttk.Label(row2, text="الكلمة / Mot :").pack(side="left")
        self._id_word_entry = ttk.Entry(row2, width=15, font=ARABIC_FONT,
                                        justify="right")
        self._id_word_entry.pack(side="left", padx=10)
        ttk.Button(row2, text="🔍 تعرّف — Identifier",
                   command=self._identify_word).pack(side="left", padx=10)
        ttk.Button(row2, text="✓💾 تحقق + حفظ — Valider & Enregistrer",
                   command=self._validate_and_save).pack(side="left", padx=10)

        # --- Résultats ---
        res_frame = ttk.LabelFrame(tab, text="  النتائج — Résultats  ", padding=5)
        res_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        cols = ("root", "scheme", "derived")
        self._val_tv = ttk.Treeview(res_frame, columns=cols, show="headings",
                                    height=8)
        self._val_tv.heading("root", text="الجذر — Racine", anchor="center")
        self._val_tv.heading("scheme", text="الوزن — Schème", anchor="center")
        self._val_tv.heading("derived", text="الكلمة المشتقة — Mot dérivé",
                             anchor="center")
        self._val_tv.column("root", width=150, anchor="center")
        self._val_tv.column("scheme", width=200, anchor="center")
        self._val_tv.column("derived", width=200, anchor="center")

        sb = ttk.Scrollbar(res_frame, orient="vertical",
                           command=self._val_tv.yview)
        self._val_tv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._val_tv.pack(fill="both", expand=True)

    def _validate_word(self):
        word = self._val_word_entry.get().strip()
        root_word = self._val_root_entry.get().strip()
        if not word or not root_word:
            messagebox.showwarning("تنبيه", "أدخل الكلمة والجذر\n"
                                            "Entrez le mot et la racine.")
            return

        valid, scheme = self.engine.validate_word(word, root_word)
        if valid:
            self._val_result.config(
                text=f"✓ نعم — OUI :  « {word} »  ∈  « {root_word} »\n"
                     f"الوزن / Schème :  {scheme}",
                fg=SUCCESS,
            )
        else:
            self._val_result.config(
                text=f"✗ لا — NON :  « {word} »  ∉  « {root_word} »",
                fg=ERROR,
            )

    def _identify_word(self):
        word = self._id_word_entry.get().strip()
        if not word:
            messagebox.showwarning("تنبيه", "أدخل كلمة\nEntrez un mot.")
            return

        for item in self._val_tv.get_children():
            self._val_tv.delete(item)

        results = self.engine.identify_word(word)
        if results:
            self._val_result.config(
                text=f"تم العثور على {len(results)} نتيجة لـ  « {word} »\n"
                     f"{len(results)} correspondance(s) pour « {word} »",
                fg=ACCENT,
            )
            for root, scheme in results:
                derived = MorphologyEngine.apply_scheme(root, scheme)
                self._val_tv.insert("", "end", values=(root, scheme, derived or word))
        else:
            self._val_result.config(
                text=f"✗ لا توجد نتائج لـ  « {word} »\n"
                     f"Aucune correspondance pour « {word} »",
                fg=ERROR,
            )

    def _validate_and_save(self):
        word = self._val_word_entry.get().strip()
        root_word = self._val_root_entry.get().strip()
        if not word or not root_word:
            messagebox.showwarning("تنبيه", "أدخل الكلمة والجذر\n"
                                            "Entrez le mot et la racine.")
            return

        valid, scheme = self.engine.validate_and_register(word, root_word)
        if valid:
            self._val_result.config(
                text=f"✓ تم التحقق والحفظ — Validé & enregistré\n"
                     f"« {word} »  ∈  « {root_word} »  (وزن: {scheme})",
                fg=SUCCESS,
            )
            self._refresh_roots_table()
        else:
            self._val_result.config(
                text=f"✗ فشل التحقق — Validation échouée\n"
                     f"« {word} »  ∉  « {root_word} »",
                fg=ERROR,
            )

    # ================================================================== #
    #              ONGLET 5 : EXPLORATION LEXICALE                       #
    # ================================================================== #

    def _build_tab_exploration(self):
        tab = self._tab_exploration

        # --- Recherche inverse ---
        frame1 = ttk.LabelFrame(tab, text="  البحث العكسي — Recherche inverse  ",
                                padding=10)
        frame1.pack(fill="x", padx=15, pady=10)

        row = ttk.Frame(frame1)
        row.pack(fill="x", pady=5)
        ttk.Label(row, text="الكلمة / Mot :").pack(side="left")
        self._exp_word_entry = ttk.Entry(row, width=15, font=ARABIC_FONT,
                                         justify="right")
        self._exp_word_entry.pack(side="left", padx=10)
        ttk.Button(row, text="🔍 بحث — Rechercher",
                   command=self._reverse_search).pack(side="left", padx=5)

        # --- Comparaison de racines ---
        frame2 = ttk.LabelFrame(tab, text="  مقارنة الجذور — Comparer deux racines  ",
                                padding=10)
        frame2.pack(fill="x", padx=15, pady=(0, 5))

        row2 = ttk.Frame(frame2)
        row2.pack(fill="x", pady=5)
        ttk.Label(row2, text="الجذر ١ / Racine 1 :").pack(side="left")
        self._exp_root1_entry = ttk.Entry(row2, width=10, font=ARABIC_FONT,
                                          justify="right")
        self._exp_root1_entry.pack(side="left", padx=5)
        ttk.Label(row2, text="الجذر ٢ / Racine 2 :").pack(side="left", padx=(10, 0))
        self._exp_root2_entry = ttk.Entry(row2, width=10, font=ARABIC_FONT,
                                          justify="right")
        self._exp_root2_entry.pack(side="left", padx=5)
        ttk.Button(row2, text="⚖️ قارن — Comparer",
                   command=self._compare_roots).pack(side="left", padx=10)

        # --- Résultats ---
        res_frame = ttk.LabelFrame(tab, text="  النتائج — Résultats  ", padding=5)
        res_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        self._exp_text = tk.Text(
            res_frame, font=ARABIC_FONT, wrap="word", height=12,
            bg=CARD_BG, relief="flat", padx=10, pady=10,
        )
        sb = ttk.Scrollbar(res_frame, orient="vertical",
                           command=self._exp_text.yview)
        self._exp_text.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._exp_text.pack(fill="both", expand=True)

        # Tags pour le formatage
        self._exp_text.tag_configure("title", font=ARABIC_FONT_BOLD,
                                     foreground=ACCENT, justify="center")
        self._exp_text.tag_configure("arabic", font=ARABIC_FONT, justify="right")
        self._exp_text.tag_configure("highlight", font=ARABIC_FONT_BOLD,
                                     foreground=SUCCESS)
        self._exp_text.tag_configure("header", font=(ARABIC_FONT_FAMILY, 12, "bold"),
                                     foreground=HEADER_BG)

    def _reverse_search(self):
        word = self._exp_word_entry.get().strip()
        if not word:
            messagebox.showwarning("تنبيه", "أدخل كلمة\nEntrez un mot.")
            return

        self._exp_text.delete("1.0", "end")
        results = self.engine.identify_word(word)

        if not results:
            self._exp_text.insert("end", f"\n  ✗  الكلمة « {word} » غير معروفة\n",
                                  "title")
            self._exp_text.insert("end", f"  Mot « {word} » non reconnu.\n", "header")
            return

        self._exp_text.insert("end", f"\n  تحليل الكلمة « {word} »\n", "title")
        self._exp_text.insert("end", f"  Analyse du mot « {word} »\n\n", "header")

        for root, scheme in results:
            self._exp_text.insert(
                "end",
                f"  الجذر : {root}    ←    الوزن : {scheme}\n",
                "highlight",
            )
            self._exp_text.insert(
                "end", f"  Racine : {root}  |  Schème : {scheme}\n\n", "header",
            )
            # Famille morphologique
            siblings = self.engine.generate_all_derivatives(root)
            if siblings:
                self._exp_text.insert(
                    "end", f"  كلمات من نفس العائلة ({ root }) :\n", "header",
                )
                for s_name, s_word in siblings:
                    marker = "  ◄" if s_word == word else ""
                    self._exp_text.insert(
                        "end", f"      {s_name}  →  {s_word}{marker}\n", "arabic",
                    )
                self._exp_text.insert("end", "\n")

    def _compare_roots(self):
        r1 = strip_tashkeel(self._exp_root1_entry.get().strip())
        r2 = strip_tashkeel(self._exp_root2_entry.get().strip())
        if not r1 or not r2:
            messagebox.showwarning("تنبيه", "أدخل جذرين\nEntrez deux racines.")
            return

        n1 = self.tree.search(r1)
        n2 = self.tree.search(r2)
        if not n1:
            messagebox.showinfo("تنبيه", f"الجذر « {r1} » غير موجود")
            return
        if not n2:
            messagebox.showinfo("تنبيه", f"الجذر « {r2} » غير موجود")
            return

        self._exp_text.delete("1.0", "end")
        self._exp_text.insert(
            "end", f"\n  مقارنة بين « {r1} » و « {r2} »\n", "title",
        )
        self._exp_text.insert(
            "end", f"  Comparaison : « {r1} » vs « {r2} »\n\n", "header",
        )

        header_line = f"  {'الوزن / Schème':<18} {r1:<18} {r2:<18}\n"
        self._exp_text.insert("end", header_line, "header")
        self._exp_text.insert("end", "  " + "─" * 54 + "\n", "header")

        for scheme in self.table.get_all():
            w1 = MorphologyEngine.apply_scheme(r1, scheme.name) or "—"
            w2 = MorphologyEngine.apply_scheme(r2, scheme.name) or "—"
            line = f"  {scheme.name:<18} {w1:<18} {w2:<18}\n"
            self._exp_text.insert("end", line, "arabic")

    # ================================================================== #
    #                   ONGLET 6 : STATISTIQUES                          #
    # ================================================================== #

    def _build_tab_stats(self):
        tab = self._tab_stats

        # Conteneur central
        center = ttk.Frame(tab)
        center.pack(expand=True, padx=30, pady=20)

        ttk.Label(center, text="إحصائيات النظام — Statistiques du système",
                  font=ARABIC_FONT_BOLD).pack(pady=(0, 20))

        self._stats_text = tk.Text(
            center, font=(ARABIC_FONT_FAMILY, 14), width=55, height=16,
            bg=CARD_BG, relief="groove", padx=20, pady=15,
        )
        self._stats_text.pack()

        self._stats_text.tag_configure("label",
                                       font=(ARABIC_FONT_FAMILY, 13, "bold"),
                                       foreground=HEADER_BG)
        self._stats_text.tag_configure("value",
                                       font=(ARABIC_FONT_FAMILY, 14),
                                       foreground=ACCENT)
        self._stats_text.tag_configure("title",
                                       font=(ARABIC_FONT_FAMILY, 16, "bold"),
                                       foreground=ACCENT, justify="center")

        ttk.Button(center, text="🔄 تحديث — Actualiser",
                   command=self._refresh_stats).pack(pady=15)

        self._refresh_stats()

    def _refresh_stats(self):
        self._stats_text.delete("1.0", "end")

        total_derived = 0
        max_node = None
        max_count = 0
        for node in self.tree.inorder():
            c = len(node.derived_words)
            total_derived += c
            if c > max_count:
                max_count = c
                max_node = node

        lines = [
            ("عدد الجذور / Racines", str(self.tree.size)),
            ("ارتفاع الشجرة / Hauteur arbre", str(self.tree._height(self.tree.root))),
            ("عدد الأوزان / Schèmes", str(self.table.count)),
            ("حجم جدول التجزئة / Taille table", str(self.table.size)),
            ("عامل التحميل / Facteur charge", f"{self.table.load_factor():.2f}"),
            ("المشتقات المسجلة / Dérivés validés", str(total_derived)),
            ("الاشتقاقات الممكنة / Combinaisons",
             str(self.tree.size * self.table.count)),
        ]

        self._stats_text.insert("end", "\n", "title")
        for label, value in lines:
            self._stats_text.insert("end", f"  {label} :  ", "label")
            self._stats_text.insert("end", f"{value}\n\n", "value")

        if max_node and max_count > 0:
            self._stats_text.insert("end",
                                    f"  الجذر الأغنى / Racine la plus riche :  ",
                                    "label")
            self._stats_text.insert("end",
                                    f"{max_node.root_word} ({max_count} مشتقات)\n",
                                    "value")


# ====================================================================== #
#                          Point d'entrée                                 #
# ====================================================================== #

if __name__ == "__main__":
    if sys.platform == "win32":
        # Améliorer le rendu DPI sur Windows
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    app = MorphologyApp()
    app.mainloop()
