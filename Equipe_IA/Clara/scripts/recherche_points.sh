#!/usr/bin/env bash
# La recherche de mes points, sans limite de temps : chaque dossier dit son code de sortie et sa durée (jamais muette).
# Usage, depuis le dossier de Clara : bash scripts/recherche_points.sh "AAAA-MM-JJ HH:MM:SS" [NNN ...]
# Sans numéro : projets_suivis.txt. Elle liste les fichiers du 01 au 05 modifiés ou créés depuis cette heure, et aussi
# les DOSSIERS changés (« [dossier] ») : un fichier déplacé, renommé ou retiré garde ses heures et ne paraît pas aux
# fichiers ; son dossier, lui, change d'heure. Une écriture en place ne change pas le dossier. Lecture seule.
DEPUIS="$1"
if [ -z "$DEPUIS" ]; then echo "Usage : bash scripts/recherche_points.sh \"AAAA-MM-JJ HH:MM:SS\" [NNN ...]"; exit 1; fi
shift
ICI="$(cd "$(dirname "$0")" && pwd)"
CLARA="$(dirname "$ICI")"
CLIENTS="$(dirname "$(dirname "$CLARA")")/Dossier Clients"
if [ ! -d "$CLIENTS" ]; then echo "=== Dossier Clients introuvable : $CLIENTS"; exit 2; fi
if [ "$#" -gt 0 ]; then LISTE="$*"; else LISTE="$(tr -d '\r' < "$CLARA/projets_suivis.txt" 2>/dev/null | grep -E '^[0-9]{3}$')"; fi
for n in $LISTE; do
  d=$(ls -d "$CLIENTS/$n."* 2>/dev/null | head -1)
  if [ -z "$d" ]; then echo "=== $n : dossier introuvable"; continue; fi
  t0=$(date +%s)
  sortie=$(find "$d" -mindepth 1 \( -path "*/01.*" -o -path "*/02.*" -o -path "*/03.*" -o -path "*/04.*" -o -path "*/05.*" \) \
           \( -type f \( -newermt "$DEPUIS" -o -newerBt "$DEPUIS" \) -printf "%TY-%Tm-%Td %TH:%TM  %p\n" \
              -o -type d -newermt "$DEPUIS" -printf "%TY-%Tm-%Td %TH:%TM  [dossier] %p/\n" \) 2>&1)
  code=$?
  t1=$(date +%s)
  echo "=== $n : code $code, $((t1 - t0)) s"
  printf '%s\n' "$sortie" | sed "s#$CLIENTS/##" | grep -v '^$' | cut -c1-220
done
echo "=== FIN"
