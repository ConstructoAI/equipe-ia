#!/bin/bash
# Reconstitue le dossier de livraison, l'archive .zip et la page web à partir de out/ (voir livrer.py).
set -e
cd "$(dirname "$0")"
python3 livrer.py
