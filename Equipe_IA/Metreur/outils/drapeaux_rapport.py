# Les drapeaux et les comptes d'un rapport de envoyer_metre_eg.py, sans aucun prix : l'étape, le statut, conforme, essai
# et ecrit du serveur, les comptes, les nombres du bordereau et de la géométrie, remplace.
#   python -B -X utf8 outils/drapeaux_rapport.py <rapport.json>
import json
import sys

USAGE = "Les drapeaux et les comptes d'un rapport de envoyer_metre_eg.py, sans aucun prix : l'étape, le statut, conforme, essai\net ecrit du serveur, les comptes, les nombres du bordereau et de la géométrie, remplace.\npython -B -X utf8 outils/drapeaux_rapport.py <rapport.json>"
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
    print(USAGE)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
r = json.load(open(sys.argv[1], encoding="utf-8"))
rep = r.get("reponse") if isinstance(r.get("reponse"), dict) else {}
b, g = rep.get("bordereau") or {}, rep.get("geometrie") or {}
n = lambda v: len(v) if isinstance(v, list) else v
print("étape", r.get("etape"), "| le", r.get("le"), "| outil", r.get("outil_sha256"), "| certitude", r.get("certitude"),
      "| importer", r.get("importer"), "| remplacer", r.get("remplacer"))
print("statut", r.get("statut"), "| conforme", r.get("conforme"), "| raisons", r.get("raisons"))
print("serveur : essai", rep.get("essai"), "| ecrit", rep.get("ecrit"), "| signature", rep.get("signature"))
print("comptes", rep.get("comptes"))
print("bordereau : attendues", b.get("attendues"), "| moteur", b.get("moteur"), "| identiques", b.get("identiques"),
      "| arrondis", n(b.get("arrondis")), "| écarts", n(b.get("ecarts")), "| manquantes", n(b.get("manquantes")),
      "| en trop", n(b.get("en_trop")), "| erreurs", n(b.get("erreurs_formule")))
print("géométrie : contrôlées", g.get("controlees"), "| écarts", n(g.get("ecarts")))
rem = rep.get("remplace") or {}
print("remplace :", {k: rem.get(k) for k in ("signature", "mesures", "calques", "groupes", "forcees")})
