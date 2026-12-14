"""Ikon Nerd Font yang dipakai di seluruh aplikasi."""
from rich.text import Text

# Glyph Nerd Font dihitung 1 sel oleh terminal, tetapi kebanyakan font menggambarnya
# selebar ~2 sel (melebar ke sel kosong di sebelahnya). Karena itu, kalau WIDE_ICONS = True,
# tile dibuat selebar 8 supaya ikon tepat di tengah.
# Ubah ke False kalau memakai font varian "Nerd Font Mono" (glyph dipaksa 1 sel): tile jadi 7.
IKON_LEBAR = True

# Kode glyph Nerd Font (rentang Font Awesome)
IKON = {
    "star": "\uf005",
    "lock": "\uf023",
    "skip": "\uf04e",
    "term": "\uf120",
    "home": "\uf015",
    "book": "\uf02d",
    "gear": "\uf013",
    "check": "\uf00c",
    "heart": "\uf004",
    "close": "\uf00d",
    "back": "\uf060",
    "trophy": "\uf091",
    "warn": "\uf071",
    "play": "\uf04b",
    "lock_big": "\uf023",
    "cross": "\uf00d",
    "target": "\uf140",
    "info": "\uf06a",
    "copy": "\uf0c5",
    "reset": "\uf0e2",
    "down": "\uf063",
    "up": "\uf062",
}


def ikon(name, color):
    """Mengembalikan ikon berwarna (tebal) dalam bentuk teks Rich."""
    return Text(IKON[name], style=f"bold {color}")
