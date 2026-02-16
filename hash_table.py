# -*- coding: utf-8 -*-
"""
Module : hash_table.py
Description : Table de hachage implémentée manuellement pour la gestion
              des schèmes morphologiques arabes.

Chaque entrée associe :
  - Clé   : le nom du schème (ex. "فاعل")
  - Valeur : un objet Scheme contenant la représentation abstraite
             et la règle de transformation algorithmique.

Résolution de collisions par chaînage (listes chaînées).
"""


class Scheme:
    """
    Représente un schème morphologique arabe.

    Attributs :
      - name        : nom du schème (ex. "فاعل")
      - pattern     : représentation abstraite (positions des lettres-racine)
      - description : description textuelle du schème
      - category    : catégorie grammaticale du résultat (nom, verbe, adjectif…)
    """

    def __init__(self, name: str, description: str = "", category: str = ""):
        self.name: str = name
        self.description: str = description
        self.category: str = category

    def __repr__(self):
        return f"Scheme({self.name}, {self.category})"

    def __str__(self):
        return f"{self.name} — {self.description}" if self.description else self.name


class HashEntry:
    """Entrée dans la table de hachage (élément d'une liste chaînée)."""

    def __init__(self, key: str, value: Scheme):
        self.key: str = key
        self.value: Scheme = value
        self.next: 'HashEntry | None' = None


class HashTable:
    """
    Table de hachage avec chaînage pour stocker les schèmes morphologiques.

    Complexité moyenne :
      - Insertion     : O(1)
      - Recherche     : O(1) en moyenne, O(n) au pire cas
      - Suppression   : O(1) en moyenne
    """

    DEFAULT_SIZE = 31  # Nombre premier pour une bonne distribution

    def __init__(self, size: int = DEFAULT_SIZE):
        self.size: int = size
        self.table: list[HashEntry | None] = [None] * size
        self.count: int = 0  # Nombre d'éléments stockés

    # ------------------------------------------------------------------ #
    #                       Fonction de hachage                           #
    # ------------------------------------------------------------------ #

    def _hash(self, key: str) -> int:
        """
        Fonction de hachage basée sur la somme pondérée des codes Unicode
        des caractères de la clé. Utilise un facteur premier (31) pour
        une meilleure distribution.
        
        h(key) = Σ (ord(c) * 31^i) mod table_size
        """
        h = 0
        for i, char in enumerate(key):
            h = (h * 31 + ord(char)) % self.size
        return h

    # ------------------------------------------------------------------ #
    #                           Insertion                                 #
    # ------------------------------------------------------------------ #

    def insert(self, key: str, scheme: Scheme) -> bool:
        """
        Insère un schème dans la table de hachage.
        Si la clé existe déjà, met à jour la valeur.
        Retourne True si c'est une nouvelle insertion, False si mise à jour.
        """
        index = self._hash(key)
        current = self.table[index]

        # Vérifier si la clé existe déjà
        while current:
            if current.key == key:
                current.value = scheme  # Mise à jour
                return False
            current = current.next

        # Nouvelle insertion en tête de liste
        new_entry = HashEntry(key, scheme)
        new_entry.next = self.table[index]
        self.table[index] = new_entry
        self.count += 1
        return True

    # ------------------------------------------------------------------ #
    #                           Recherche                                 #
    # ------------------------------------------------------------------ #

    def search(self, key: str) -> Scheme | None:
        """
        Recherche un schème par sa clé (nom du schème).
        Retourne l'objet Scheme ou None si non trouvé.
        """
        index = self._hash(key)
        current = self.table[index]

        while current:
            if current.key == key:
                return current.value
            current = current.next

        return None

    def contains(self, key: str) -> bool:
        """Vérifie si un schème existe dans la table."""
        return self.search(key) is not None

    # ------------------------------------------------------------------ #
    #                          Suppression                                #
    # ------------------------------------------------------------------ #

    def delete(self, key: str) -> bool:
        """
        Supprime un schème de la table.
        Retourne True si la suppression a réussi, False sinon.
        """
        index = self._hash(key)
        current = self.table[index]
        prev = None

        while current:
            if current.key == key:
                if prev:
                    prev.next = current.next
                else:
                    self.table[index] = current.next
                self.count -= 1
                return True
            prev = current
            current = current.next

        return False

    # ------------------------------------------------------------------ #
    #                       Affichage & parcours                          #
    # ------------------------------------------------------------------ #

    def get_all(self) -> list[Scheme]:
        """Retourne la liste de tous les schèmes stockés."""
        schemes = []
        for bucket in self.table:
            current = bucket
            while current:
                schemes.append(current.value)
                current = current.next
        return schemes

    def get_all_keys(self) -> list[str]:
        """Retourne la liste de toutes les clés (noms de schèmes)."""
        keys = []
        for bucket in self.table:
            current = bucket
            while current:
                keys.append(current.key)
                current = current.next
        return keys

    def display(self):
        """Affiche le contenu de la table de hachage."""
        if self.count == 0:
            print("  (table vide)")
            return
        for i, bucket in enumerate(self.table):
            if bucket:
                entries = []
                current = bucket
                while current:
                    entries.append(f"{current.key}")
                    current = current.next
                print(f"  [{i:2d}] → {' → '.join(entries)}")

    def load_factor(self) -> float:
        """Retourne le facteur de charge de la table."""
        return self.count / self.size if self.size > 0 else 0

    # ------------------------------------------------------------------ #
    #                   Chargement depuis fichier                         #
    # ------------------------------------------------------------------ #

    def load_from_file(self, filepath: str) -> int:
        """
        Charge des schèmes depuis un fichier texte.
        Format attendu par ligne : nom_schème|description|catégorie
        Retourne le nombre de schèmes chargés.
        """
        count = 0
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split("|")
                    name = parts[0].strip()
                    description = parts[1].strip() if len(parts) > 1 else ""
                    category = parts[2].strip() if len(parts) > 2 else ""
                    scheme = Scheme(name, description, category)
                    if self.insert(name, scheme):
                        count += 1
        except FileNotFoundError:
            print(f"  Erreur : fichier '{filepath}' introuvable.")
        return count
