"""Exporte les textes français demandés aux gabarits et absents des dictionnaires (data/i18n/<lang>/ui*.yml).
Usage : python3 scripts/i18n_cles.py [lang]  → écrit _build/i18n/cles-<lang>.json"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import generate_site as g, i18n
lang = sys.argv[1] if len(sys.argv) > 1 else "en"
fiches = g.charger()
noms = {f["nom"] for f in fiches} | {f.get("titre", "") for f in fiches}
i18n.set_lang(lang, fiches)
i18n.MISS.clear()
g.DOSSIERS[:] = g.charger_dossiers({f["uid"] for f in fiches})
fiches = g.overlay(fiches)
g.index_html(fiches); g.cadre_html(fiches); g.comparer_html(fiches); g.pays_index_html(fiches)
g.dossiers_index_html(g.DOSSIERS)
for f in fiches[:60]:
    g.fiche_html(f)
g.page404()
fpu = {f["uid"]: f for f in fiches}
for nom, l in list(g.par_pays(fiches).items())[:3]:
    g.pays_html(nom, l, fpu)
for d in g.DOSSIERS:
    g.dossier_html(d, fpu)
for p in sorted(g.PAGES.glob("*.md")):
    g.md_page(p.stem, fiches)
def chaines(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from chaines(v)
    elif isinstance(o, (list, tuple)):
        for v in o: yield from chaines(v)
const = set()
for n in ("BASES", "COURT", "COURTS", "DEGRES", "DROITS", "EFFECT", "FAMILLES", "FORCE_TXT", "LBLS", "MECA", "MECA_REG", "NATURES", "NAV", "NIVEAUX", "REGIONS", "TYPES", "VALEURS", "VD"):
    const |= {x for x in chaines(getattr(g, n)) if len(x) > 1 and x not in ("contraignant", "déclaratif", "mention")}
const |= {nom for _, nom, _ in g.V.FAM} | {"Principale", "Changer de thème clair ou sombre", "Communautés reconnues — mises à jour", "Zoom de la carte", "Zoomer", "Dézoomer", "Vue du monde entier", "Les sites de ce régime", "Qui agit", "Application", "Territoire", "Base", "Aussi", "Reconnaissance", "Mise à jour", "État", "États", "Sources"}
cles = sorted(k for k in (i18n.VUS | const) if k not in noms and len(k) < 700 and k.strip())
out = Path(g.ROOT / "_build" / "i18n"); out.mkdir(parents=True, exist_ok=True)
manque = [k for k in cles if k not in i18n.UI]
(out / f"cles-{lang}.json").write_text(json.dumps(manque, ensure_ascii=False, indent=0), encoding="utf-8")
print(len(cles), "clés,", len(manque), "à traduire")
