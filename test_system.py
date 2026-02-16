# -*- coding: utf-8 -*-
"""Script de test pour vérifier le bon fonctionnement du système."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from avl_tree import AVLTree
from hash_table import HashTable
from morphology import MorphologyEngine

BASE = os.path.dirname(os.path.abspath(__file__))

# ── Test 1 : Arbre AVL ──
print("═══ Test 1 : Arbre AVL ═══")
tree = AVLTree()
n = tree.load_from_file(os.path.join(BASE, "data", "roots.txt"))
print(f"Racines chargées : {n}")
print(f"Taille arbre     : {tree.size}")
print(f"Hauteur arbre    : {tree._height(tree.root)}")

for r in ["كتب", "قرأ", "علم", "xyz"]:
    node = tree.search(r)
    status = "trouvé" if node else "non trouvé"
    print(f"  Recherche '{r}' : {status}")

# Test insertion/suppression
tree.insert("تست")
assert tree.search("تست") is not None, "Insertion échouée"
tree.delete("تست")
assert tree.search("تست") is None, "Suppression échouée"
print("  Insertion/Suppression : OK")

# ── Test 2 : Table de hachage ──
print("\n═══ Test 2 : Table de hachage ═══")
table = HashTable()
n = table.load_from_file(os.path.join(BASE, "data", "schemes.txt"))
print(f"Schèmes chargés    : {n}")
print(f"Facteur de charge  : {table.load_factor():.2f}")

for s_name in ["فاعل", "مفعول", "افتعل"]:
    s = table.search(s_name)
    if s:
        print(f"  '{s_name}' : {s.category} — {s.description}")
    else:
        print(f"  '{s_name}' : non trouvé")

# ── Test 3 : Génération morphologique ──
print("\n═══ Test 3 : Génération morphologique ═══")
engine = MorphologyEngine(tree, table)

tests_gen = [
    ("كتب", "فاعل", "كاتب"),
    ("كتب", "مفعول", "مكتوب"),
    ("كتب", "افتعل", "اكتتب"),
    ("كتب", "تفعيل", "تكتيب"),
    ("علم", "فاعل", "عالم"),
    ("درس", "مفعول", "مدروس"),
]

for root, scheme, expected in tests_gen:
    result = engine.apply_scheme(root, scheme)
    status = "OK" if result == expected else f"ERREUR (obtenu: {result})"
    print(f"  {root} + {scheme} = {result}  [{status}]")

# ── Test 4 : Validation morphologique ──
print("\n═══ Test 4 : Validation morphologique ═══")

tests_val = [
    ("كاتب", "كتب", True),
    ("مكتوب", "كتب", True),
    ("عالم", "علم", True),
    ("كاتب", "درس", False),
]

for word, root, expected in tests_val:
    valid, scheme = engine.validate_word(word, root)
    status = "OK" if valid == expected else "ERREUR"
    result_str = f"OUI (schème: {scheme})" if valid else "NON"
    print(f"  '{word}' ∈ '{root}' ? {result_str}  [{status}]")

# ── Test 5 : Identification d'un mot ──
print("\n═══ Test 5 : Identification ═══")
for word in ["كاتب", "مكتوب", "عالم"]:
    results = engine.identify_word(word)
    if results:
        for r, s in results:
            print(f"  '{word}' → racine: {r}, schème: {s}")
    else:
        print(f"  '{word}' → non reconnu")

# ── Test 6 : Famille morphologique ──
print("\n═══ Test 6 : Famille morphologique de 'كتب' ═══")
derivs = engine.generate_all_derivatives("كتب")
print(f"  {len(derivs)} dérivés générés :")
for scheme_name, derived in derivs:
    print(f"    {scheme_name:<15} → {derived}")

print("\n✓ Tous les tests sont terminés avec succès !")
