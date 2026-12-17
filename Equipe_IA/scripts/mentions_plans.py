"""mentions_plans.py — les mentions qui interdisent de diffuser un plan : une seule liste pour trois scripts.

analyser_plan.py, demande_soumission.py et documents_base.py la lisent ici. La comparaison se fait sur les LETTRES
SEULES — accents, espaces et ponctuation retirés —, pour deux raisons : la CAO colle les mots (« NE DOIVENTPAS
SERVIR »), et un plan peut écrire « APROBATION » avec un seul P.

Des PHRASES entières bloquent — « au client seulement », jamais « approbation au client » —, et les mots seuls ne font
qu'avertir : « approbation » se trouve aussi dans une note de devis (une fiche technique à soumettre pour approbation)
ou dans l'historique des révisions d'un plan émis pour construction. Devant un avertissement, regarder le cartouche,
l'état de la dernière révision.

    from mentions_plans import lettres, mentions
    bloque, a_voir = mentions(texte)   # deux listes de libellés ; bloque vide = rien n'interdit le plan
"""
import re
import unicodedata

# Bloquent : le plan ne part ni chez un fournisseur ni au chantier (module Documents).
INTERDITS = [
    ("clientseulement", "« (pour approbation) au client seulement »"),  # approbation ou aprobation, devant
    ("passerviralaconstruction", "« ne doivent pas servir à la construction »"),
    ("passervirpourlaconstruction", "« ne doivent pas servir pour la construction »"),
    ("notforconstruction", "« not for construction »"),
    ("pourcoordinationseulement", "« pour coordination seulement »"),
    ("pasutiliserpourconstruction", "« ne pas utiliser pour construction »"),
    ("pasutiliserpourlaconstruction", "« ne pas utiliser pour la construction »"),
]

# Avertissent seulement : le mot est là, mais peut-être dans une note de devis ou l'historique des révisions.
A_VERIFIER = [
    ("probation", "le mot « approbation » (une note de devis, l'historique des révisions, ou l'état du plan ?) : "
                  "regarder le cartouche, l'état de la dernière révision"),
    ("passervir", "« … pas servir … » (à quoi ?) : lire la phrase au plan"),
]


def lettres(s):
    """Le texte réduit à ses lettres, sans accent : immunisé contre les mots collés par la CAO et la ponctuation."""
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]", "", s)


def mentions(texte, deja_en_lettres=False):
    """(bloque, a_voir) : les libellés des mentions qui interdisent le plan, puis de celles qui demandent un regard."""
    t = texte if deja_en_lettres else lettres(texte)
    bloque = [dit for motif, dit in INTERDITS if motif in t]
    a_voir = [dit for motif, dit in A_VERIFIER if motif in t] if not bloque else []
    return bloque, a_voir
