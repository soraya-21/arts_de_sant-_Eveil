"""Petites fonctions de normalisation du texte (français)."""
import re
import unicodedata


def sans_accents(s):
    """« Côte d'Ivoire » → « cote d'ivoire » : pour la recherche et le tri."""
    decompose = unicodedata.normalize("NFD", str(s))
    return "".join(c for c in decompose if not unicodedata.combining(c)).lower()


def cle_fr(s):
    """Clé de tri proche de l'ordre alphabétique français."""
    return (sans_accents(s), s)


def capitaliser(s):
    """« jean-marc  dupont » → « Jean-Marc Dupont »."""
    s = re.sub(r"\s+", " ", str(s or "").strip())
    return re.sub(r"(^|[\s-])(\w)", lambda m: m[1] + m[2].upper(), s)
