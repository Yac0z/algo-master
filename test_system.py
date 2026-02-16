# -*- coding: utf-8 -*-
"""Tests système pour vérifier le bon fonctionnement du système."""

import os
import pytest

from avl_tree import AVLTree
from hash_table import HashTable
from morphology import MorphologyEngine

BASE = os.path.dirname(os.path.abspath(__file__))


@pytest.fixture
def tree():
    """Load an AVL tree from data/roots.txt."""
    t = AVLTree()
    t.load_from_file(os.path.join(BASE, "data", "roots.txt"))
    return t


@pytest.fixture
def table():
    """Load a hash table from data/schemes.txt."""
    ht = HashTable()
    ht.load_from_file(os.path.join(BASE, "data", "schemes.txt"))
    return ht


@pytest.fixture
def engine(tree, table):
    """Create a MorphologyEngine backed by the loaded tree and table."""
    return MorphologyEngine(tree, table)


# ── Test 1 : Arbre AVL ──

class TestAVLTree:
    def test_load_roots(self, tree):
        assert tree.size > 0

    @pytest.mark.parametrize("root_word", ["كتب", "قرأ", "علم"])
    def test_search_existing(self, tree, root_word):
        assert tree.search(root_word) is not None

    def test_search_missing(self, tree):
        assert tree.search("xyz") is None

    def test_insert_and_delete(self, tree):
        tree.insert("تست")
        assert tree.search("تست") is not None
        tree.delete("تست")
        assert tree.search("تست") is None


# ── Test 2 : Table de hachage ──

class TestHashTable:
    def test_load_schemes(self, table):
        assert table.load_factor() > 0

    @pytest.mark.parametrize("scheme_name", ["فاعل", "مفعول", "افتعل"])
    def test_search_scheme(self, table, scheme_name):
        assert table.search(scheme_name) is not None


# ── Test 3 : Génération morphologique ──

class TestGeneration:
    @pytest.mark.parametrize("root,scheme,expected", [
        ("كتب", "فاعل", "كاتب"),
        ("كتب", "مفعول", "مكتوب"),
        ("كتب", "افتعل", "اكتتب"),
        ("كتب", "تفعيل", "تكتيب"),
        ("علم", "فاعل", "عالم"),
        ("درس", "مفعول", "مدروس"),
    ])
    def test_apply_scheme(self, engine, root, scheme, expected):
        assert engine.apply_scheme(root, scheme) == expected


# ── Test 4 : Validation morphologique ──

class TestValidation:
    @pytest.mark.parametrize("word,root,expected", [
        ("كاتب", "كتب", True),
        ("مكتوب", "كتب", True),
        ("عالم", "علم", True),
        ("كاتب", "درس", False),
    ])
    def test_validate_word(self, engine, word, root, expected):
        valid, _scheme = engine.validate_word(word, root)
        assert valid == expected


# ── Test 5 : Identification d'un mot ──

class TestIdentification:
    @pytest.mark.parametrize("word", ["كاتب", "مكتوب", "عالم"])
    def test_identify_word(self, engine, word):
        results = engine.identify_word(word)
        assert len(results) > 0


# ── Test 6 : Famille morphologique ──

class TestDerivatives:
    def test_generate_all_derivatives(self, engine):
        derivs = engine.generate_all_derivatives("كتب")
        assert len(derivs) > 0
