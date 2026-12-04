#!/usr/bin/env python3
"""Génère peuples.actitude.org depuis data/communautes/*.yml vers site/.

Seule dépendance : pyyaml. Les garde-fous font échouer la génération.
"""
import csv, datetime as dt, html, io, json, math, os, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import quote
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
import visuel as V
import i18n
from i18n import tr

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ["ATLAS_DATA"]) if os.environ.get("ATLAS_DATA") else ROOT / "data" / "communautes"
PAGES = ROOT / "pages"
ASSETS = ROOT / "assets"
OUT = ROOT / "site"
BASE = "https://peuples.actitude.org"
REPO = "https://github.com/CedricMabilotte/communautes-actitude-org"
CONTACT = "contact@actitude.org"
LICENCE_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.fr"
TODAY = dt.date.today().isoformat()

# ---------------------------------------------------------------- référentiels
DROITS = [
    ("autogouvernement", "Institutions propres", "Une assemblée ou un gouvernement propre, reconnu par l'État."),
    ("pouvoir_normatif", "Faire ses propres règles", "Des normes obligatoires : lois de pays, droit coutumier reconnu."),
    ("justice_propre", "Justice propre", "Une juridiction propre ou la reconnaissance de la justice coutumière."),
    ("terres", "Terres et territoire", "Propriété ou maîtrise collective des terres."),
    ("ressources", "Ressources naturelles", "Contrôle ou partage du sous-sol, de l'eau, des forêts, de la pêche."),
    ("consentement", "Consultation, consentement", "Obligation de consulter, ou d'obtenir l'accord, avant un projet."),
    ("langue", "Langue officielle", "La langue est officielle ou co-officielle."),
    ("education", "Éducation", "Un enseignement propre, ou maîtrisé par la communauté."),
    ("fiscalite", "Impôt et budget", "Un pouvoir fiscal ou un budget propre garanti."),
    ("representation", "Sièges garantis", "Une représentation garantie dans les institutions de l'État."),
    ("statut_personnel", "Statut ou citoyenneté propre", "Citoyenneté locale, droit de domicile, statut civil coutumier."),
    ("autodetermination_externe", "Choisir son statut", "Un référendum d'indépendance ou un droit de sécession prévu par un texte."),
]
if V.CONSULT:
    DROITS.insert([d[0] for d in DROITS].index("consentement"),
                  ("consultation", "Être consulté", "Une obligation de consulter la communauté avant une mesure ou un projet qui la touche."))
    DROITS[[d[0] for d in DROITS].index("consentement")] = ("consentement", "Donner son accord", "Un accord libre, préalable et éclairé exigé avant la mesure ou le projet.")
DKEYS = [d[0] for d in DROITS]
VALEURS = {
    "reconnu": "Inscrit dans un texte",
    "partiel": "Partiel",
    "conteste": "Remis en cause",
    "non_etabli": "Aucune source trouvée",
    "non_applicable": "Sans objet",
}
VRANK = {"reconnu": 4, "partiel": 3, "conteste": 2, "non_etabli": 1, "non_applicable": 0}
EFFECT = {"effective": "Appliqué", "partielle": "Appliqué en partie", "contestee": "Contesté dans les faits", "non_etablie": "Inconnue"}
TYPES = {
    "peuple_autochtone": "Peuple autochtone",
    "peuple_tribal": "Peuple tribal",
    "minorite_nationale": "Minorité nationale, ethnique ou linguistique",
    "communaute_afrodescendante": "Communauté afrodescendante",
    "peuple_territoire_non_autonome": "Territoire non autonome",
    "peuple_libre_association": "État en libre association",
    "collectivite_insulaire_ou_regionale": "Région autonome à statut international",
    "communaute_locale": "Communauté locale ou villageoise",
    "collectivite_autonome": "Collectivité autonome",
}
REGIONS = {"afrique": "Afrique", "ameriques": "Amériques", "asie": "Asie", "europe": "Europe", "oceanie": "Océanie"}
BASES = {"territoriale": "Territoriale", "personnelle": "Personnelle (sans territoire)", "mixte": "Mixte"}
DEGRES = [
    (0, "Aucun droit établi", "Aucune source n'établit un droit de la grille."),
    (1, "Participation", "Consultation, langue, éducation, sièges ou statut : la communauté participe, sans institution propre ni terres."),
    (2, "Gestion propre", "Des institutions propres ou des terres collectives, sans pouvoir normatif ni justice propre."),
    (3, "Autogouvernement", "Des institutions propres qui font des règles ou rendent la justice, au moins en partie."),
    (4, "Autonomie législative", "Des institutions propres qui légifèrent pleinement dans leurs domaines."),
    (5, "Autodétermination ouverte", "Un texte prévoit que la population choisisse son statut, jusqu'à l'indépendance."),
]
COURT = ["aucun", "particip.", "gestion", "autogouv.", "législatif", "autodéterm."]
MECA = {
    "liste_tna": ("Liste des territoires non autonomes", "contraignant"),
    "dnudpa": ("Déclaration sur les droits des peuples autochtones", "déclaratif"),
    "oit_169": ("Convention 169 de l'OIT", "contraignant"),
    "rapporteur_special": ("Rapporteur spécial", "mention"),
    "organe_traite": ("Organe de traité", "mention"),
    "instance_permanente": ("Instance permanente / MEDPA", "mention"),
    "forum_minorites": ("Forum sur les minorités", "déclaratif"),
    "accord_sous_egide": ("Accord sous égide ONU ou SDN", "contraignant"),
    "mission_onu": ("Mission des Nations unies", "contraignant"),
    "cdb_8j": ("Convention sur la diversité biologique, art. 8 j", "déclaratif"),
    "registre_apac": ("Registre mondial des aires gérées par des communautés (PNUE-WCMC)", "mention"),
    "undrop": ("Déclaration sur les droits des paysans", "déclaratif"),
}
FORCE_TXT = {"contraignant": "Engagement contraignant", "déclaratif": "Texte déclaratif", "mention": "Mention par un organe"}
NATURES = {"constitution": "Constitution", "loi_organique": "Loi organique", "statut_autonomie": "Statut d'autonomie", "loi": "Loi ou décret",
           "traite": "Traité", "accord_revendication": "Accord de revendication", "accord_paix": "Accord de paix",
           "jurisprudence": "Jurisprudence", "coutume_reconnue": "Coutume reconnue"}
PUBLIC_KEYS = ["uid", "nom", "endonyme", "territoire", "etats", "region", "coord", "type", "types_secondaires", "base", "population", "lieux", "villages", "surface_km2", "reconnaissance_regionale",
               "resume", "reconnaissance_onu", "base_nationale", "droits", "effectivite", "chronologie", "fiabilite", "sources"]

NNBSP = "\u202f"

NBSP = "\u00a0"
def typo(t):
    t = re.sub(r"[ \u00a0]([:;?!»])", NNBSP + r"\1", t)
    t = re.sub(r"«[ \u00a0]", "«" + NNBSP, t)
    # espaces insécables : milliers, pourcentages, unités, n°, art., §
    t = re.sub(r"(?<![\d.,])(\d{1,3}) (\d{3})(?!\d)", r"\1" + NNBSP + r"\2", t)
    t = re.sub(r"(\d) (%|km²|km2|ha|km|hab\.|m²)(?![\w])", r"\1" + NBSP + r"\2", t)
    t = re.sub(r"(?<!\w)(n°|nos?|art\.|arts\.|§§?) (?=\d)", lambda m: m.group(1) + NBSP, t)
    return t

def e(s):
    x = tr(str(s if s is not None else ""))
    return html.escape(typo(x) if i18n.cur == "fr" else x, quote=True)
def t(s, **kw):
    """Texte de gabarit : traduit s'il existe, sinon français. Les {champs} sont remplis par format."""
    i18n.VUS.add(s)
    x = tr(s)
    if i18n.cur == "fr":
        x = typo(x)
    return x.format(**kw) if kw else x

def fail(msg):
    print("ÉCHEC :", msg, file=sys.stderr)
    sys.exit(1)

# ---------------------------------------------------------------- données
def ge_p(v):
    return v in ("reconnu", "partiel")

def degre(d):
    v = {k: d["droits"][k]["valeur"] for k in DKEYS}
    if ge_p(v["autodetermination_externe"]):
        return 5
    if v["autogouvernement"] == "reconnu" and v["pouvoir_normatif"] == "reconnu":
        return 4
    if ge_p(v["autogouvernement"]) and (ge_p(v["pouvoir_normatif"]) or ge_p(v["justice_propre"])):
        return 3
    if ge_p(v["autogouvernement"]) or ge_p(v["terres"]):
        return 2
    if any(ge_p(x) for x in v.values()):
        return 1
    return 0

MECA_REG = {
    "commission_africaine": "Commission africaine des droits de l'homme et des peuples",
    "cour_africaine": "Cour africaine des droits de l'homme et des peuples",
    "cour_interamericaine": "Cour interaméricaine des droits de l'homme",
    "commission_interamericaine": "Commission interaméricaine des droits de l'homme",
    "conseil_europe_fcnm": "Convention-cadre pour la protection des minorités nationales",
    "charte_langues_regionales": "Charte européenne des langues régionales ou minoritaires",
    "union_europeenne": "Union européenne",
}
NIVEAUX = {"onu": "Nations unies", "regional": "Système régional", "national": "État seulement"}

def niveau(d):
    if d.get("reconnaissance_onu"):
        return "onu"
    if d.get("reconnaissance_regionale"):
        return "regional"
    return "national"

def force(d):
    order = ["contraignant", "déclaratif", "mention"]
    fs = [MECA[r["mecanisme"]][1] for r in d.get("reconnaissance_onu", []) if r.get("mecanisme") in MECA]
    for o in order:
        if o in fs:
            return o
    return None

def date_maj(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path)], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
        if out:
            return out
    except Exception:
        pass
    return dt.date.fromtimestamp(path.stat().st_mtime).isoformat()

def valider(p):
    """Contrôle une fiche seule ; renvoie (uid, données brutes)."""
    d = yaml.safe_load(p.read_text(encoding="utf-8"))
    if not isinstance(d, dict):
        fail(f"{p.name} : YAML vide ou invalide")
    uid = d.get("uid")
    if uid != p.stem:
        fail(f"{p.name} : uid « {uid} » différent du nom de fichier")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", uid or ""):
        fail(f"{p.name} : uid non ASCII ou mal formé")
    return uid, d

def charger():
    fiches, uids = [], set()
    for p in sorted(DATA.glob("*.yml")):
        uid, d = valider(p)
        if uid in uids:
            fail(f"uid en double : {uid}")
        uids.add(uid)
        for k in ["nom", "etats", "region", "coord", "type", "resume", "droits", "effectivite", "sources"]:
            if not d.get(k):
                fail(f"{uid} : champ {k} manquant")
        if d["type"] not in TYPES: fail(f"{uid} : type inconnu {d['type']}")
        if d["region"] not in REGIONS: fail(f"{uid} : région inconnue")
        if d.get("base", "territoriale") not in BASES: fail(f"{uid} : base inconnue")
        for k in DKEYS:
            r = d["droits"].get(k)
            if not r or r.get("valeur") not in VALEURS:
                fail(f"{uid} : droit {k} absent ou valeur invalide")
            if r["valeur"] in ("reconnu", "partiel", "conteste") and not (r.get("note") and any(str(u).startswith("http") for u in lst(r.get("source")))):
                fail(f"{uid} : droit {k} = {r['valeur']} sans note ni source")
        if d["effectivite"].get("valeur") not in EFFECT: fail(f"{uid} : effectivité invalide")
        for r in d.get("reconnaissance_onu", []):
            if r.get("mecanisme") not in MECA: fail(f"{uid} : mécanisme ONU inconnu {r.get('mecanisme')}")
        for s in d["sources"]:
            if not str(s.get("url", "")).startswith("http"): fail(f"{uid} : source sans URL")
        pub = {k: d.get(k) for k in PUBLIC_KEYS}       # liste blanche (biblio L63)
        pub.setdefault("base", "territoriale")
        if pub["base"] is None: pub["base"] = "territoriale"
        pub["degre"] = degre(d)
        pub["force_onu"] = force(d)
        pub["niveau_reconnaissance"] = niveau(d)
        for r in d.get("reconnaissance_regionale") or []:
            if r.get("mecanisme") not in MECA_REG:
                fail(f"{uid} : mécanisme régional inconnu {r.get('mecanisme')}")
        pub["date_maj"] = date_maj(p)
        agrege = d["type"] in ("communaute_locale", "collectivite_autonome") or (ROOT / "data" / "tables" / f"{uid}.csv").exists()
        endo = d.get("endonyme") or ""
        latin = all(ord(ch) < 0x250 or ch in "ʻʼ’ʹ" or 0x1E00 <= ord(ch) <= 0x1EFF for ch in endo)
        pub["titre"] = d["nom"] if (agrege or not latin) else (endo or d["nom"])
        fiches.append(pub)
    if not fiches:
        fail("aucune fiche")
    import unicodedata
    fiches.sort(key=lambda f: unicodedata.normalize("NFD", f["titre"]).encode("ascii", "ignore").decode().lower())
    return fiches

# ---------------------------------------------------------------- carte
MAP = json.loads((ASSETS / "map.json").read_text())

def project(lat, lon):
    A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
    M = math.sqrt(3) / 2
    lam, phi = math.radians(lon), math.radians(lat)
    l = math.asin(M * math.sin(phi)); l2 = l * l; l6 = l2 ** 3
    x = lam * math.cos(l) / (M * (A1 + 3 * A2 * l2 + l6 * (7 * A3 + 9 * A4 * l2)))
    y = l * (A1 + A2 * l2 + l6 * (A3 + A4 * l2))
    k = MAP["scale"]; tx, ty = MAP["translate"]
    return tx + k * x, ty - k * y

def land_svg_file():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {MAP["W"]} {MAP["H"]}">'
            f'<path d="{MAP["sphere"]}" fill="none" stroke="#D3D6D0" stroke-width="1"/>'
            f'<path d="{MAP["land"]}" fill="#C4C8C1" fill-opacity=".6"/></svg>')

# ---------------------------------------------------------------- gabarits
LBLS = {k: l for k, l, _ in DROITS}
COURTS = {"autogouvernement": "Institutions", "pouvoir_normatif": "Règles", "justice_propre": "Justice", "terres": "Terres",
          "ressources": "Ressources", "consultation": "Consultation", "consentement": "Consentement", "langue": "Langue", "education": "Éducation",
          "fiscalite": "Impôt", "representation": "Sièges", "statut_personnel": "Statut", "autodetermination_externe": "Choisir son statut"}

def vals_of(d):
    return {k: d["droits"][k]["valeur"] for k in DKEYS}

def fp_js():
    """Gabarits des empreintes, dessinées dans le navigateur (listes longues : une page légère)."""
    pic = {f"{k}|{v}": V.pic(k, v, 999).replace('width="999" height="999"', 'width="{S}" height="{S}"') for k in DKEYS for v in VALEURS}
    seg = {f"{i}|{v}": V.seg(v, 50, 50, 20, 48, i, sw=2.2) for i, k in enumerate(DKEYS) for v in VALEURS}
    data = {"k": DKEYS, "pic": pic, "seg": seg, "lbl": {k: tr(v) for k, v in LBLS.items()}, "val": {k: tr(v) for k, v in VALEURS.items()}, "fam": [ks for _, _, ks in V.FAM]}
    return ("var FPT=" + json.dumps(data, ensure_ascii=False) + ";\n" + r"""
function fpVals(s){var o={};(s||"").split(" ").forEach(function(x){var i=x.indexOf(":");if(i>0)o[x.slice(0,i)]=x.slice(i+1)});return o}
function fpPic(k,v,S,title){var t=FPT.pic[k+"|"+v]||"";t=t.split("{S}").join(S);
  if(title){var lab=(FPT.lbl[k]+" : "+FPT.val[v]).replace(/&/g,"&amp;").replace(/</g,"&lt;");t=t.replace('aria-hidden="true">','aria-hidden="true"><title>'+lab+'</title>')}return t}
function fpMatrix(o,S){return '<span class="mx" style="--s:'+S+'px">'+FPT.fam.map(function(ks){return '<span class="mc">'+ks.map(function(k){return fpPic(k,o[k],S,1)}).join("")+'</span>'}).join("")+'</span>'}
function fpDial(o,S){return '<svg class="dial" viewBox="0 0 100 100" width="'+S+'" height="'+S+'" aria-hidden="true"><circle cx="50" cy="50" r="15" fill="none" class="dfaint" stroke-width="1"/>'+FPT.k.map(function(k,i){return FPT.seg[i+"|"+o[k]]}).join("")+'</svg>'}
document.addEventListener("DOMContentLoaded",function(){[].forEach.call(document.querySelectorAll("[data-fpall] [data-fp]"),fpFill)});
function fpFill(el){if(el.dataset.done)return;var o=fpVals(el.dataset.d||(el.closest("[data-d]")||{dataset:{}}).dataset.d);
  el.innerHTML='<span class="only-light">'+fpMatrix(o,15)+'</span><span class="only-dark">'+fpDial(o,40)+'</span>';el.dataset.done=1}
""")

def fp(d, lg=False):
    v = vals_of(d)
    n = list(v.values()).count("reconnu"); p = list(v.values()).count("partiel")
    labels = {k: f"{tr(LBLS[k])} : {tr(VALEURS[v[k]])}" for k in DKEYS}
    aria = t("Empreinte des 13 droits : {n} inscrits dans un texte, {p} partiels", n=n, p=p)
    if lg:
        return (f'<div class="bigfp" role="img" aria-label="{aria}"><span class="only-light">{V.matrix(v, labels, 40)}</span>'
                f'<span class="only-dark">{V.fiche_dial(v, courts())}</span></div>')
    return f'<span class="fp" data-fp role="img" aria-label="{aria}"></span>'

def legende_etats():
    ex = [("reconnu", "Inscrit dans un texte"), ("partiel", "Partiel"), ("conteste", "Remis en cause"), ("non_etabli", "Aucune source trouvée")]
    li = "".join(f'<span>{V.pic("terres", v, 16)}{e(t)}</span>' for v, t in ex)
    return f'<div class="keyv" aria-hidden="true">{li}</div>'

def dg(n, label=True):
    chip = f'<span class="dg dg-{n}" aria-hidden="true">{n}</span>'
    return f'<span class="pill">{chip}{e(DEGRES[n][1]) if label else ""}<span class="visually-hidden">{t("Degré")} {n}</span></span>'

NAV = [("/", "Atlas"), ("/pays/", "États"), ("/dossiers/", "Dossiers"), ("/comparer/", "Comparer"), ("/cadre/", "Le cadre"), ("/methode/", "Méthode"), ("/a-propos/", "À propos")]

def page(path, title, desc, body, *, og_img="/assets/cards/_accueil.jpg", og_type="website", jsonld=None, extra_head="", scripts=()):
    canon = BASE + i18n.prefix() + path
    title, desc = tr(title), tr(desc)
    L = i18n.cur
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{i18n.prefix(l)}{path}">' for l in i18n.LANGS) + f'<link rel="alternate" hreflang="x-default" href="{BASE}{path}">'
    CODES = {"fr": "FR", "en": "EN", "es": "ES", "ru": "RU", "de": "DE"}
    swl = "".join(f'<li><a lang="{l}" hreflang="{l}" href="{BASE}{i18n.prefix(l)}{path}"{" aria-current=true" if l == L else ""}>{i18n.NOMS[l]}<small aria-hidden="true">{CODES[l]}</small></a></li>' for l in i18n.LANGS)
    GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.9 5.6 3.9 9s-1.3 6.4-3.9 9c-2.6-2.6-3.9-5.6-3.9-9s1.3-6.4 3.9-9z"/></svg>'
    CHEV = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
    HALF = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path class="fill" d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor" stroke="none"/></svg>'
    BARS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
    switcher = (f'<div class="tools"><button class="navtog" type="button" data-nav-toggle aria-expanded="false" aria-controls="nav-principal" aria-label="{e("Menu")}">{BARS}</button>'
                f'<details class="lang"><summary aria-label="{CODES[L]} — {e("Langue")}, {i18n.NOMS[L]}">{GLOBE}<span class="code">{CODES[L]}</span>{CHEV}</summary><ul>{swl}</ul></details>'
                f'<button class="theme" type="button" data-theme-toggle aria-label="{e("Changer de thème clair ou sombre")}" title="{e("Clair / sombre")}">{HALF}</button></div>')
    trad_note = ""  # bandeau « le français fait foi » retiré le 2026-12-03 (décision de Cedric)
    i18n_js = "" if L == "fr" else '<script>window.I18N=' + json.dumps({"fiche": t("fiche"), "fiches": t("fiches"), "sur": t("sur"), "plus": t("Afficher {n} de plus ({r} restantes)"), "deg": t("degré"), "copie": t("Lien copié"), "copier": t("Copier le lien :"), "lang": L}, ensure_ascii=False) + '</script>'
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == path else ""}>{e(t)}</a>' for h, t in NAV)
    full_title = title if path == "/" else f"{title} — {t('Communautés reconnues')}"
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    js = "".join(f'<script src="{s.replace("/assets/fp.js", "/assets/fp-" + i18n.cur + ".js") if i18n.cur != "fr" else s}" defer></script>' for s in scripts)
    return f"""<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="author" content="Cedric Mabilotte">
<meta name="copyright" content="Cedric Mabilotte">
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0D1321" media="(prefers-color-scheme: dark)">
<meta property="og:site_name" content="Communautés reconnues">
<meta property="og:locale" content="{i18n.LOCALE[L]}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}{og_img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
{alts}{i18n_js}
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/atom+xml" title="{e("Communautés reconnues — mises à jour")}" href="/flux.xml">
<link rel="preload" href="/assets/fonts/jost-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(_){{}}</script>
{extra_head}{ld}
</head>
<body>
{V.sprite()}
<a class="skip" href="#contenu">{t("Aller au contenu")}</a>
<header class="top"><div class="wrap">
<a class="brand" href="/"><span class="mark" aria-hidden="true">{"<i></i>" * 12}</span><span>{t("Communautés reconnues")}<small>{t("Atlas des autonomies")}</small></span></a>
<nav class="nav" id="nav-principal" aria-label="{e("Principale")}">{nav}</nav>
{switcher}
</div></header>
<main id="contenu" tabindex="-1">
{trad_note}{body}
</main>
<footer><div class="wrap">
<div class="h-card"><p><strong>{t("Communautés reconnues")}</strong> — {t("un atlas des droits d'autonomie inscrits dans le droit des États, pour les peuples et communautés reconnus dans le système des Nations unies.")}</p>
<p>{t("Créé par")} <a class="p-name u-url" rel="me" href="{BASE}/">Cedric Mabilotte</a>. {t("Contenus sous licence")} <a rel="license" href="{LICENCE_URL}">CC BY-NC-SA 4.0</a>.</p></div>
<ul><li><a href="/droit-de-reponse/">{t("Droit de réponse")}</a></li><li><a href="/ce-que-le-cadre-ne-dit-pas/">{t("Ce que le cadre ne dit pas")}</a></li><li><a href="/donnees/">{t("Données ouvertes")}</a></li><li><a href="/flux.xml">{t("Flux des mises à jour")}</a></li></ul>
<ul><li><a href="{REPO}">{t("Code source")}</a></li><li><a href="/mentions-legales/">{t("Mentions légales")}</a></li><li><a href="mailto:{CONTACT}">{CONTACT}</a></li></ul>
</div></footer>
<a href="#" class="totop" data-totop aria-label="{t("Haut de page")}" title="{t("Haut de page")}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7"/></svg></a>
<script src="/assets/theme.js" defer></script>{js}
</body></html>"""

def etl(l):
    return ", ".join(tr(x) for x in l)


def courts():
    return {k: tr(v) for k, v in COURTS.items()}
def localize(h):
    p = i18n.prefix()
    if not p:
        return h
    return re.sub(r'(href)="/(?!assets/|donnees/|flux\.xml|sitemap\.xml|robots\.txt|(?:en|es|ru|de)/)([^"]*)"', lambda m: f'href="{p}/{m.group(2)}"', h)
def overlay(fiches):
    if i18n.cur == "fr":
        return fiches
    out = []
    for f in fiches:
        g = dict(f)
        if i18n.RESUMES.get(f["uid"]):
            g["resume"] = i18n.RESUMES[f["uid"]]
        for k, v in (i18n.NOMS_FICHES.get(f["uid"]) or {}).items():
            if v:
                g[k] = v
        out.append(g)
    return out
def facts_row(dt_, dd):
    return f"<dt>{e(dt_)}</dt><dd>{dd}</dd>" if dd else ""

def fmt_pop(p):
    if not p or not p.get("valeur"):
        return ""
    v = f'{int(p["valeur"]):,}'.replace(",", " ")
    y = f' ({p["annee"]})' if p.get("annee") else ""
    return f"{v}{y}"

def fmt_num(x):
    if x is None:
        return ""
    if isinstance(x, float) and not x.is_integer():
        return f"{x:,.1f}".replace(",", "\u202f").replace(".", ",")
    return f"{int(x):,}".replace(",", "\u202f")

def chiffres_html(d):
    items = []
    for key, label, unit in (("population", "personnes", None), ("lieux", None, "unite"), ("villages", "villages", None), ("surface_km2", "km²", None)):
        c = d.get(key) or {}
        if c.get("valeur") is None:
            items.append(f'<div class="ch ch-na"><b>—</b><span>{e(dict(population="population", lieux="lieux", villages="villages", surface_km2="surface")[key])}{t(" : aucune source trouvée")}</span></div>')
            continue
        lab = c.get("unite") if unit else label
        per = c.get("perimetre") or ""
        yr = f" · {c['annee']}" if c.get("annee") else ""
        src = (" · " + " · ".join(link(u, "source") for u in lst(c.get("source")))) if c.get("source") else ""
        items.append(f'<div class="ch"><b>{fmt_num(c["valeur"])}</b><span>{e(lab)}{yr}{src}</span>{("<small>" + e(per) + "</small>") if per else ""}</div>')
    return '<div class="chiffres">' + "".join(items) + "</div>"

def lst(s):
    """Un champ `source` peut être une URL ou une liste d'URL."""
    return [] if not s else (list(s) if isinstance(s, (list, tuple)) else [s])

def dom_links(s, sep=" · "):
    return sep.join(link(u, domain(u)) for u in lst(s))

def link(url, text):
    return f'<a href="{e(url)}" rel="noopener">{e(text)}</a>'

def domain(url):
    m = re.match(r"https?://(?:www\.)?([^/]+)", url or "")
    return m.group(1) if m else ""

DOSSIERS = []
CAS_PAR_UID = {}

def charger_dossiers(uids):
    out = []
    for p in sorted((ROOT / "data" / "dossiers").glob("*.yml")):
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        if d.get("slug") != p.stem:
            fail(f"dossier {p.name} : slug différent du nom de fichier")
        cles = {m["cle"] for m in d.get("mecanismes") or []}
        ids = set()
        for c in d.get("cas") or []:
            if c.get("mecanisme") not in cles:
                fail(f"dossier {p.stem} / {c.get('id')} : mécanisme {c.get('mecanisme')} non déclaré")
            if c.get("atlas_uid") and c["atlas_uid"] not in uids:
                fail(f"dossier {p.stem} / {c.get('id')} : atlas_uid {c['atlas_uid']} inconnu")
            if c.get("id") in ids:
                fail(f"dossier {p.stem} : id de cas en double {c.get('id')}")
            ids.add(c.get("id"))
            if c.get("atlas_uid"):
                CAS_PAR_UID.setdefault(c["atlas_uid"], []).append((d, c))
        out.append(d)
    ORDRE = ["entites-naturelles", "habiter-sans-posseder", "inde-gerer-son-territoire", "forets-aux-communautes", "mer-et-rivieres-coutumieres", "communaux-d-europe", "le-droit-de-partir"]
    out.sort(key=lambda d: ORDRE.index(d["slug"]) if d["slug"] in ORDRE else len(ORDRE))
    return out

def dossiers_liens(d):
    cas = CAS_PAR_UID.get(d["uid"])
    if not cas:
        return ""
    li = "".join(f'<li><a href="/dossiers/{dos["slug"]}/#{c["id"]}"><strong>{e(c.get("entite") or c.get("communaute"))}</strong></a> — <span class="muted">{e(dos["titre"])}</span></li>' for dos, c in cas)
    return f'<h2 id="dossiers">Dans les dossiers thématiques</h2><ul class="un">{li}</ul>'

def paras(txt):
    return "".join(f"<p>{e(x.strip())}</p>" for x in re.split(r"\n\s*\n", str(txt or "")) if x.strip())

def dossiers_index_html(dossiers):
    cards = []
    for i, d in enumerate(dossiers, 1):
        meca = " · ".join(e(m["libelle"]) for m in d.get("mecanismes") or [])
        cards.append(f'<li class="dcard"><span class="dnum mono">D{i}</span><div><h2 class="dt"><a href="/dossiers/{d["slug"]}/">{e(d["titre"])}</a></h2>'
                     f'<p>{e(d.get("chapeau", ""))}</p><p class="meta sans">{t("{n} cas", n=len(d.get("cas") or []))} · {meca}</p></div></li>')
    body = f"""<div class="wrap"><header style="padding:44px 0 8px"><p class="kicker">{t("Dossiers thématiques")}</p><h1>{t("Des questions précises, communauté par communauté")}</h1>
<p class="lede prose">{t("Chaque dossier suit une question à travers les communautés de l'atlas et au-delà : les notions qu'elles emploient, les textes qui les fondent, ce qui s'applique réellement.")}</p></header>
<ol class="dlist">{''.join(cards)}</ol></div>"""
    return page("/dossiers/", t("Dossiers thématiques"), t("Études thématiques : une question suivie à travers les communautés de l'atlas, avec les textes, les institutions et ce qui s'applique réellement."), body)

def lire_table(fichier):
    txt = (ROOT / "data" / "tables" / fichier).read_text(encoding="utf-8-sig")
    rows = []
    for r in csv.DictReader(io.StringIO(txt)):
        r = {(k or "").strip(): (" ".join(v) if isinstance(v, list) else (v or "")).strip() for k, v in r.items()}
        rows.append({"nom": r.get("nom", ""), "sub": r.get("subdivision") or r.get("etat") or "", "district": r.get("district", ""),
                     "km2": r.get("surface_km2", ""), "annee": r.get("annee") or r.get("annee_notification") or "", "src": r.get("source_url", "")})
    return [r for r in rows if r["nom"]]

def num(x):
    try:
        return float(str(x).replace(",", "."))
    except ValueError:
        return None

def tableau_html(t, ancre="tableau"):
    rows = lire_table(t["fichier"])
    tot = len(rows)
    par = {}
    for r in rows:
        x = par.setdefault(r["sub"] or "—", [0, 0.0, 0])
        x[0] += 1
        if num(r["km2"]) is not None:
            x[1] += num(r["km2"]); x[2] += 1
    resume = ""
    if len(par) > 1 and tot >= 12:
        lignes = "".join(f'<tr><td>{e(k)}</td><td class="mono num">{n}</td><td class="mono num">{fmt_num(round(sf)) if sf >= 1 else (str(round(sf, 2)).replace(".", ",") if sf else "—")}{(" <small>(" + str(nsf) + " renseignées)</small>") if nsf and nsf < n else ""}</td></tr>'
                         for k, (n, sf, nsf) in sorted(par.items(), key=lambda kv: -kv[1][0]))
        resume = f'<div class="cmpwrap"><table class="plain"><thead><tr><th>Subdivision</th><th>Sites</th><th>Surface (km²)</th></tr></thead><tbody>{lignes}<tr><td><strong>Total</strong></td><td class="mono num"><strong>{tot}</strong></td><td></td></tr></tbody></table></div>'
    dcol = any(r["district"] for r in rows)
    MAXL = 400
    trop = tot > MAXL
    rows_aff = rows[:MAXL]
    full = "".join(f'<tr><td>{e(r["nom"])}</td><td>{e(r["sub"])}</td>{("<td>" + e(r["district"]) + "</td>") if dcol else ""}<td class="mono num">{e(r["km2"] or "—")}</td>'
                   f'<td class="mono">{e(r["annee"])}</td><td>{link(r["src"], "source") if r["src"].startswith("http") else ""}</td></tr>' for r in rows_aff)
    tabfull = f'<div class="cmpwrap"><table class="plain"><thead><tr><th>Site</th><th>Subdivision</th>{"<th>District</th>" if dcol else ""}<th>km²</th><th>Année</th><th>Source</th></tr></thead><tbody>{full}</tbody></table></div>'
    if trop:
        corps = resume + f'<details class="tabfull"><summary class="sans">Voir les {MAXL} premiers sites sur {fmt_num(tot)}</summary>{tabfull}<p class="muted sans">La liste complète des {fmt_num(tot)} sites est dans le fichier CSV ci-dessous.</p></details>'
    else:
        corps = (resume + f'<details class="tabfull"><summary class="sans">Voir les {tot} sites</summary>{tabfull}</details>') if (resume or tot > 25) else tabfull
    note = f'<p class="prose muted">{e(t["note"])}</p>' if t.get("note") else ""
    return f"""<h2 id="{ancre}">{e(t["titre"])} <span class="muted mono">({fmt_num(tot)})</span></h2>{note}{corps}
<p class="sans"><a href="/donnees/{e(t["fichier"])}" download>Télécharger le tableau (CSV)</a></p>"""

def dossier_html(d, fiches_par_uid):
    mecas = d.get("mecanismes") or []
    cas = d.get("cas") or []
    counts = {m["cle"]: sum(1 for c in cas if c["mecanisme"] == m["cle"]) for m in mecas}
    legend = "".join(f'<li><a href="#m-{m["cle"]}"><b class="mono">{counts[m["cle"]]}</b> {e(m["libelle"])}</a><p>{e(m.get("definition", ""))}</p></li>' for m in mecas)
    idx = "".join(
        f'<tr><td><a href="#{c["id"]}">{e(c.get("entite") or c["communaute"])}</a></td><td>{e(c["communaute"])}</td><td>{e(etl(c.get("etats") or []))}</td>'
        f'<td class="mono">{e(c.get("annee") or "")}</td><td>{e(next(m["libelle"] for m in mecas if m["cle"] == c["mecanisme"]))}</td></tr>' for c in cas)
    concepts = "".join(
        f'<div class="cpt"><dt>{e(k["terme"])} <span class="muted sans">({e(k.get("langue", ""))})</span></dt><dd>{e(k.get("sens", ""))}'
        f'{" " + link(k["source"], "source") if k.get("source") else ""}</dd></div>' for k in d.get("concepts") or [])
    blocs = []
    for m in mecas:
        items = []
        for c in [c for c in cas if c["mecanisme"] == m["cle"]]:
            f = fiches_par_uid.get(c.get("atlas_uid"))
            atl = f'<p class="sans atl">{t("Fiche de l\'atlas :")} <a href="/c/{f["uid"]}/">{e(f["titre"])}</a></p>' if f else ""
            textes = "".join(f'<li><span class="tag">{e(t.get("nature", ""))}</span>{link(t["source"], t["titre"]) if t.get("source") else e(t.get("titre"))}{" · " + str(t["annee"]) if t.get("annee") else ""}</li>' for t in c.get("textes") or [])
            srcs = "".join(f'<li>{link(x["url"], x.get("titre") or x["url"])}</li>' for x in c.get("sources") or [])
            items.append(f"""<article class="cas" id="{e(c['id'])}"><header><p class="kicker">{e(etl(c.get("etats") or []))}{" · " + str(c["annee"]) if c.get("annee") else ""}</p>
<h3>{e(c.get("entite") or c["communaute"])}</h3><p class="sub">{e(c["communaute"])}{(" — <em>" + e(c["concept_local"]) + "</em>") if c.get("concept_local") else ""}</p></header>
{paras(c.get("resume"))}
<dl class="facts">{facts_row("Qui agit", e(c.get("gouvernance", "")))}{facts_row("Application", e(c.get("effectivite", "")))}</dl>
{('<h4>' + t('Textes de référence') + '</h4><ul class="un">' + textes + '</ul>') if textes else ''}
{('<details><summary class="sans">' + t('Sources') + '</summary><ol class="srcs">' + srcs + '</ol></details>') if srcs else ''}{atl}</article>""")
        blocs.append(f'<section id="m-{m["cle"]}"><h2>{e(m["libelle"])}</h2><p class="prose muted">{e(m.get("definition", ""))}</p>{"".join(items)}</section>')
    lim = "".join(f"<li>{e(x)}</li>" for x in d.get("limites") or [])
    body = f"""<div class="wrap dossier"><header style="padding:44px 0 8px"><p class="kicker">{t("Dossier thématique")} · {t("{n} cas", n=len(cas))}</p><h1>{e(d["titre"])}</h1>
<p class="lede prose">{e(d.get("chapeau", ""))}</p></header>
<div class="prose">{paras(d.get("introduction"))}</div>
<h2 id="mecanismes">{t("Les mécanismes")}</h2><ul class="mlist">{legend}</ul>
<h2 id="index">{t("Les cas")}</h2><div class="cmpwrap"><table class="plain"><thead><tr><th>{t("Entité ou terre")}</th><th>{t("Communauté")}</th><th>{t("État")}</th><th>{t("Année")}</th><th>{t("Mécanisme")}</th></tr></thead><tbody>{idx}</tbody></table></div>
{('<h2 id="concepts">' + t('Les notions des communautés') + '</h2><dl class="cpts">' + concepts + '</dl>') if concepts else ''}
{''.join(blocs)}
{tableau_html(d["tableau"]) if d.get("tableau") else ""}
<h2 id="synthese">{t("Ce que les cas ont en commun")}</h2><div class="prose">{paras(d.get("synthese"))}</div>
{('<h2 id="limites">' + t('Limites du dossier') + '</h2><ul class="prose">' + lim + '</ul>') if lim else ''}
<p class="warn">{t("Information juridique générale, à la date de mise à jour. Une erreur ?")} <a href="/droit-de-reponse/">{t("Droit de réponse")}</a>.</p></div>"""
    jl = {"@context": "https://schema.org", "@type": "Article", "headline": d["titre"], "description": d.get("chapeau", ""), "inLanguage": "fr",
          "author": {"@type": "Person", "name": "Cedric Mabilotte"}, "license": LICENCE_URL, "url": f"{BASE}/dossiers/{d['slug']}/"}
    return page(f"/dossiers/{d['slug']}/", d["titre"], d.get("chapeau", ""), body, og_img=f"/assets/cards/_dossier-{d['slug']}.jpg", og_type="article", jsonld=jl)

TOC_ESSAI = {"afar-ethiopie"}  # essai : sommaire d'ancres sur une seule fiche


def sommaire(d, avec_chrono):
    liens = [("droits", "Les treize droits"), ("onu", "Reconnaissance officielle"), ("textes", "Textes nationaux"),
             ("application", "Ce qui s'applique réellement")]
    if avec_chrono:
        liens.append(("chronologie", "Chronologie"))
    liens += [("fiabilite", "Fiabilité"), ("sources", "Sources")]
    return '<nav class="toc" aria-label="' + t("Sur cette page") + '"><ul>' + "".join(
        f'<li><a href="#{a}">{t(l)}</a></li>' for a, l in liens) + '</ul></nav>'


def fiche_html(d):
    x, y = project(*d["coord"])
    px, py = 100 * x / MAP["W"], 100 * y / MAP["H"]
    kicker = f'{tr(REGIONS[d["region"]])} · {tr(TYPES[d["type"]])}'
    sub = d["nom"] if d["titre"] != d["nom"] else (d.get("endonyme") or d.get("territoire") or "")
    ladder = "".join(f'<span class="dg-{i}{" on" if i == d["degre"] else ""}"{" aria-hidden=true" if i != d["degre"] else ""}>{i}</span>' for i in range(6))
    types2 = ", ".join(tr(TYPES.get(x, x)) for x in (d.get("types_secondaires") or []))
    facts = "".join([
        facts_row("Territoire", e(d.get("territoire") or "")),
        facts_row("État" + ("s" if len(d["etats"]) > 1 else ""), ", ".join(f'<a href="/pays/{slug_pays(x)}/">{e(x)}</a>' for x in d["etats"])),
        facts_row("Base", e(BASES[d["base"]])),
        facts_row("Aussi", e(types2)),
        facts_row("Reconnaissance", e(NIVEAUX[d["niveau_reconnaissance"]])),
        facts_row("Application", e(EFFECT[d["effectivite"]["valeur"]])),
        facts_row("Mise à jour", f'<time class="dt-updated" datetime="{d["date_maj"]}">{d["date_maj"]}</time>'),
    ])
    items = []
    for k, lbl, q in DROITS:
        r = d["droits"][k]
        src = f'<p class="src">{t("Source :")} {dom_links(r["source"])}</p>' if r.get("source") else ""
        note = f"<p>{e(r['note'])}</p>" if r.get("note") else f'<p class="muted">{e(q)}</p>'
        items.append(f'<li id="d-{k}"><span class="ico"><span class="only-light">{V.pic(k, r["valeur"], 32)}</span><span class="only-dark">{V.dial(vals_of(d), 36, only=DKEYS.index(k))}</span></span><div><h3>{e(lbl)}</h3><p class="val">{e(VALEURS[r["valeur"]])}</p>{note}{src}</div></li>')
    reg = "".join(
        f'<li><span class="tag">{t("Système régional")}</span><strong>{e(MECA_REG[r["mecanisme"]])}</strong>{" · " + str(r["annee"]) if r.get("annee") else ""}<br>{e(r.get("detail", ""))}'
        f'{" — " + dom_links(r["source"]) if r.get("source") else ""}</li>'
        for r in d.get("reconnaissance_regionale") or [])
    rec_vide = "" if (d.get("reconnaissance_onu") or d.get("reconnaissance_regionale")) else '<li class="muted">' + t("Reconnaissance par l'État seulement : voir les textes nationaux.") + '</li>'
    un = "".join(
        f'<li><span class="tag{" t-contraignant" if MECA[r["mecanisme"]][1] == "contraignant" else ""}">{e(FORCE_TXT[MECA[r["mecanisme"]][1]])}</span>'
        f'<strong>{e(MECA[r["mecanisme"]][0])}</strong>{" · " + str(r["annee"]) if r.get("annee") else ""}<br>{e(r.get("detail", ""))}'
        f'{" — " + dom_links(r["source"]) if r.get("source") else ""}</li>'
        for r in d.get("reconnaissance_onu") or [])
    nat = "".join(
        f'<li><span class="tag">{e(NATURES.get(b.get("nature"), b.get("nature", "")))}</span><strong>{e(b.get("instrument", ""))}</strong>'
        f'{" · " + str(b["annee"]) if b.get("annee") else ""}{" — " + dom_links(b["source"]) if b.get("source") else ""}</li>'
        for b in d.get("base_nationale") or [])
    chrono = "".join(f'<li><b>{e(c.get("annee"))}</b><span>{e(c.get("evenement"))}</span></li>' for c in sorted(d.get("chronologie") or [], key=lambda c: str(c.get("annee"))))
    fia = d.get("fiabilite") or {}
    ver = "".join(f"<li>{e(s)}</li>" for s in fia.get("verifie") or [])
    nc = "".join(f"<li>{e(s)}</li>" for s in fia.get("non_confirme") or [])
    srcs = "".join(f'<li>{link(s["url"], s.get("titre") or s["url"])}</li>' for s in d["sources"])
    eff = d["effectivite"]
    url = f'{BASE}{i18n.prefix()}/c/{d["uid"]}/'
    txt = f'{d["titre"]} — {tr(DEGRES[d["degre"]][1]).lower()} ({t("degré")} {d["degre"]}/5)'
    share = f"""<div class="share" data-share data-url="{e(url)}" data-text="{e(txt)}"><span class="lbl">{t("Partager")}</span>
<button type="button" data-native hidden>{t("Partager…")}</button>
<button type="button" data-copy>{t("Copier le lien")}</button>
<a href="https://bsky.app/intent/compose?text={quote(txt + ' ' + url)}" rel="noopener">Bluesky</a>
<a href="#" data-mastodon>Mastodon</a>
<a href="https://t.me/share/url?url={quote(url)}&amp;text={quote(txt)}" rel="noopener">Telegram</a>
<a href="https://www.linkedin.com/sharing/share-offsite/?url={quote(url)}" rel="noopener">LinkedIn</a>
<a href="/assets/cards/{d['uid']}-portrait.jpg" download>{t("Image portrait")}</a>
<span class="visually-hidden" aria-live="polite" data-status></span></div>"""
    body = f"""<article class="h-entry">
<div class="wrap"><header class="fhead">
<div><p class="kicker">{e(kicker)}</p>
<h1 class="p-name">{e(d['titre'])}</h1>
<p class="sub">{e(sub)}</p>
<p class="lede p-summary e-content">{e(d['resume'])}</p>
{chiffres_html(d)}
{share}</div>
<div><figure class="locator"><img src="/assets/land.svg" alt="" width="1000" height="487"><span class="dot" style="left:{px:.2f}%;top:{py:.2f}%"></span><figcaption class="visually-hidden">{t("Localisation approximative :")} {e(d.get('territoire') or d['nom'])}</figcaption></figure>
<p class="kicker" style="margin-top:18px">{t("Degré d'autonomie calculé")}</p>
<div class="ladder" role="img" aria-label="{t("Degré {n} sur 5 :", n=d['degre'])} {e(DEGRES[d['degre']][1])}">{ladder}</div>
<p style="margin:4px 0 0"><strong>{e(DEGRES[d['degre']][1])}</strong> — <span class="muted">{e(DEGRES[d['degre']][2])}</span> <a href="/cadre/#degre">{t("Règle de calcul")}</a></p>
<dl class="facts">{facts}</dl></div>
</header>
{sommaire(d, bool(chrono)) if d["uid"] in TOC_ESSAI else ""}
<h2 id="droits">{t("Les treize droits")}</h2>
{legende_etats()}
{fp(d, lg=True)}
<ul class="grid12" style="margin-top:20px">{''.join(items)}</ul>

<div class="two">
<section><h2 id="onu">{t("Reconnaissance officielle")}</h2><ul class="un">{un}{reg}{rec_vide}</ul></section>
<section><h2 id="textes">{t("Textes nationaux")}</h2><ul class="un">{nat or '<li class="muted">' + t("Aucune entrée.") + '</li>'}</ul></section>
</div>

{tableau_html({"titre": tr("Les sites de ce régime"), "fichier": d["uid"] + ".csv"}, "sites") if (ROOT / "data" / "tables" / (d["uid"] + ".csv")).exists() else ""}
{dossiers_liens(d)}
<h2 id="application">{t("Ce qui s'applique réellement")}</h2>
<div class="box prose"><p class="kicker" style="margin:0 0 6px">{e(EFFECT[eff['valeur']])}</p><p style="margin:0">{e(eff.get('note', ''))}</p>{('<p class="src sans" style="font-size:.78rem;margin:8px 0 0">' + 'Source : ' + dom_links(eff['source']) + '</p>') if eff.get('source') else ''}</div>

{('<h2 id="chronologie">' + t("Chronologie") + '</h2><ol class="tl">' + chrono + '</ol>') if chrono else ''}

<div class="two">
<section><h2 id="fiabilite">{t("Fiabilité")}</h2>
{('<h3>' + t("Vérifié sur la source") + '</h3><ul>' + ver + '</ul>') if ver else ''}
{('<h3>' + t("Non confirmé") + '</h3><ul>' + nc + '</ul>') if nc else ''}</section>
<section><h2 id="sources">{t("Sources")}</h2><ol class="srcs">{srcs}</ol></section>
</div>
<p class="warn">{t("Information juridique générale, à la date indiquée. Ce n'est pas un conseil et cela ne qualifie ni un peuple ni une personne. Une erreur ?")} <a href="/droit-de-reponse/">{t("Droit de réponse")}</a>.</p>
</div></article>"""
    jl = {"@context": "https://schema.org", "@type": "Article", "headline": d["titre"], "alternativeHeadline": d["nom"],
          "description": d["resume"], "inLanguage": i18n.cur, "dateModified": d["date_maj"], "url": url,
          "image": f"{BASE}/assets/cards/{d['uid']}.jpg",
          "author": {"@type": "Person", "name": "Cedric Mabilotte"},
          "copyrightHolder": {"@type": "Person", "name": "Cedric Mabilotte"}, "license": LICENCE_URL,
          "isPartOf": {"@type": "WebSite", "name": "Communautés reconnues", "url": BASE + "/"},
          "about": {"@type": "Place", "name": d.get("territoire") or d["nom"], "geo": {"@type": "GeoCoordinates", "latitude": d["coord"][0], "longitude": d["coord"][1]}}}
    desc = f'{d["nom"]} ({etl(d["etats"])}) : {tr(DEGRES[d["degre"]][1]).lower()}. ' + t("Les treize droits, les textes, la reconnaissance à l'ONU et ce qui s'applique réellement.")
    return page(f'/c/{d["uid"]}/', d["titre"], desc, body, og_img=f'/assets/cards/{d["uid"]}.jpg', og_type="article", jsonld=jl, scripts=("/assets/share.js",))

def howto(fiches):
    n = len(fiches)
    counts = {k: tuple(sum(1 for f in fiches if f["droits"][k]["valeur"] == v) for v in ("reconnu", "partiel", "conteste")) for k in DKEYS}
    fams = []
    for fk, nom, ks in V.FAM:
        li = "".join(f'<li>{V.pic(k, "reconnu", 28)}<span>{e(COURTS[k])}<small>{t("{a} inscrits · {b} partiels", a=counts[k][0], b=counts[k][1])}</small></span></li>' for k in ks)
        fams.append(f'<div class="fam" style="--c:var(--f-{fk})"><h3>{e(nom)}</h3><ul>{li}</ul></div>')
    light = f'<div class="howto only-light"><h2>{t("Comment lire : chaque droit a son signe")}</h2><div class="fams">{"".join(fams)}</div></div>'
    dark = f'<div class="only-dark">{V.big_dial(counts, n, courts())}</div>'
    return light + dark

def row_html(f):
    vals = " ".join(f'{k}:{f["droits"][k]["valeur"]}' for k in DKEYS)
    search = " ".join([f["nom"], f.get("endonyme") or "", f.get("territoire") or "", " ".join(f["etats"])]).lower()
    sub = f' <small>{e(f["nom"])}</small>' if f["titre"] != f["nom"] else (f' <small lang="und">{e(f["endonyme"])}</small>' if f.get("endonyme") and f["endonyme"] != f["nom"] else "")
    return (f'<li class="row" data-uid="{f["uid"]}" data-etats="{html.escape("|".join(f["etats"]))}" data-region="{f["region"]}" data-fam="{FAM_DE.get(f["type"], "")}" data-type="{f["type"]}" data-deg="{f["degre"]}" '
            f'data-eff="{f["effectivite"]["valeur"]}" data-niv="{f["niveau_reconnaissance"]}" data-base="{f["base"]}" data-d="{e(vals)}" data-q="{e(search)}">'
            f'<div><a class="n" href="/c/{f["uid"]}/">{e(f["titre"])}{sub}</a>'
            f'<div class="meta">{e(etl(f["etats"]))} · {e(TYPES[f["type"]])} · {e(EFFECT[f["effectivite"]["valeur"]])}</div></div>'
            f'<div class="right">{fp(f)}{dg(f["degre"], label=False)}</div></li>')

def slug_pays(t):
    return re.sub(r"[^a-z0-9]+", "-", cle_tri(t)).strip("-")

def par_pays(fiches):
    out = {}
    for f in fiches:
        for x in f["etats"]:
            out.setdefault(x, []).append(f)
    return out

def mini_carte(fs):
    xy = [project(*f["coord"]) for f in fs]
    xs, ys = [p[0] for p in xy], [p[1] for p in xy]
    w = max(max(xs) - min(xs), 60) * 1.6; h = max(max(ys) - min(ys), 40) * 1.6
    w, h = max(w, h * 1.6), max(h, w / 1.6)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    r = w / 110
    pts = "".join(f'<a href="/c/{f["uid"]}/" aria-label="{e(f["titre"])}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" style="fill:var(--d{f["degre"]})" class="mpt"/></a>' for f, (x, y) in zip(fs, xy))
    return (f'<svg class="minimap" viewBox="{cx - w / 2:.1f} {cy - h / 2:.1f} {w:.1f} {h:.1f}" role="img" aria-label="Carte de situation">'
            f'<path class="land" d="{MAP["land"]}"/><path class="borders" d="{MAP["borders"]}"/>{pts}</svg>')

def pays_index_html(fiches):
    pp = par_pays(fiches)
    blocs = []
    for rk, rl in REGIONS.items():
        li = []
        for x in sorted([x for x, fs in pp.items() if any(f["region"] == rk for f in fs)], key=cle_tri):
            fs = pp[x]
            bar = "".join(f'<i style="background:var(--d{f["degre"]})" title="{e(f["titre"])} : {t("degré {i}", i=f["degre"])}"></i>' for f in sorted(fs, key=lambda f: -f["degre"]))
            li.append(f'<li><a href="/pays/{slug_pays(x)}/">{e(x)}</a><span class="mono">{len(fs)}</span><span class="pbar" aria-hidden="true">{bar}</span></li>')
        if li:
            blocs.append(f'<section><h2 id="{rk}">{e(rl)}</h2><ul class="plist">{"".join(li)}</ul></section>')
    body = f"""<div class="wrap"><header style="padding:44px 0 8px"><p class="kicker">{t("Par État")}</p><h1>{t("{n} États", n=len(pp))}</h1>
<p class="lede prose">{t("Les fiches de l'atlas rangées par État. Une communauté présente dans plusieurs États apparaît sous chacun d'eux. Chaque trait coloré est une fiche, du degré le plus haut au plus bas.")}</p></header>
{"".join(blocs)}</div>"""
    return page("/pays/", t("Les communautés par État"), t("Les {n} fiches de l'atlas rangées par État et par région.", n=len(fiches)), body)

def pays_html(nom, fs, fiches_par_uid):
    fs = sorted(fs, key=lambda f: (-f["degre"], cle_tri(f["titre"])))
    counts = [sum(1 for f in fs if f["degre"] == i) for i in range(6)]
    deg = " · ".join(t("{c} au degré {i}", c=c, i=i) for i, c in enumerate(counts) if c)
    dos = sorted({d["slug"]: d for f in fs for d, _ in CAS_PAR_UID.get(f["uid"], [])}.values(), key=lambda d: d["titre"])
    dl = ('<h2 id="dossiers">' + t("Dans les dossiers") + '</h2><ul class="un">' + "".join(f'<li><a href="/dossiers/{d["slug"]}/">{e(d["titre"])}</a></li>' for d in dos) + "</ul>") if dos else ""
    body = f"""<div class="wrap"><header style="padding:44px 0 8px"><p class="kicker"><a href="/pays/">{t("Par État")}</a> · {e(REGIONS[fs[0]["region"]])}</p><h1>{e(nom)}</h1>
<p class="lede prose">{t("{n} fiches", n=len(fs)) if len(fs) > 1 else t("{n} fiche", n=len(fs))} : {deg}.</p></header>
<figure class="map pmap">{mini_carte(fs)}</figure>
{legende_etats()}
<ul class="rows" data-fpall>{"".join(row_html(f) for f in fs)}</ul>
{dl}</div>"""
    return page(f"/pays/{slug_pays(nom)}/", t("{nom} : communautés reconnues", nom=tr(nom)), t("{n} communautés de l'atlas en {nom} : droits d'autonomie inscrits dans le droit de l'État, textes et sources.", n=len(fs), nom=tr(nom)), body, scripts=("/assets/fp.js",))

FAMILLES = [
    ("peuples", "Peuples et minorités", "Peuples autochtones, peuples tribaux ou coutumiers, minorités nationales, communautés afrodescendantes.",
     {"peuple_autochtone", "peuple_tribal", "minorite_nationale", "communaute_afrodescendante"}),
    ("local", "Gestion locale et biens communs", "Forêts, pêcheries, pâturages et terres confiés à des villages ou à des groupes d'usagers, sans désignation ethnique.",
     {"communaute_locale"}),
    ("territoires", "Territoires et régions autonomes", "Régions et îles à statut propre, territoires non autonomes, États en libre association, collectivités autonomes.",
     {"collectivite_autonome", "collectivite_insulaire_ou_regionale", "peuple_territoire_non_autonome", "peuple_libre_association"}),
]
FAM_DE = {t: k for k, _, _, ts in FAMILLES for t in ts}

def bloc_familles(fiches):
    cards = []
    for k, nom, txt, ts in FAMILLES:
        fs = [f for f in fiches if f["type"] in ts]
        degs = [sum(1 for f in fs if f["degre"] == i) for i in range(6)]
        bar = "".join(f'<i style="flex:{c};background:var(--d{i})" title="{t("degré {i} : {c}", i=i, c=c)}"></i>' for i, c in enumerate(degs) if c)
        cards.append(f'<li><a href="/?fam={k}#liste"><b>{len(fs)}</b><h3>{e(nom)}</h3><p>{e(txt)}</p><span class="fbar2" aria-hidden="true">{bar}</span></a></li>')
    return f'<section class="familles" aria-labelledby="fam-t"><h2 id="fam-t" class="kicker">{t("Trois familles de fiches")}</h2><ul>{"".join(cards)}</ul></section>'

def bloc_stats(fiches):
    n = len(fiches)
    reg = [(REGIONS[k], sum(1 for f in fiches if f["region"] == k)) for k in REGIONS]
    mx = max(c for _, c in reg)
    rr = "".join(f'<li><span>{e(l)}</span><i style="width:{100 * c / mx:.0f}%"></i><b class="mono">{c}</b></li>' for l, c in reg)
    eff = [(EFFECT[k], sum(1 for f in fiches if f["effectivite"]["valeur"] == k)) for k in EFFECT]
    er = "".join(f'<li><span>{e(l)}</span><i style="width:{100 * c / n:.0f}%"></i><b class="mono">{round(100 * c / n)} %</b></li>' for l, c in eff)
    dr = []
    for k, l, _ in DROITS:
        a = sum(1 for f in fiches if f["droits"][k]["valeur"] == "reconnu"); b = sum(1 for f in fiches if f["droits"][k]["valeur"] == "partiel")
        c = sum(1 for f in fiches if f["droits"][k]["valeur"] == "conteste")
        dr.append((l, a, b, c))
    dr.sort(key=lambda x: -(x[1] + x[2]))
    drr = "".join(f'<li><span>{e(l)}</span><i class="st" style="width:{100 * (a + b) / n:.0f}%"><i style="width:{100 * a / max(a + b, 1):.0f}%"></i></i><b class="mono">{round(100 * (a + b) / n)} %</b></li>' for l, a, b, c in dr)
    return f"""<section class="stats" aria-labelledby="st-t"><h2 id="st-t">{t("L'atlas en chiffres")}</h2><div class="stgrid">
<div><h3 class="kicker">{t("Fiches par région")}</h3><ul class="hb">{rr}</ul></div>
<div><h3 class="kicker">{t("Part des fiches où chaque droit est inscrit")} <small>{t("(foncé) ou partiel")}</small></h3><ul class="hb">{drr}</ul></div>
<div><h3 class="kicker">{t("Ce qui s'applique réellement")}</h3><ul class="hb">{er}</ul><p class="muted sans small">{t("D'après une source indépendante citée dans chaque fiche.")}</p></div>
</div></section>"""

def bloc_dossiers():
    li = "".join(f'<li><a href="/dossiers/{d["slug"]}/"><img src="/assets/cards/_dossier-{d["slug"]}.jpg" alt="" loading="lazy" width="600" height="315"><span class="kicker">{t("{n} cas", n=len(d.get("cas") or []))}</span><h3>{e(d["titre"])}</h3></a></li>' for d in DOSSIERS)
    return f'<section class="dstrip" aria-labelledby="ds-t"><h2 id="ds-t">{t("Dossiers thématiques")}</h2><ul>{li}</ul><p class="sans"><a href="/dossiers/">{t("Tous les dossiers")}</a></p></section>'

def cle_tri(t):
    import unicodedata
    return unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()

def index_html(fiches):
    etats = sorted({s for f in fiches for s in f["etats"]})
    counts = [sum(1 for f in fiches if f["degre"] == i) for i in range(6)]
    degbar = "".join(
        f'<div class="seg" style="--n:{max(c, 2)}"><button type="button" style="--b:var(--d{i});--c:var(--t{i})" data-deg="{i}" aria-pressed="false" '
        f'aria-label="{t("Degré")} {i}, {e(DEGRES[i][1])} : {t("{n} fiches", n=c) if c > 1 else t("{n} fiche", n=c)}. {t("Filtrer.")}">{c}</button><span aria-hidden="true" title="{e(DEGRES[i][1])}">{i} · {tr(COURT[i])}</span></div>' for i, c in enumerate(counts))
    legend = "".join(f"<span>{i} · {e(t)}</span>" for i, t, _ in DEGRES)
    pts = []
    ordre = sorted(fiches, key=lambda f: -f["coord"][0])
    r0 = 7.2 if len(fiches) <= 150 else max(4.4, 7.2 * math.sqrt(150 / len(fiches)))
    vrai = [project(*f["coord"]) for f in ordre]
    pos = V.dorling(vrai, r0, gap=.8, iters=300, pull=.03)
    for f, (x, y), (x0, y0) in zip(ordre, pos, vrai):
        dd = f["degre"]
        pts.append(f'<a class="pt" href="/c/{f["uid"]}/" data-uid="{f["uid"]}" data-x="{x0:.1f}" data-y="{y0:.1f}" aria-label="{e(f["titre"])}, {t("degré {i}", i=dd)}">'
                   f'<circle class="halo" cx="{x:.1f}" cy="{y:.1f}"/><circle class="c" cx="{x:.1f}" cy="{y:.1f}" style="fill:var(--d{dd})"/>'
                   f'<text x="{x:.1f}" y="{y + .4:.1f}" style="fill:var(--t{dd})">{dd}</text></a>')
    svg = (f'<svg viewBox="0 0 {MAP["W"]} {MAP["H"]}" style="--r0:{r0:.2f}" role="group" aria-label="{t("Carte du monde : un cercle par communauté, placé près de son territoire, avec son degré d'autonomie")}">'
           f'<path class="grat" d="{MAP["grat30"]}"/><path class="land" d="{MAP["land"]}"/><path class="borders" d="{MAP["borders"]}"/>'
           f'<path class="sphere" d="{MAP["sphere"]}"/>{"".join(pts)}</svg>')
    rows = [row_html(f) for f in fiches]
    opt = lambda dct: "".join(f'<option value="{k}">{e(v)}</option>' for k, v in dct.items())
    body = f"""<div class="wrap">
<section class="hero">
<div><p class="kicker">{t("Atlas · {n} communautés · mis à jour le {d}", n=len(fiches), d=max(f['date_maj'] for f in fiches))}</p>
<h1>{t("Qui décide ici ?")}</h1>
<p class="lede">{t("Certains peuples et communautés ont obtenu, dans le droit de l'État où ils vivent, le droit de décider eux-mêmes d'une part de leurs affaires : leurs terres, leur langue, leur justice, parfois leur avenir politique. Cet atlas les recense texte par texte, à partir de sources publiques.")}</p>
<ul class="figures"><li><b>{len(fiches)}</b><span>{t("communautés")}</span></li><li><b>{len(etats)}</b><span>{t("États")}</span></li><li><b>12</b><span>{t("droits examinés")}</span></li><li><b>{len(DOSSIERS)}</b><span><a href="/dossiers/">{t("dossiers thématiques")}</a></span></li></ul></div>
<div>{howto(fiches)}
<p class="kicker" style="margin-top:28px">{t("Répartition par degré d'autonomie — cliquer pour filtrer")}</p>
<div class="degbar" data-degbar>{degbar}</div></div>
</section>
{bloc_familles(fiches)}
<figure class="map" data-map><div class="zoom" role="group" aria-label="{e("Zoom de la carte")}"><button type="button" data-zin aria-label="{e("Zoomer")}">+</button><button type="button" data-zout aria-label="{e("Dézoomer")}">−</button><button type="button" data-zreset aria-label="{e("Vue du monde entier")}">{t("Monde")}</button><span data-zlevel aria-live="polite">× 1</span></div>{svg}<div class="tip" data-tip></div><p class="maphint" data-maphint hidden>{t("Ctrl + molette pour zoomer · double-clic pour agrandir")}</p>
<figcaption class="maplegend"><span class="only-light">{t("Un cercle par communauté, déplacé au plus près de son territoire pour rester lisible ; le chiffre est le degré d'autonomie. Frontières d'États affichées au zoom.")}</span><span class="only-dark">{t("Un point par communauté ; plus le point est clair, plus le degré d'autonomie calculé est élevé. Fond : côtes Natural Earth 1:110 m, frontières d'États affichées au zoom.")}</span><span>{t("Projection Equal Earth")}</span></figcaption></figure>

{bloc_dossiers()}
{bloc_stats(fiches)}
<h2 id="liste" class="lhead">{t("Toutes les fiches")}</h2>
<form class="filters" role="search" aria-label="{t("Filtrer l'atlas")}" onsubmit="return false">
<label>{t("Rechercher")}<input type="search" name="q" placeholder="{t("Nom, territoire, État…")}" autocomplete="off"></label>
<label>{t("Famille")}<select name="fam"><option value="">{t("Toutes")}</option>{''.join(f'<option value="{k}">{e(n)}</option>' for k, n, _, _ in FAMILLES)}</select></label>
<label>{t("Région")}<select name="region"><option value="">{t("Toutes")}</option>{opt(REGIONS)}</select></label>
<label>{t("État")}<select name="etat"><option value="">{t("Tous")}</option>{''.join(f'<option value="{html.escape(x)}">{e(x)}</option>' for x in sorted(etats, key=cle_tri))}</select></label>
<label>{t("Type")}<select name="type"><option value="">{t("Tous")}</option>{opt(TYPES)}</select></label>
<label>{t("Droit inscrit")}<select name="droit"><option value="">{t("Aucun filtre")}</option>{''.join(f'<option value="{k}">{e(l)}</option>' for k, l, _ in DROITS)}</select></label>
<label>{t("Reconnaissance")}<select name="niv"><option value="">{t("Tous niveaux")}</option>{opt(NIVEAUX)}</select></label>
<label>{t("Application")}<select name="eff"><option value="">{t("Toutes")}</option>{opt(EFFECT)}</select></label>
</form>
<div class="fbar"><span aria-live="polite" data-count>{t("{n} fiches", n=len(fiches))}</span><label class="tri">{t("Trier")}<select data-sort><option value="nom">{t("par nom")}</option><option value="deg">{t("par degré")}</option><option value="etat">{t("par État")}</option></select></label><span><button type="button" data-reset>{t("Tout afficher")}</button> · <a href="/comparer/">{t("Tableau comparatif")}</a> · <a href="/pays/">{t("Par État")}</a></span></div>
{legende_etats()}
<ul class="rows" data-rows>{''.join(rows)}</ul>
<p class="more"><button type="button" data-more hidden></button></p>
<p class="empty" data-empty hidden>{t("Aucune fiche ne correspond.")} <button type="button" data-reset class="sans">{t("Tout afficher")}</button></p>
<p class="warn">{t("Le degré décrit ce que disent des textes à une date donnée. Il ne classe pas les peuples.")} <a href="/ce-que-le-cadre-ne-dit-pas/">{t("Ce que le cadre ne dit pas")}</a>.</p>
</div>"""
    jl = {"@context": "https://schema.org", "@type": "WebSite", "name": "Communautés reconnues", "url": BASE + "/", "inLanguage": i18n.cur,
          "description": "Atlas des droits d'autonomie inscrits dans le droit national pour les peuples et communautés officiellement reconnus.",
          "author": {"@type": "Person", "name": "Cedric Mabilotte"}, "copyrightHolder": {"@type": "Person", "name": "Cedric Mabilotte"}, "license": LICENCE_URL}
    return page("/", t("Communautés reconnues — qui décide ici ?"), t("Atlas public des peuples et communautés officiellement reconnus qui disposent de droits d'autonomie dans le droit de leur État : treize droits examinés, textes et sources."),
                body, jsonld=jl, scripts=("/assets/fp.js", "/assets/app.js", "/assets/map.js"))

def comparer_html(fiches):
    head = "".join(f'<th scope="col"><button type="button" data-col="{i}">{e(l)}</button></th>' for i, (k, l, _) in enumerate(DROITS))
    rows = []
    for f in fiches:
        cells = "".join(f'<td class="c" data-v="{VRANK[f["droits"][k]["valeur"]]}" data-k="{k}" data-x="{f["droits"][k]["valeur"]}"><a href="/c/{f["uid"]}/#d-{k}" title="{e(l)} : {e(VALEURS[f["droits"][k]["valeur"]])}"><span class="visually-hidden">{e(VALEURS[f["droits"][k]["valeur"]])}</span></a></td>' for k, l, _ in DROITS)
        rows.append(f'<tr data-region="{f["region"]}" data-q="{e(cle_tri(" ".join([f["titre"], f["nom"]] + f["etats"])))}"><th scope="row" class="nm"><a href="/c/{f["uid"]}/">{e(f["titre"])}</a></th>{cells}<td class="d" data-v="{f["degre"]}">{dg(f["degre"], label=False)}</td></tr>')
    body = f"""<div class="wrap">
<header style="padding:44px 0 8px"><p class="kicker">{t("Tableau comparatif")}</p><h1>{t("Treize droits, {n} communautés", n=len(fiches))}</h1>
<p class="lede prose">{t("Chaque ligne est une fiche, chaque colonne un droit. Cliquer sur l'intitulé d'une colonne trie les communautés selon ce droit ; cliquer sur une case ouvre le droit dans la fiche.")}</p></header>
<form class="filters cmpf" role="search" onsubmit="return false"><label>{t("Rechercher")}<input type="search" data-cq placeholder="{t("Nom, État…")}" autocomplete="off"></label><label>{t("Région")}<select data-cr><option value="">{t("Toutes")}</option>{''.join(f'<option value="{k}">{e(v)}</option>' for k, v in REGIONS.items())}</select></label><span class="muted sans" data-cc aria-live="polite"></span></form>
{legende_etats()}
<div class="cmpwrap"><table class="cmp" data-cmp><caption class="visually-hidden">{t("Valeur de chacun des treize droits, par communauté")}</caption>
<thead><tr><th scope="col" class="nm"><button type="button" data-col="name" style="writing-mode:horizontal-tb;transform:none">{t("Communauté")}</button></th>{head}<th scope="col"><button type="button" data-col="12">{t("Degré")}</button></th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
</div>"""
    return page("/comparer/", t("Tableau comparatif des treize droits"), t("Les treize droits d'autonomie, côte à côte, pour toutes les communautés de l'atlas."), body, og_img="/assets/cards/_comparer.jpg", scripts=("/assets/fp.js", "/assets/compare.js"))

def cadre_html(fiches):
    cnt = lambda key, val: sum(1 for f in fiches if f[key] == val)
    types = "".join(f"<tr><td>{e(v)}</td><td class='mono'>{cnt('type', k)}</td></tr>" for k, v in TYPES.items())
    droits = "".join(f"<tr><td><strong>{e(l)}</strong></td><td>{e(q)}</td></tr>" for k, l, q in DROITS)
    vals = "".join(f"<tr><td><i class='v-{k}' style='display:inline-block;width:14px;height:14px;border:1px solid var(--s-ne);vertical-align:-2px;margin-right:8px'></i>{e(v)}</td><td>{e(VD[k])}</td></tr>" for k, v in VALEURS.items())
    degres = "".join(f"<tr><td>{dg(i, label=False)}</td><td><strong>{e(t)}</strong></td><td>{e(x)}</td><td class='mono'>{cnt('degre', i)}</td></tr>" for i, t, x in DEGRES)
    meca = "".join(f"<tr><td>{e(v[0])}</td><td>{e(FORCE_TXT[v[1]])}</td></tr>" for k, v in MECA.items())
    body = f"""<div class="wrap"><header style="padding:44px 0 8px"><p class="kicker">{t("Le cadre")}</p><h1>{t("Comment une communauté est décrite")}</h1>
<p class="lede prose">{t("Chaque fiche répond aux mêmes questions, dans le même ordre. Le cadre est publié pour qu'on puisse le discuter.")}</p></header>
<div class="prose">
<h2 id="entree">{t("Deux conditions pour entrer")}</h2>
<p>{t("La communauté est officiellement reconnue, à au moins un de ces niveaux : par les Nations unies (liste des territoires non autonomes, mention nommée par un organe de l'ONU, accord conclu sous son égide, Convention 169 de l'OIT, Déclaration de 2007 appliquée par l'État) ; par un système régional (Cour ou Commission africaine, Cour ou Commission interaméricaine, Conseil de l'Europe) ; ou par son État seul, qui la nomme dans une constitution, une loi, une liste officielle, ou lui délimite un territoire ou une institution.")}</p>
<p>{t("Et au moins un texte de cet État lui accorde, en tant que groupe, un droit de la grille ci-dessous. Une autonomie administrative sans groupe désigné n'entre pas. Un État souverain n'entre pas. Un groupe reconnu sans aucun droit collectif n'entre pas : c'est le cas des Aïnous du Japon.")}</p>
<p>{t('Chaque fiche indique le niveau de reconnaissance le plus élevé : {a} communautés par les Nations unies, {b} par un système régional, {c} par leur État seulement.', a=cnt('niveau_reconnaissance','onu'), b=cnt('niveau_reconnaissance','regional'), c=cnt('niveau_reconnaissance','national'))}</p>
</div>
<h2 id="chiffres">{t("Trois chiffres, avec leur périmètre")}</h2>
<p class="prose">{t("Chaque fiche donne la population, le nombre de lieux concernés (communes, réserves, villages, terres titrées, conseils…) et la surface du territoire. Chaque chiffre porte son année, sa source et son périmètre : qui ou quoi est compté. Un chiffre sans source n'est pas affiché. Deux chiffres ne se comparent qu'après lecture de leurs périmètres : la population d'une région autonome n'est pas celle d'un peuple.")}</p>
<h2 id="types">{t("Sept types de communautés")}</h2>
<p class="prose">{t("Un type principal par fiche, d'autres possibles. Le type reprend le vocabulaire de l'instrument qui fonde la reconnaissance : un même peuple peut relever de plusieurs.")}</p>
<table class="plain"><thead><tr><th>{t("Type")}</th><th>{t("Fiches")}</th></tr></thead><tbody>{types}</tbody></table>
<h2 id="onu">{t("La reconnaissance aux Nations unies n'a pas toujours la même force")}</h2>
<table class="plain"><thead><tr><th>{t("Mécanisme")}</th><th>{t("Force")}</th></tr></thead><tbody>{meca}</tbody></table>
<h2 id="grille">{t("Treize droits")}</h2>
<table class="plain"><thead><tr><th>{t("Droit")}</th><th>{t("Question posée")}</th></tr></thead><tbody>{droits}</tbody></table>
<h3>{t("Cinq valeurs")}</h3>
<table class="plain"><tbody>{vals}</tbody></table>
<h2 id="degre">{t("Le degré d'autonomie se calcule")}</h2>
<p class="prose">{t("Personne ne fixe le degré à la main. Le programme de génération du site l'établit à partir des treize valeurs, selon la règle suivante, lue de haut en bas : la première condition remplie donne le degré. Seules les valeurs « inscrit dans un texte » et « partiel » comptent.")}</p>
<table class="plain"><thead><tr><th></th><th>{t("Degré")}</th><th>{t("Condition")}</th><th>{t("Fiches")}</th></tr></thead><tbody>{degres}</tbody></table>
<p class="prose muted">{t("Le degré mesure ce que disent les textes. Ce qui se passe réellement est noté à part, dans la rubrique « Ce qui s'applique réellement » de chaque fiche, avec sa source.")}</p>
<h2 id="base">{t("Territoire ou personnes")}</h2>
<p class="prose">{t("Certaines autonomies s'attachent à un territoire, d'autres aux personnes, où qu'elles vivent : les parlements sámi sont élus sur une liste électorale propre, les communautés nationales italienne et hongroise de Slovénie se gouvernent elles-mêmes sur une zone de peuplement. La fiche l'indique sous « Base », indépendamment du degré.")}</p>
</div>"""
    return page("/cadre/", t("Le cadre de description"), t("Les deux conditions d'entrée, les sept types de communautés, les treize droits et la règle de calcul du degré d'autonomie."), body)

VD = {"reconnu": "Le droit figure dans un texte en vigueur (constitution, loi, statut, accord) et il est appliqué par l'État.",
      "partiel": "Le droit figure dans un texte, avec des limites fortes : domaines restreints, tutelle de l'État, portée réduite.",
      "conteste": "Le texte existe mais il est suspendu, abrogé en partie, attaqué en justice ou pas mis en œuvre.",
      "non_etabli": "Aucune source trouvée. Cela ne veut pas dire que le droit n'existe pas.",
      "non_applicable": "La question ne se pose pas pour cette communauté."}

def md_page(slug, fiches):
    loc = PAGES / i18n.cur / f"{slug}.md"
    raw = (loc if i18n.cur != "fr" and loc.exists() else PAGES / f"{slug}.md").read_text(encoding="utf-8")
    fm, _, txt = raw.partition("\n---\n")
    meta = yaml.safe_load(fm.replace("---\n", "", 1))
    body = md(txt.replace("{{N}}", str(len(fiches))).replace("{{CONTACT}}", CONTACT).replace("{{REPO}}", REPO))
    content = f"""<div class="wrap"><header style="padding:44px 0 8px"><p class="kicker">{e(meta['kicker'])}</p><h1>{e(meta['titre'])}</h1></header>
<div class="prose">{body}</div></div>"""
    return page(f"/{slug}/", meta["titre"], meta["description"], content)

def inline(t):
    t = e(t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*]+)\*(?!\w)", r"<em>\1</em>", t)
    return t

def md(src):
    out, para, lst = [], [], None
    def flush():
        nonlocal para, lst
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if lst:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in lst) + "</ul>"); lst = None
    for line in src.splitlines():
        s = line.strip()
        if not s:
            flush(); continue
        m = re.match(r"^(#{2,3})\s+(.*?)(?:\s+\{#([\w-]+)\})?$", s)
        if m:
            flush(); lvl = len(m.group(1)); ida = f' id="{m.group(3)}"' if m.group(3) else ""
            out.append(f"<h{lvl}{ida}>{inline(m.group(2))}</h{lvl}>"); continue
        if s.startswith("- "):
            if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
            lst = (lst or []) + [s[2:]]; continue
        if s.startswith("> "):
            flush(); out.append(f'<p class="warn">{inline(s[2:])}</p>'); continue
        if lst is not None:
            lst[-1] += " " + s; continue
        para.append(s)
    flush()
    return "\n".join(out)

# ---------------------------------------------------------------- sorties annexes
def feed(fiches):
    items = sorted(fiches, key=lambda f: (f["date_maj"], f["uid"]), reverse=True)
    ent = "".join(f"""<entry><title>{e(f['titre'])} — {e(f['nom'])}</title><link href="{BASE}/c/{f['uid']}/"/><id>{BASE}/c/{f['uid']}/</id><updated>{f['date_maj']}T00:00:00Z</updated><summary>{e(f['resume'])}</summary></entry>""" for f in items)
    upd = items[0]["date_maj"]
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="fr"><title>Communautés reconnues</title><link href="{BASE}/"/><link rel="self" href="{BASE}/flux.xml"/><id>{BASE}/</id><updated>{upd}T00:00:00Z</updated><author><name>Cedric Mabilotte</name></author><rights>CC BY-NC-SA 4.0 — Cedric Mabilotte</rights>{ent}</feed>"""

def sitemap(fiches, pages):
    last = max(f["date_maj"] for f in fiches)
    urls = [(p, last) for p in pages] + [(f"/c/{f['uid']}/", f["date_maj"]) for f in fiches]
    def alt(u):
        return "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{i18n.prefix(l)}{u}"/>' for l in i18n.LANGS) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{u}"/>'
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod>{alt(u)}</url>" for u, d in urls) + "</urlset>"

def v(f, k):
    x = f.get(k) or {}
    return "" if x.get("valeur") is None else x["valeur"]

def export_csv(fiches):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["uid", "nom", "endonyme", "territoire", "etats", "region", "type", "base", "latitude", "longitude", "population", "population_perimetre", "lieux", "lieux_unite", "villages", "villages_perimetre", "surface_km2", "degre", "effectivite", "niveau_reconnaissance", "force_onu", "date_maj"] + DKEYS)
    for f in fiches:
        w.writerow([f["uid"], f["nom"], f.get("endonyme") or "", f.get("territoire") or "", "; ".join(f["etats"]), f["region"], f["type"], f["base"],
                    f["coord"][0], f["coord"][1], v(f, "population"), (f.get("population") or {}).get("perimetre", ""), v(f, "lieux"), (f.get("lieux") or {}).get("unite", ""), v(f, "villages"), (f.get("villages") or {}).get("perimetre", ""), v(f, "surface_km2"),
                    f["degre"], f["effectivite"]["valeur"], f["niveau_reconnaissance"], f["force_onu"] or "", f["date_maj"]] + [f["droits"][k]["valeur"] for k in DKEYS])
    return buf.getvalue()

def page404():
    return page("/404.html", t("Page introuvable"), t("Cette adresse ne correspond à aucune page."),
                f'<div class="wrap" style="padding:64px 0"><p class="kicker">{t("Erreur 404")}</p><h1>{t("Cette page n\'existe pas")}</h1><p class="prose">{t("L\'adresse a pu changer.")} <a href="/">{t("Retour à l’atlas")}</a>.</p></div>')

# ---------------------------------------------------------------- garde-fous
def verifier_liens(out):
    bad = []
    ids = {}
    for p in out.rglob("*.html"):
        t = p.read_text(encoding="utf-8")
        ids[p] = set(re.findall(r'id="([^"]+)"', t))
    for p in out.rglob("*.html"):
        t = p.read_text(encoding="utf-8")
        for m in re.finditer(r'(?:href|src)="(/[^"#?]*)(#[^"]*)?"', t):
            u, anc = m.group(1), m.group(2)
            tgt = out / u.lstrip("/")
            if u.endswith("/"):
                tgt = tgt / "index.html"
            if not tgt.exists():
                bad.append(f"{p.relative_to(out)} → {u}")
            elif anc and tgt.suffix == ".html" and anc[1:] not in ids.get(tgt, set()):
                bad.append(f"{p.relative_to(out)} → {u}{anc} (ancre)")
    if bad:
        fail("liens internes cassés :\n  " + "\n  ".join(sorted(set(bad))[:40]))

MOTS_INTERDITS = ["généré par", "genere par", "intelligence artificielle", "chatgpt", "openai", "enriched_by", "raw_response"]
_extra = ROOT / "_interne" / "mots-interdits.txt"   # liste locale complémentaire, non versionnée
if _extra.exists():
    MOTS_INTERDITS += [w.strip().lower() for w in _extra.read_text(encoding="utf-8").splitlines() if w.strip()]

def verifier_provenance(out):
    for p in list(out.rglob("*.html")) + list(out.rglob("*.json")) + list(out.rglob("*.csv")):
        t = p.read_text(encoding="utf-8").lower()
        for w in MOTS_INTERDITS:
            if w in t:
                fail(f"{p.relative_to(out)} contient « {w} »")

# ---------------------------------------------------------------- build
def main():
    fiches = charger()
    DOSSIERS[:] = charger_dossiers({f["uid"] for f in fiches})
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ASSETS, OUT / "assets", ignore=shutil.ignore_patterns("map.json", "cards-src"))
    (OUT / "assets" / "land.svg").write_text(land_svg_file(), encoding="utf-8")
    (OUT / "assets" / "fp.js").write_text(fp_js(), encoding="utf-8")
    def w(rel, txt, lang="fr"):
        p = OUT / (rel if lang == "fr" else f"{lang}/{rel}")
        p.parent.mkdir(parents=True, exist_ok=True)
        if rel.endswith(".html") and lang != "fr":
            txt = localize(txt)
        p.write_text(txt, encoding="utf-8")
    pages = ["/", "/comparer/", "/cadre/", "/dossiers/", "/pays/"]
    base_fiches = fiches
    for lang in i18n.LANGS:
        i18n.set_lang(lang, base_fiches)
        fiches = overlay(base_fiches)
        lw = lambda rel, txt, lang=lang: w(rel, txt, lang)
        if lang != "fr":
            (OUT / "assets" / f"fp-{lang}.js").write_text(fp_js(), encoding="utf-8")
        lw("index.html", index_html(fiches))
        lw("comparer/index.html", comparer_html(fiches))
        lw("cadre/index.html", cadre_html(fiches))
        lw("pays/index.html", pays_index_html(fiches))
        lw("dossiers/index.html", dossiers_index_html(DOSSIERS))
        fpu = {f["uid"]: f for f in fiches}
        for d in DOSSIERS:
            lw(f"dossiers/{d['slug']}/index.html", dossier_html(d, fpu))
            if lang == "fr": pages.append(f"/dossiers/{d['slug']}/")
        for p in sorted(PAGES.glob("*.md")):
            lw(f"{p.stem}/index.html", md_page(p.stem, fiches))
            if lang == "fr": pages.append(f"/{p.stem}/")
        for f in fiches:
            lw(f"c/{f['uid']}/index.html", fiche_html(f))
        for nom, fs in par_pays(fiches).items():
            lw(f"pays/{slug_pays(nom)}/index.html", pays_html(nom, fs, fpu))
            if lang == "fr": pages.append(f"/pays/{slug_pays(nom)}/")
        lw("404.html", page404())
    i18n.set_lang("fr")
    fiches = base_fiches
    pub = [{k: f.get(k) for k in PUBLIC_KEYS + ["degre", "force_onu", "niveau_reconnaissance", "date_maj"]} for f in fiches]
    w("donnees/communautes.json", json.dumps({"licence": "CC BY-NC-SA 4.0", "auteur": "Cedric Mabilotte",
                                              "genere_le": TODAY, "cadre": BASE + "/cadre/", "fiches": pub}, ensure_ascii=False, indent=1))
    w("donnees/communautes.csv", export_csv(fiches))
    for t in sorted((ROOT / "data" / "tables").glob("*.csv")):
        w("donnees/" + t.name, t.read_text(encoding="utf-8"))
    w("flux.xml", feed(fiches))
    w("sitemap.xml", sitemap(fiches, pages))
    w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    w(".nojekyll", "")
    verifier_liens(OUT)
    verifier_provenance(OUT)
    missing = [f["uid"] for f in fiches if not (OUT / "assets" / "cards" / f"{f['uid']}.jpg").exists()]
    if missing:
        print(f"attention : {len(missing)} vignette(s) de partage manquante(s) — lancer scripts/social_cards.py", file=sys.stderr)
    print(f"ok : {len(fiches)} fiches, {len(pages)} pages → {OUT}")

if __name__ == "__main__":
    main()
