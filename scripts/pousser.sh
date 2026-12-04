#!/usr/bin/env bash
# Pousse une branche (défaut : main) vers GitHub (origin) puis vers Forgejo (forgejo), et contrôle le résultat.
# Usage : bash scripts/pousser.sh [branche] [-n]      (-n : essai à blanc, ne pousse rien)
# Forgejo : le jeton est lu au moment de l'appel dans ~/.claude/credentials/forgejo.env (FORGEJO_USER, FORGEJO_TOKEN),
# transmis par un en-tête HTTP pour cette seule commande ; il n'est écrit ni dans la configuration git, ni dans un fichier, ni affiché.
set -uo pipefail
cd "$(dirname "$0")/.."
BR=main; NOP=""
for a in "$@"; do case "$a" in -n) NOP="--dry-run" ;; *) BR="$a" ;; esac; done
ENVF="${FORGEJO_ENV:-$HOME/.claude/credentials/forgejo.env}"
export GIT_TERMINAL_PROMPT=0
LOC=$(git rev-parse "$BR") || exit 2
rc=0
echo "== GitHub (origin) =="
git push $NOP origin "$BR" 2>&1 | tail -3 || true
[ "${PIPESTATUS[0]}" = 0 ] || { echo "ÉCHEC : poussée vers GitHub"; rc=1; }
echo "== Forgejo (forgejo) =="
if [ ! -r "$ENVF" ]; then echo "ÉCHEC : $ENVF introuvable ; Forgejo non mis à jour"; exit 1; fi
set -a; . "$ENVF"; set +a
AUTH="Authorization: Basic $(printf '%s:%s' "$FORGEJO_USER" "$FORGEJO_TOKEN" | base64 -w0)"
git -c http.extraheader="$AUTH" push $NOP forgejo "$BR" 2>&1 | sed "s/$FORGEJO_TOKEN/***/g" | tail -3
[ "${PIPESTATUS[0]}" = 0 ] || { echo "ÉCHEC : poussée vers Forgejo"; rc=1; }
if [ -z "$NOP" ]; then
  echo "== Contrôle =="
  G=$(git ls-remote origin "refs/heads/$BR" | cut -c1-7)
  F=$(git -c http.extraheader="$AUTH" ls-remote forgejo "refs/heads/$BR" 2>/dev/null | cut -c1-7)
  echo "local ${LOC:0:7} | GitHub ${G:-?} | Forgejo ${F:-?}"
  [ "$G" = "${LOC:0:7}" ] && [ "$F" = "${LOC:0:7}" ] || { echo "ÉCART : les dépôts ne sont pas alignés"; rc=1; }
fi
exit $rc
