# -*- coding: utf-8 -*-
"""
Module : morphology.py
Description : Moteur de dérivation morphologique arabe.

Ce module implémente le cœur du système :
  - Génération de mots dérivés à partir d'une racine et d'un schème
  - Validation morphologique (vérifier si un mot appartient à une racine)
  - Décomposition d'un mot pour identifier la racine et le schème

Mécanisme linguistique :
  En arabe, les schèmes utilisent les lettres ف (fa), ع (ain), ل (lam)
  comme marqueurs positionnels pour les 1ère, 2ème et 3ème lettres de la racine.
  
  Exemple :
    Racine : كتب  →  r1=ك, r2=ت, r3=ب
    Schème : فاعل  →  remplacer ف→ك, ع→ت, ل→ب  →  كاتب
"""

from avl_tree import AVLTree, AVLNode
from hash_table import HashTable, Scheme


# Lettres-marqueurs utilisées dans les schèmes arabes
FA  = "ف"   # Marqueur pour la 1ère lettre de la racine
AIN = "ع"   # Marqueur pour la 2ème lettre de la racine
LAM = "ل"   # Marqueur pour la 3ème lettre de la racine

PATTERN_MARKERS = {FA, AIN, LAM}

# Diacritiques arabes (tashkeel) – utilisés pour les voyelles courtes
ARABIC_DIACRITICS = {
    '\u064B',  # FATHATAN  ً
    '\u064C',  # DAMMATAN  ٌ
    '\u064D',  # KASRATAN  ٍ
    '\u064E',  # FATHA     َ
    '\u064F',  # DAMMA     ُ
    '\u0650',  # KASRA     ِ
    '\u0651',  # SHADDA    ّ
    '\u0652',  # SUKUN     ْ
    '\u0670',  # SUPERSCRIPT ALEF  ٰ
}


def strip_tashkeel(text: str) -> str:
    """Supprime toutes les diacritiques (tashkeel) d'un texte arabe."""
    return "".join(c for c in text if c not in ARABIC_DIACRITICS)


class MorphologyEngine:
    """
    Moteur de dérivation morphologique arabe.
    
    Utilise un arbre AVL pour les racines et une table de hachage
    pour les schèmes afin de générer et valider des mots arabes.
    """

    def __init__(self, root_tree: AVLTree, scheme_table: HashTable):
        self.root_tree: AVLTree = root_tree
        self.scheme_table: HashTable = scheme_table

    # ------------------------------------------------------------------ #
    #                    Génération morphologique                         #
    # ------------------------------------------------------------------ #

    @staticmethod
    def apply_scheme(root_word: str, scheme_name: str) -> str | None:
        """
        Applique un schème morphologique à une racine trilitère.
        
        Algorithme :
          1. Extraire les 3 lettres de la racine : r1, r2, r3
          2. Parcourir chaque caractère du schème :
             - Si c'est ف → remplacer par r1
             - Si c'est ع → remplacer par r2
             - Si c'est ل → remplacer par r3
             - Sinon → garder le caractère tel quel
          3. Retourner le mot dérivé résultant.
        
        Args:
            root_word: Racine trilitère arabe (3 caractères)
            scheme_name: Schème morphologique (ex. "فاعل")
        
        Returns:
            Le mot dérivé, ou None si la racine est invalide.
        """
        # Extraire les lettres de la racine
        root_letters = list(root_word)
        if len(root_letters) != 3:
            return None

        r1, r2, r3 = root_letters

        # Appliquer la substitution
        result = []
        for char in scheme_name:
            if char == FA:
                result.append(r1)
            elif char == AIN:
                result.append(r2)
            elif char == LAM:
                result.append(r3)
            else:
                result.append(char)

        return "".join(result)

    def generate_word(self, root_word: str, scheme_name: str) -> str | None:
        """
        Génère un mot dérivé à partir d'une racine et d'un schème.
        
        Vérifie que la racine existe dans l'arbre et que le schème
        est dans la table de hachage avant de procéder.
        
        Args:
            root_word: Racine arabe trilitère
            scheme_name: Nom du schème morphologique
        
        Returns:
            Le mot dérivé, ou None si racine/schème invalide.
        """
        # Vérifier que la racine existe dans l'arbre
        node = self.root_tree.search(root_word)
        if not node:
            return None

        # Vérifier que le schème existe dans la table
        scheme = self.scheme_table.search(scheme_name)
        if not scheme:
            return None

        # Appliquer le schème à la racine
        derived = self.apply_scheme(root_word, scheme_name)
        return derived

    def generate_all_derivatives(self, root_word: str) -> list[tuple[str, str]]:
        """
        Génère tous les mots dérivés possibles à partir d'une racine,
        en appliquant tous les schèmes disponibles.
        
        Retourne la famille morphologique complète de la racine.
        
        Args:
            root_word: Racine arabe trilitère
        
        Returns:
            Liste de tuples (schème, mot_dérivé).
        """
        node = self.root_tree.search(root_word)
        if not node:
            return []

        derivatives = []
        for scheme in self.scheme_table.get_all():
            derived = self.apply_scheme(root_word, scheme.name)
            if derived:
                derivatives.append((scheme.name, derived))

        return derivatives

    def generate_and_register(self, root_word: str, scheme_name: str) -> str | None:
        """
        Génère un mot dérivé et l'enregistre dans la liste des dérivés validés
        du nœud de la racine correspondante.
        """
        derived = self.generate_word(root_word, scheme_name)
        if derived:
            node = self.root_tree.search(root_word)
            if node:
                node.add_derived(derived)
        return derived

    # ------------------------------------------------------------------ #
    #                    Validation morphologique                         #
    # ------------------------------------------------------------------ #

    @staticmethod
    def extract_root_from_word(word: str, scheme_name: str) -> str | None:
        """
        Tente d'extraire la racine trilitère d'un mot en utilisant un schème.
        
        Algorithme inverse de apply_scheme :
          1. Aligner le mot avec le schème caractère par caractère
          2. Aux positions de ف, ع, ل dans le schème, extraire les
             lettres correspondantes du mot
          3. Vérifier que les lettres non-marqueurs correspondent
        
        Args:
            word: Mot arabe à décomposer
            scheme_name: Schème candidat
        
        Returns:
            La racine extraite (3 lettres) ou None si incompatible.
        """
        if len(word) != len(scheme_name):
            return None

        r1 = r2 = r3 = None

        for w_char, s_char in zip(word, scheme_name):
            if s_char == FA:
                if r1 is None:
                    r1 = w_char
                elif r1 != w_char:
                    return None  # Incohérence
            elif s_char == AIN:
                if r2 is None:
                    r2 = w_char
                elif r2 != w_char:
                    return None
            elif s_char == LAM:
                if r3 is None:
                    r3 = w_char
                elif r3 != w_char:
                    return None
            else:
                # Caractère fixe du schème : doit correspondre exactement
                if w_char != s_char:
                    return None

        if r1 and r2 and r3:
            return r1 + r2 + r3
        return None

    def validate_word(self, word: str, root_word: str) -> tuple[bool, str | None]:
        """
        Vérifie si un mot arabe appartient morphologiquement à une racine donnée.
        
        Parcourt tous les schèmes de la table de hachage et essaie de faire
        correspondre le mot au couple (racine, schème).
        Compare avec et sans diacritiques pour un matching robuste.
        
        Args:
            word: Mot arabe à vérifier
            root_word: Racine candidate
        
        Returns:
            Tuple (True/False, schème_trouvé ou None)
        """
        word_clean = strip_tashkeel(word)
        for scheme in self.scheme_table.get_all():
            derived = self.apply_scheme(root_word, scheme.name)
            if derived and (derived == word or strip_tashkeel(derived) == word_clean):
                return (True, scheme.name)

        return (False, None)

    def identify_word(self, word: str) -> list[tuple[str, str]]:
        """
        Identifie la racine et le schème d'un mot arabe en parcourant
        toutes les racines de l'arbre et tous les schèmes.
        
        Args:
            word: Mot arabe à identifier
        
        Returns:
            Liste de tuples (racine, schème) correspondants.
        """
        results = []
        word_clean = strip_tashkeel(word)
        schemes = self.scheme_table.get_all()

        for scheme in schemes:
            # Essayer avec le mot original
            extracted_root = self.extract_root_from_word(word, scheme.name)
            if extracted_root:
                node = self.root_tree.search(extracted_root)
                if node:
                    results.append((extracted_root, scheme.name))
                    continue
            # Essayer avec le mot sans diacritiques vs schème sans diacritiques
            scheme_clean = strip_tashkeel(scheme.name)
            extracted_root = self.extract_root_from_word(word_clean, scheme_clean)
            if extracted_root:
                node = self.root_tree.search(extracted_root)
                if node and (extracted_root, scheme.name) not in results:
                    results.append((extracted_root, scheme.name))

        return results

    def validate_and_register(self, word: str, root_word: str) -> tuple[bool, str | None]:
        """
        Valide un mot et l'enregistre automatiquement comme dérivé
        si la validation réussit.
        """
        valid, scheme = self.validate_word(word, root_word)
        if valid:
            node = self.root_tree.search(root_word)
            if node:
                node.add_derived(word)
        return (valid, scheme)

    # ------------------------------------------------------------------ #
    #                    Affichage des dérivés                            #
    # ------------------------------------------------------------------ #

    def display_derivatives(self, root_word: str):
        """Affiche tous les dérivés validés d'une racine."""
        node = self.root_tree.search(root_word)
        if not node:
            print(f"  Racine '{root_word}' non trouvée dans l'arbre.")
            return

        if not node.derived_words:
            print(f"  Aucun dérivé validé pour la racine '{root_word}'.")
            return

        print(f"  Dérivés validés de '{root_word}' :")
        for word in node.derived_words:
            freq = node.frequency.get(word, 0)
            print(f"    • {word}  (fréquence : {freq})")

    def display_family(self, root_word: str):
        """
        Affiche la famille morphologique complète d'une racine
        (tous les dérivés possibles via les schèmes disponibles).
        """
        derivatives = self.generate_all_derivatives(root_word)
        if not derivatives:
            print(f"  Impossible de générer la famille de '{root_word}'.")
            return

        print(f"\n  ╔══ Famille morphologique de « {root_word} » ══╗")
        print(f"  ║{'Schème':<15} {'Mot dérivé':<15}║")
        print(f"  ╠{'═' * 30}╣")
        for scheme_name, derived in derivatives:
            print(f"  ║ {scheme_name:<14}{derived:<15}║")
        print(f"  ╚{'═' * 30}╝")
