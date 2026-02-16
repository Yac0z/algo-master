# -*- coding: utf-8 -*-
"""
Module : avl_tree.py
Description : Arbre AVL pour l'indexation et la gestion des racines arabes trilitères.

Chaque nœud contient :
  - La racine arabe (ex. "كتب")
  - Une liste de mots dérivés validés
  - Un dictionnaire de fréquences d'apparition des dérivés
"""


class AVLNode:
    """Nœud d'un arbre AVL contenant une racine arabe et ses dérivés."""

    def __init__(self, root_word: str):
        self.root_word: str = root_word          # Racine arabe (ex. "كتب")
        self.left: AVLNode | None = None
        self.right: AVLNode | None = None
        self.height: int = 1
        self.derived_words: list[str] = []        # Liste des mots dérivés validés
        self.frequency: dict[str, int] = {}       # Fréquence d'apparition de chaque dérivé

    def add_derived(self, word: str):
        """Ajoute un mot dérivé validé et met à jour sa fréquence."""
        if word not in self.derived_words:
            self.derived_words.append(word)
            self.frequency[word] = 1
        else:
            self.frequency[word] += 1

    def __repr__(self):
        return f"AVLNode({self.root_word}, dérivés={self.derived_words})"


class AVLTree:
    """
    Arbre AVL pour le stockage et la recherche efficace des racines arabes.
    
    Complexité :
      - Insertion : O(log n)
      - Recherche : O(log n)
      - Suppression : O(log n)
    grâce à l'auto-équilibrage.
    """

    def __init__(self):
        self.root: AVLNode | None = None
        self.size: int = 0

    # ------------------------------------------------------------------ #
    #                         Fonctions utilitaires                       #
    # ------------------------------------------------------------------ #

    def _height(self, node: AVLNode | None) -> int:
        """Retourne la hauteur d'un nœud (0 si None)."""
        return node.height if node else 0

    def _balance_factor(self, node: AVLNode | None) -> int:
        """Retourne le facteur d'équilibre d'un nœud."""
        if not node:
            return 0
        return self._height(node.left) - self._height(node.right)

    def _update_height(self, node: AVLNode):
        """Met à jour la hauteur d'un nœud."""
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    # ------------------------------------------------------------------ #
    #                            Rotations                                #
    # ------------------------------------------------------------------ #

    def _rotate_right(self, z: AVLNode) -> AVLNode:
        """Rotation droite autour du nœud z."""
        y = z.left
        t3 = y.right

        y.right = z
        z.left = t3

        self._update_height(z)
        self._update_height(y)
        return y

    def _rotate_left(self, z: AVLNode) -> AVLNode:
        """Rotation gauche autour du nœud z."""
        y = z.right
        t2 = y.left

        y.left = z
        z.right = t2

        self._update_height(z)
        self._update_height(y)
        return y

    def _rebalance(self, node: AVLNode) -> AVLNode:
        """Rééquilibre le sous-arbre enraciné à 'node' si nécessaire."""
        self._update_height(node)
        bf = self._balance_factor(node)

        # Cas Gauche-Gauche
        if bf > 1 and self._balance_factor(node.left) >= 0:
            return self._rotate_right(node)

        # Cas Gauche-Droite
        if bf > 1 and self._balance_factor(node.left) < 0:
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        # Cas Droite-Droite
        if bf < -1 and self._balance_factor(node.right) <= 0:
            return self._rotate_left(node)

        # Cas Droite-Gauche
        if bf < -1 and self._balance_factor(node.right) > 0:
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    # ------------------------------------------------------------------ #
    #                            Insertion                                #
    # ------------------------------------------------------------------ #

    def insert(self, root_word: str) -> bool:
        """
        Insère une racine arabe dans l'arbre AVL.
        Retourne True si l'insertion a réussi, False si la racine existe déjà.
        """
        if self.search(root_word):
            return False
        self.root = self._insert_rec(self.root, root_word)
        self.size += 1
        return True

    def _insert_rec(self, node: AVLNode | None, root_word: str) -> AVLNode:
        """Insertion récursive avec rééquilibrage."""
        if not node:
            return AVLNode(root_word)

        if root_word < node.root_word:
            node.left = self._insert_rec(node.left, root_word)
        elif root_word > node.root_word:
            node.right = self._insert_rec(node.right, root_word)
        else:
            return node  # Racine déjà présente

        return self._rebalance(node)

    # ------------------------------------------------------------------ #
    #                            Recherche                                #
    # ------------------------------------------------------------------ #

    def search(self, root_word: str) -> AVLNode | None:
        """
        Recherche une racine dans l'arbre.
        Retourne le nœud correspondant ou None.
        Complexité : O(log n) pour un arbre équilibré.
        """
        return self._search_rec(self.root, root_word)

    def _search_rec(self, node: AVLNode | None, root_word: str) -> AVLNode | None:
        """Recherche récursive dans l'arbre."""
        if not node:
            return None
        if root_word == node.root_word:
            return node
        elif root_word < node.root_word:
            return self._search_rec(node.left, root_word)
        else:
            return self._search_rec(node.right, root_word)

    # ------------------------------------------------------------------ #
    #                           Suppression                               #
    # ------------------------------------------------------------------ #

    def delete(self, root_word: str) -> bool:
        """
        Supprime une racine de l'arbre AVL.
        Retourne True si la suppression a réussi, False si la racine n'existe pas.
        """
        if not self.search(root_word):
            return False
        self.root = self._delete_rec(self.root, root_word)
        self.size -= 1
        return True

    def _delete_rec(self, node: AVLNode | None, root_word: str) -> AVLNode | None:
        """Suppression récursive avec rééquilibrage."""
        if not node:
            return None

        if root_word < node.root_word:
            node.left = self._delete_rec(node.left, root_word)
        elif root_word > node.root_word:
            node.right = self._delete_rec(node.right, root_word)
        else:
            # Nœud trouvé
            if not node.left:
                return node.right
            elif not node.right:
                return node.left
            # Nœud avec deux enfants : trouver le successeur inordre
            successor = self._min_node(node.right)
            node.root_word = successor.root_word
            node.derived_words = list(successor.derived_words)
            node.frequency = dict(successor.frequency)
            node.right = self._delete_rec(node.right, successor.root_word)

        return self._rebalance(node)

    def _min_node(self, node: AVLNode) -> AVLNode:
        """Retourne le nœud avec la plus petite valeur dans le sous-arbre."""
        current = node
        while current.left:
            current = current.left
        return current

    # ------------------------------------------------------------------ #
    #                           Parcours                                  #
    # ------------------------------------------------------------------ #

    def inorder(self) -> list[AVLNode]:
        """Parcours infixe (trié) de l'arbre. Retourne la liste des nœuds."""
        result = []
        self._inorder_rec(self.root, result)
        return result

    def _inorder_rec(self, node: AVLNode | None, result: list):
        """Parcours infixe récursif."""
        if node:
            self._inorder_rec(node.left, result)
            result.append(node)
            self._inorder_rec(node.right, result)

    def display(self):
        """Affiche l'arbre de manière structurée."""
        if not self.root:
            print("  (arbre vide)")
            return
        self._display_rec(self.root, "", True)

    def _display_rec(self, node: AVLNode | None, prefix: str, is_left: bool):
        """Affichage récursif de l'arbre avec indentation."""
        if node:
            connector = "├── " if is_left else "└── "
            derived_info = f" [{len(node.derived_words)} dérivés]" if node.derived_words else ""
            print(f"{prefix}{connector}{node.root_word} (h={node.height}){derived_info}")
            new_prefix = prefix + ("│   " if is_left else "    ")
            self._display_rec(node.left, new_prefix, True)
            self._display_rec(node.right, new_prefix, False)

    def get_all_roots(self) -> list[str]:
        """Retourne toutes les racines stockées dans l'arbre (triées)."""
        return [node.root_word for node in self.inorder()]

    # ------------------------------------------------------------------ #
    #                     Chargement depuis fichier                       #
    # ------------------------------------------------------------------ #

    def load_from_file(self, filepath: str) -> int:
        """
        Charge des racines depuis un fichier texte (une racine par ligne).
        Retourne le nombre de racines insérées.
        """
        count = 0
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                for line in f:
                    root_word = line.strip()
                    if root_word and self.insert(root_word):
                        count += 1
        except FileNotFoundError:
            print(f"  Erreur : fichier '{filepath}' introuvable.")
        return count
