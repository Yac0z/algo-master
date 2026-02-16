#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test Arabic font rendering in tkinter"""

import tkinter as tk
from tkinter import font
import sys

# Ensure UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

root = tk.Tk()
root.title("Arabic Font Test")
root.geometry("600x400")

# Get available fonts
available_fonts = sorted(font.families())
print(f"Total fonts available: {len(available_fonts)}")
print("\nArabic-capable fonts found:")
for f in available_fonts:
    if 'noto' in f.lower() or 'arabic' in f.lower() or 'dejavu' in f.lower():
        print(f"  - {f}")

# Test different fonts
test_text = "محرك البحث الصرفي العربي"  # Arabic: Search Engine

fonts_to_test = [
    "Noto Sans Arabic",
    "Noto Sans",
    "DejaVu Sans",
    "Liberation Sans",
    "Ubuntu",
    "Arial",
]

frame = tk.Frame(root)
frame.pack(fill="both", expand=True, padx=10, pady=10)

for font_name in fonts_to_test:
    try:
        test_font = (font_name, 14)
        label = tk.Label(frame, text=f"{font_name}:", font=("Arial", 10, "bold"))
        label.pack(anchor="w", pady=(10, 2))
        
        text_label = tk.Label(frame, text=test_text, font=test_font, bg="#f0f0f0", 
                             relief="sunken", padx=10, pady=5)
        text_label.pack(anchor="w", fill="x", pady=(0, 5))
    except Exception as e:
        print(f"Error with {font_name}: {e}")

root.mainloop()
