# -*- coding: utf-8 -*-
"""
Module : main.py
Description : Interface en ligne de commande (CLI) interactive pour le 
              Moteur de Recherche Morphologique et Générateur de Dérivation Arabe.

Année universitaire : 2025-2026
Département : GLSI – 1ING
Cours : Algorithmique

Usage :
    python main.py
"""

import os
import sys

from avl_tree import AVLTree
from hash_table import HashTable, Scheme
from morphology import MorphologyEngine


# ====================================================================== #
#                         Configuration                                   #
# ====================================================================== #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOTS_FILE = os.path.join(BASE_DIR, "data", "roots.txt")
SCHEMES_FILE = os.path.join(BASE_DIR, "data", "schemes.txt")


# ====================================================================== #
#                     Fonctions d'affichage                               #
# ====================================================================== #

def clear_screen():
    """Nettoie le terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def print_header():
    """Affiche l'en-tête du programme."""
    print("=" * 60)
    print("   محرك البحث الصرفي ومولد الاشتقاق العربي")
    print("   Moteur de Recherche Morphologique Arabe")
    print("=" * 60)
    print()


def print_menu():
    """Affiche le menu principal."""
    print("\n╔══════════════════════════════════════════════════════╗")
    print("║              MENU PRINCIPAL                         ║")
    print("╠══════════════════════════════════════════════════════╣")
    print("║  1. Gestion des racines                             ║")
    print("║  2. Gestion des schèmes                             ║")
    print("║  3. Génération morphologique                        ║")
    print("║  4. Validation morphologique                        ║")
    print("║  5. Exploration lexicale                            ║")
    print("║  6. Statistiques                                    ║")
    print("║  0. Quitter                                         ║")
    print("╚══════════════════════════════════════════════════════╝")


def print_submenu_roots():
    """Sous-menu pour la gestion des racines."""
    print("\n  ── Gestion des racines ──")
    print("  1. Afficher toutes les racines")
    print("  2. Rechercher une racine")
    print("  3. Ajouter une racine")
    print("  4. Supprimer une racine")
    print("  5. Afficher l'arbre AVL")
    print("  6. Afficher les dérivés d'une racine")
    print("  0. Retour au menu principal")


def print_submenu_schemes():
    """Sous-menu pour la gestion des schèmes."""
    print("\n  ── Gestion des schèmes ──")
    print("  1. Afficher tous les schèmes")
    print("  2. Rechercher un schème")
    print("  3. Ajouter un schème")
    print("  4. Modifier un schème")
    print("  5. Supprimer un schème")
    print("  6. Afficher la table de hachage")
    print("  0. Retour au menu principal")


def print_submenu_generation():
    """Sous-menu pour la génération morphologique."""
    print("\n  ── Génération morphologique ──")
    print("  1. Générer un mot (racine + schème)")
    print("  2. Générer toute la famille morphologique")
    print("  3. Générer et enregistrer un dérivé")
    print("  0. Retour au menu principal")


def print_submenu_validation():
    """Sous-menu pour la validation morphologique."""
    print("\n  ── Validation morphologique ──")
    print("  1. Vérifier mot → racine")
    print("  2. Identifier un mot (trouver racine + schème)")
    print("  3. Valider et enregistrer")
    print("  0. Retour au menu principal")


def print_submenu_exploration():
    """Sous-menu pour l'exploration lexicale."""
    print("\n  ── Exploration lexicale ──")
    print("  1. Dictionnaire morphologique d'une racine")
    print("  2. Recherche inverse (mot → racine)")
    print("  3. Comparer deux racines")
    print("  0. Retour au menu principal")


def pause():
    """Met en pause et attend l'utilisateur."""
    input("\n  Appuyez sur Entrée pour continuer...")


# ====================================================================== #
#                    Fonctions de gestion des racines                     #
# ====================================================================== #

def menu_roots(tree: AVLTree, engine: MorphologyEngine):
    """Gestion interactive des racines arabes."""
    while True:
        print_submenu_roots()
        choice = input("\n  Choix : ").strip()

        if choice == "1":
            # Afficher toutes les racines
            roots = tree.get_all_roots()
            if roots:
                print(f"\n  {len(roots)} racine(s) stockée(s) :")
                # Afficher en colonnes
                cols = 5
                for i in range(0, len(roots), cols):
                    row = roots[i:i + cols]
                    print("    " + "  |  ".join(row))
            else:
                print("  Aucune racine dans l'arbre.")

        elif choice == "2":
            # Rechercher une racine
            root_word = input("  Entrez la racine à rechercher : ").strip()
            node = tree.search(root_word)
            if node:
                print(f"  ✓ Racine '{root_word}' trouvée.")
                print(f"    Dérivés validés : {len(node.derived_words)}")
                if node.derived_words:
                    for w in node.derived_words:
                        print(f"      • {w} (fréq. {node.frequency.get(w, 0)})")
            else:
                print(f"  ✗ Racine '{root_word}' non trouvée.")

        elif choice == "3":
            # Ajouter une racine
            root_word = input("  Entrez la nouvelle racine (3 lettres) : ").strip()
            if len(root_word) != 3:
                print("  ⚠ Une racine trilitère doit comporter exactement 3 lettres.")
            elif tree.insert(root_word):
                print(f"  ✓ Racine '{root_word}' ajoutée avec succès.")
            else:
                print(f"  ⚠ La racine '{root_word}' existe déjà.")

        elif choice == "4":
            # Supprimer une racine
            root_word = input("  Entrez la racine à supprimer : ").strip()
            if tree.delete(root_word):
                print(f"  ✓ Racine '{root_word}' supprimée.")
            else:
                print(f"  ✗ Racine '{root_word}' non trouvée.")

        elif choice == "5":
            # Afficher l'arbre
            print("\n  Structure de l'arbre AVL :")
            tree.display()

        elif choice == "6":
            # Afficher les dérivés d'une racine
            root_word = input("  Entrez la racine : ").strip()
            engine.display_derivatives(root_word)

        elif choice == "0":
            break

        pause()


# ====================================================================== #
#                   Fonctions de gestion des schèmes                     #
# ====================================================================== #

def menu_schemes(table: HashTable):
    """Gestion interactive des schèmes morphologiques."""
    while True:
        print_submenu_schemes()
        choice = input("\n  Choix : ").strip()

        if choice == "1":
            # Afficher tous les schèmes
            schemes = table.get_all()
            if schemes:
                print(f"\n  {len(schemes)} schème(s) stocké(s) :")
                print(f"  {'Schème':<15} {'Catégorie':<15} {'Description'}")
                print(f"  {'─' * 60}")
                for s in schemes:
                    print(f"  {s.name:<15} {s.category:<15} {s.description}")
            else:
                print("  Aucun schème dans la table.")

        elif choice == "2":
            # Rechercher un schème
            name = input("  Entrez le nom du schème : ").strip()
            scheme = table.search(name)
            if scheme:
                print(f"  ✓ Schème trouvé : {scheme}")
                print(f"    Catégorie   : {scheme.category}")
                print(f"    Description : {scheme.description}")
            else:
                print(f"  ✗ Schème '{name}' non trouvé.")

        elif choice == "3":
            # Ajouter un schème
            name = input("  Nom du schème : ").strip()
            desc = input("  Description : ").strip()
            cat = input("  Catégorie (nom/verbe/adjectif) : ").strip()
            scheme = Scheme(name, desc, cat)
            if table.insert(name, scheme):
                print(f"  ✓ Schème '{name}' ajouté.")
            else:
                print(f"  ⚠ Schème '{name}' mis à jour.")

        elif choice == "4":
            # Modifier un schème
            name = input("  Nom du schème à modifier : ").strip()
            scheme = table.search(name)
            if scheme:
                print(f"  Schème actuel : {scheme}")
                new_desc = input(f"  Nouvelle description [{scheme.description}] : ").strip()
                new_cat = input(f"  Nouvelle catégorie [{scheme.category}] : ").strip()
                if new_desc:
                    scheme.description = new_desc
                if new_cat:
                    scheme.category = new_cat
                print(f"  ✓ Schème '{name}' mis à jour.")
            else:
                print(f"  ✗ Schème '{name}' non trouvé.")

        elif choice == "5":
            # Supprimer un schème
            name = input("  Nom du schème à supprimer : ").strip()
            if table.delete(name):
                print(f"  ✓ Schème '{name}' supprimé.")
            else:
                print(f"  ✗ Schème '{name}' non trouvé.")

        elif choice == "6":
            # Afficher la table de hachage
            print("\n  Table de hachage des schèmes :")
            print(f"  Facteur de charge : {table.load_factor():.2f}")
            table.display()

        elif choice == "0":
            break

        pause()


# ====================================================================== #
#                   Génération morphologique                             #
# ====================================================================== #

def menu_generation(engine: MorphologyEngine, table: HashTable):
    """Menu de génération morphologique."""
    while True:
        print_submenu_generation()
        choice = input("\n  Choix : ").strip()

        if choice == "1":
            # Générer un mot
            root_word = input("  Racine : ").strip()
            scheme_name = input("  Schème : ").strip()
            derived = engine.generate_word(root_word, scheme_name)
            if derived:
                print(f"\n  Résultat : {root_word} + {scheme_name} → {derived}")
            else:
                print("  ⚠ Racine ou schème invalide.")

        elif choice == "2":
            # Famille morphologique complète
            root_word = input("  Racine : ").strip()
            engine.display_family(root_word)

        elif choice == "3":
            # Générer et enregistrer
            root_word = input("  Racine : ").strip()
            scheme_name = input("  Schème : ").strip()
            derived = engine.generate_and_register(root_word, scheme_name)
            if derived:
                print(f"  ✓ Mot '{derived}' généré et enregistré.")
            else:
                print("  ⚠ Racine ou schème invalide.")

        elif choice == "0":
            break

        pause()


# ====================================================================== #
#                    Validation morphologique                             #
# ====================================================================== #

def menu_validation(engine: MorphologyEngine):
    """Menu de validation morphologique."""
    while True:
        print_submenu_validation()
        choice = input("\n  Choix : ").strip()

        if choice == "1":
            # Vérifier mot → racine
            word = input("  Mot à vérifier : ").strip()
            root_word = input("  Racine candidate : ").strip()
            valid, scheme = engine.validate_word(word, root_word)
            if valid:
                print(f"\n  ✓ OUI — Le mot '{word}' appartient à la racine '{root_word}'")
                print(f"    Schème identifié : {scheme}")
            else:
                print(f"\n  ✗ NON — Le mot '{word}' n'appartient pas à la racine '{root_word}'")

        elif choice == "2":
            # Identifier un mot
            word = input("  Mot à identifier : ").strip()
            results = engine.identify_word(word)
            if results:
                print(f"\n  Résultats pour '{word}' :")
                for root, scheme in results:
                    print(f"    • Racine : {root}  |  Schème : {scheme}")
            else:
                print(f"  ✗ Aucune correspondance trouvée pour '{word}'.")

        elif choice == "3":
            # Valider et enregistrer
            word = input("  Mot à valider : ").strip()
            root_word = input("  Racine candidate : ").strip()
            valid, scheme = engine.validate_and_register(word, root_word)
            if valid:
                print(f"  ✓ Mot '{word}' validé (schème: {scheme}) et enregistré.")
            else:
                print(f"  ✗ Validation échouée.")

        elif choice == "0":
            break

        pause()


# ====================================================================== #
#                      Exploration lexicale                               #
# ====================================================================== #

def menu_exploration(engine: MorphologyEngine, tree: AVLTree, table: HashTable):
    """Menu d'exploration lexicale (fonctionnalités additionnelles)."""
    while True:
        print_submenu_exploration()
        choice = input("\n  Choix : ").strip()

        if choice == "1":
            # Dictionnaire morphologique
            root_word = input("  Racine : ").strip()
            node = tree.search(root_word)
            if not node:
                print(f"  ✗ Racine '{root_word}' non trouvée.")
            else:
                print(f"\n  ═══ Dictionnaire morphologique de « {root_word} » ═══")
                engine.display_family(root_word)
                print()
                engine.display_derivatives(root_word)

        elif choice == "2":
            # Recherche inverse
            word = input("  Mot à rechercher : ").strip()
            results = engine.identify_word(word)
            if results:
                print(f"\n  Analyse de '{word}' :")
                for root, scheme in results:
                    print(f"    Racine : {root}  →  Schème : {scheme}")
                    # Afficher d'autres mots de la même famille
                    sibling_derivs = engine.generate_all_derivatives(root)
                    if sibling_derivs:
                        print(f"    Autres mots de la famille '{root}' :")
                        for s_name, s_word in sibling_derivs[:8]:
                            marker = " ◄" if s_word == word else ""
                            print(f"      • {s_name} → {s_word}{marker}")
            else:
                print(f"  ✗ Mot '{word}' non reconnu.")

        elif choice == "3":
            # Comparer deux racines
            root1 = input("  Première racine : ").strip()
            root2 = input("  Deuxième racine : ").strip()
            n1 = tree.search(root1)
            n2 = tree.search(root2)
            if not n1:
                print(f"  ✗ Racine '{root1}' non trouvée.")
            elif not n2:
                print(f"  ✗ Racine '{root2}' non trouvée.")
            else:
                d1 = engine.generate_all_derivatives(root1)
                d2 = engine.generate_all_derivatives(root2)
                print(f"\n  Comparaison : « {root1} » vs « {root2} »")
                print(f"  {'Schème':<15} {root1:<15} {root2:<15}")
                print(f"  {'─' * 45}")
                schemes_all = table.get_all()
                for s in schemes_all:
                    w1 = engine.apply_scheme(root1, s.name) or "—"
                    w2 = engine.apply_scheme(root2, s.name) or "—"
                    print(f"  {s.name:<15} {w1:<15} {w2:<15}")

        elif choice == "0":
            break

        pause()


# ====================================================================== #
#                          Statistiques                                   #
# ====================================================================== #

def show_statistics(tree: AVLTree, table: HashTable):
    """Affiche les statistiques globales du système."""
    print("\n  ═══ Statistiques du système ═══")
    print(f"  Nombre de racines    : {tree.size}")
    print(f"  Hauteur de l'arbre   : {tree._height(tree.root)}")
    print(f"  Nombre de schèmes    : {table.count}")
    print(f"  Taille table hachage : {table.size}")
    print(f"  Facteur de charge    : {table.load_factor():.2f}")

    # Compter le total des dérivés validés
    total_derived = 0
    nodes = tree.inorder()
    max_derived_node = None
    max_derived_count = 0
    for node in nodes:
        count = len(node.derived_words)
        total_derived += count
        if count > max_derived_count:
            max_derived_count = count
            max_derived_node = node

    print(f"  Total dérivés validés: {total_derived}")
    if max_derived_node and max_derived_count > 0:
        print(f"  Racine la plus riche : {max_derived_node.root_word} ({max_derived_count} dérivés)")

    # Combinaisons possibles
    combos = tree.size * table.count
    print(f"  Dérivations possibles: {combos} (racines × schèmes)")


# ====================================================================== #
#                         Point d'entrée                                  #
# ====================================================================== #

def main():
    """Point d'entrée principal de l'application."""
    # Configurer l'encodage UTF-8 pour le support de l'arabe
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    clear_screen()
    print_header()

    # Initialiser les structures de données
    print("  Initialisation du système...")

    # 1. Arbre AVL pour les racines
    tree = AVLTree()
    n_roots = tree.load_from_file(ROOTS_FILE)
    print(f"  ✓ {n_roots} racine(s) chargée(s) depuis le fichier.")

    # 2. Table de hachage pour les schèmes
    table = HashTable()
    n_schemes = table.load_from_file(SCHEMES_FILE)
    print(f"  ✓ {n_schemes} schème(s) chargé(s) depuis le fichier.")

    # 3. Moteur morphologique
    engine = MorphologyEngine(tree, table)
    print(f"  ✓ Moteur morphologique initialisé.")
    print(f"  ✓ {tree.size * table.count} dérivations possibles.")

    # Boucle principale
    while True:
        print_menu()
        choice = input("\n  Votre choix : ").strip()

        if choice == "1":
            menu_roots(tree, engine)
        elif choice == "2":
            menu_schemes(table)
        elif choice == "3":
            menu_generation(engine, table)
        elif choice == "4":
            menu_validation(engine)
        elif choice == "5":
            menu_exploration(engine, tree, table)
        elif choice == "6":
            show_statistics(tree, table)
            pause()
        elif choice == "0":
            print("\n  Au revoir ! مع السلامة")
            break
        else:
            print("  ⚠ Choix invalide.")


if __name__ == "__main__":
    main()
