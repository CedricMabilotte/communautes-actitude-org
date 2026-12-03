#!/usr/bin/env bash
# Dépôt de site/ sur Gandi Simple Hosting (SFTP). Usage : bash scripts/deployer_gandi.sh <fqdn>
# Pré-requis : site/ généré (python3 scripts/generate_site.py, vignettes comprises), clé SSH de neo.
# Dépose dans htdocs-nouveau, vérifie le nombre de fichiers, puis permute avec htdocs (l'ancien est gardé en htdocs-ancien).
set -euo pipefail
FQDN="${1:?usage : deployer_gandi.sh <fqdn>}"
INSTANCE="cebe488a-38bf-11ec-bef2-00163e9db362"
HOST="sftp.sd6.gpaas.net"
KEY="${SSH_KEY:-$HOME/.ssh/id_freechi_rsa}"
SRC="$(cd "$(dirname "$0")/.." && pwd)/site"
R="/vhosts/$FQDN"
SFTP=(sftp -4 -q -i "$KEY" -o StrictHostKeyChecking=no -o BatchMode=yes)
[ -f "$SRC/index.html" ] || { echo "site/ absent : lancer generate_site.py"; exit 1; }
LOC=$(find "$SRC" -type f | wc -l)
echo "fichiers locaux : $LOC"
{ echo "-rm htdocs-nouveau/index.html"; echo "mkdir htdocs-nouveau"; } | "${SFTP[@]}" -b - "$INSTANCE@$HOST:$R" 2>/dev/null || true
printf 'cd %s/htdocs-nouveau\nlcd %s\nput -r .\n' "$R" "$SRC" | "${SFTP[@]}" -b - "$INSTANCE@$HOST"
# sftp ne sait pas lister récursivement : on compare, dossier par dossier (profondeur 2), le nombre d'entrées.
BAD=0
while IFS= read -r d; do
  rel="${d#"$SRC"}"; rel="${rel#/}"
  l=$(find "$d" -maxdepth 1 -mindepth 1 -not -name ".*" | wc -l)   # sftp ls -1 masque les fichiers cachés
  r=$(printf 'ls -1 %s/htdocs-nouveau/%s\n' "$R" "$rel" | "${SFTP[@]}" -b - "$INSTANCE@$HOST" 2>/dev/null | grep -vc '^sftp>' || true)
  [ "$l" = "$r" ] || { echo "ÉCART $rel : local=$l distant=$r"; BAD=1; }
done < <(find "$SRC" -maxdepth 2 -type d)
[ "$BAD" = 0 ] || { echo "dépôt incomplet, aucune permutation."; exit 1; }
echo "dossiers (profondeur 2) concordants"
printf -- '-rename htdocs htdocs-ancien\nrename htdocs-nouveau htdocs\n' | "${SFTP[@]}" -b - "$INSTANCE@$HOST:$R"
echo "permuté. Ancien site conservé dans $R/htdocs-ancien (à supprimer à la main)."
