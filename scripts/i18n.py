"""Traduction du site. Le français est la langue de référence : les clés des dictionnaires sont les textes français.
Un texte sans traduction reste en français (repli), jamais une valeur inventée."""
import hashlib, re
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
LANGS = ["fr", "en", "es", "ru", "de"]
NOMS = {"fr": "Français", "en": "English", "es": "Español", "ru": "Русский", "de": "Deutsch"}
LOCALE = {"fr": "fr_FR", "en": "en_GB", "es": "es_ES", "ru": "ru_RU", "de": "de_DE"}
cur = "fr"
UI = {}
RESUMES = {}
NOMS_FICHES = {}
VUS = set()      # textes demandés par les gabarits (pour préparer les dictionnaires)
MISS = set()
OBSOLETES = {}   # langue → nombre de traductions écartées parce que le français a changé
def sha(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]
def prefix(lang=None):
    l = lang or cur
    return "" if l == "fr" else "/" + l
def charger_ui(lang):
    d = {}
    for p in sorted((ROOT / "data" / "i18n" / lang).glob("ui*.yml")):
        d.update(yaml.safe_load(p.read_text(encoding="utf-8")) or {})
    return d
def charger_resumes(lang, fiches):
    """uid → résumé traduit, si la traduction correspond encore au texte français courant (empreinte du verrou)."""
    out, bad = {}, 0
    base = ROOT / "data" / "i18n" / lang
    lock = {}
    lp = base / "resumes.lock.yml"
    if lp.exists():
        lock = yaml.safe_load(lp.read_text(encoding="utf-8")) or {}
    for p in sorted((base / "resumes").glob("*.yml")) if (base / "resumes").exists() else []:
        for uid, txt in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).items():
            out[uid] = txt
    cur_fr = {f["uid"]: f["resume"] for f in fiches}
    for uid in list(out):
        if uid not in cur_fr or (lock.get(uid) and lock[uid] != sha(cur_fr[uid])):
            del out[uid]; bad += 1
    OBSOLETES[lang] = bad
    return out
def charger_noms(lang):
    d = {}
    base = ROOT / "data" / "i18n" / lang / "noms"
    for p in sorted(base.glob("*.yml")) if base.exists() else []:
        d.update(yaml.safe_load(p.read_text(encoding="utf-8")) or {})
    return d
def set_lang(lang, fiches=None):
    global cur, UI, RESUMES, NOMS_FICHES
    cur = lang
    UI = {} if lang == "fr" else charger_ui(lang)
    NOMS_FICHES = {} if lang == "fr" else charger_noms(lang)
    RESUMES = {} if lang == "fr" or fiches is None else charger_resumes(lang, fiches)
def tr(s):
    if cur == "fr":
        return s
    if s not in UI and s.strip():
        MISS.add(s)
    return UI.get(s, s)
