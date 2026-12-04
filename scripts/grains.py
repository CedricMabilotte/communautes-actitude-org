#!/usr/bin/env python3
"""Extrait les « grains » des fiches : une unité adressable par fait, avec sa valeur, sa note et sa source.
Sortie : _build/grains/grains.jsonl (une ligne JSON par grain). Lecture seule sur data/.
Identifiant : <uid>/<chemin>, ex. abkhazie-georgie/droits/autogouvernement (stable tant que la clé de la fiche l'est)."""
import glob, json, os, yaml

def grains(d):
    u = d["uid"]
    yield {"id": f"{u}/resume", "type": "resume", "texte": d.get("resume", ""), "source": None}
    for k in ("population", "lieux", "surface_km2", "villages"):
        v = d.get(k)
        if isinstance(v, dict):
            yield {"id": f"{u}/chiffres/{k}", "type": "chiffre", "valeur": v.get("valeur"), "unite": v.get("unite"),
                   "annee": v.get("annee"), "perimetre": v.get("perimetre"), "source": v.get("source")}
    for k, v in (d.get("droits") or {}).items():
        if isinstance(v, dict):
            yield {"id": f"{u}/droits/{k}", "type": "droit", "cle": k, "valeur": v.get("valeur"), "texte": v.get("note"), "source": v.get("source")}
    e = d.get("effectivite")
    if isinstance(e, dict):
        yield {"id": f"{u}/effectivite", "type": "effectivite", "valeur": e.get("valeur"), "texte": e.get("note"), "source": e.get("source")}
    for i, c in enumerate(d.get("chronologie") or []):
        if isinstance(c, dict):
            yield {"id": f"{u}/chronologie/{c.get('annee','?')}-{i}", "type": "evenement", "annee": c.get("annee"), "texte": c.get("evenement"), "source": c.get("source")}
    for i, b in enumerate(d.get("base_nationale") or []):
        if isinstance(b, dict):
            yield {"id": f"{u}/base_nationale/{i}", "type": "instrument", "texte": b.get("instrument"), "nature": b.get("nature"), "annee": b.get("annee"), "source": b.get("source")}
    for champ in ("reconnaissance_onu", "reconnaissance_regionale"):
        for i, r in enumerate(d.get(champ) or []):
            if isinstance(r, dict):
                yield {"id": f"{u}/{champ}/{i}", "type": "reconnaissance", "texte": json.dumps(r, ensure_ascii=False), "source": r.get("source") or r.get("url")}


def main():
    os.makedirs("_build/grains", exist_ok=True)
    n = 0
    with open("_build/grains/grains.jsonl", "w", encoding="utf-8") as out:
        for f in sorted(glob.glob("data/communautes/*.yml")):
            d = yaml.safe_load(open(f, encoding="utf-8"))
            for g in grains(d):
                g["uid"] = d["uid"]; g["nom"] = d.get("nom")
                out.write(json.dumps(g, ensure_ascii=False) + "\n"); n += 1
    print(n, "grains")

if __name__ == "__main__":
    main()
