#!/usr/bin/env bash
# Chaîne de publication hors GitHub : tire main depuis Forgejo, régénère vignettes (incrémental) et site, dépose sur Gandi.
# Usage : bash scripts/publier.sh [fqdn]        (défaut : peuples.actitude.org)
# Variables : REMOTE (défaut origin), BRANCH (défaut main), FORCER=1 pour publier même sans nouveau commit, PY (défaut python3).
# Un verrou empêche deux passes simultanées. Sortie journalisée dans _build/publier.log.
set -euo pipefail
cd "$(dirname "$0")/.."
FQDN="${1:-peuples.actitude.org}"; REMOTE="${REMOTE:-origin}"; BRANCH="${BRANCH:-main}"; PY="${PY:-python3}"
mkdir -p _build
exec 9>_build/publier.lock
flock -n 9 || { echo "une publication est déjà en cours"; exit 0; }
log() { printf '%s %s\n' "$(date -Is)" "$*" | tee -a _build/publier.log; }
git fetch -q "$REMOTE" "$BRANCH"
AVANT=$(git rev-parse HEAD); CIBLE=$(git rev-parse "$REMOTE/$BRANCH")
if [ "$AVANT" = "$CIBLE" ] && [ "${FORCER:-0}" != 1 ] && [ -f _build/dernier-deploiement-$FQDN ] && [ "$(cat _build/dernier-deploiement-$FQDN)" = "$CIBLE" ]; then
  exit 0   # rien de neuf
fi
log "début : $AVANT → $CIBLE ($FQDN)"
git merge -q --ff-only "$REMOTE/$BRANCH"
"$PY" scripts/social_cards.py 2>&1 | tail -1 | tee -a _build/publier.log
"$PY" scripts/generate_site.py 2>&1 | tail -1 | tee -a _build/publier.log
"$PY" scripts/deployer_gandi.py "$FQDN" 2>&1 | tee -a _build/publier.log
git rev-parse HEAD > _build/dernier-deploiement-$FQDN
log "terminé : $(git rev-parse --short HEAD)"
