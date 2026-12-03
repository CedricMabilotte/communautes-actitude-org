"""Retire des dictionnaires data/i18n/<lang>/ui.yml les clés qui sont des identifiants internes (jamais du texte affiché)."""
import re, sys, yaml
from pathlib import Path
GARDER = {"fiche", "fiches", "sur", "aucun", "gestion"}  # mots affichés (compteurs, degrés), pas des identifiants
R = Path(__file__).resolve().parent.parent
for lang in sys.argv[1:] or ["en", "es", "ru", "de"]:
    p = R / "data" / "i18n" / lang / "ui.yml"
    if not p.exists(): continue
    d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    gar = {k: v for k, v in d.items() if (not re.fullmatch(r"[a-z_]+", k) or k in GARDER) and not k.startswith("/")}
    p.write_text(yaml.safe_dump(gar, allow_unicode=True, width=10000, sort_keys=True), encoding="utf-8")
    print(lang, len(d), "→", len(gar), [k for k in d if k not in gar][:30])
