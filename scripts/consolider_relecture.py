#!/usr/bin/env python3
"""Consolide les rapports de relecture _build/qualite-fr/lotNN.yml en une table unique.
Sortie : _build/qualite-fr/consolide.jsonl (une proposition normalisée par ligne) et un résumé chiffré sur stdout.
Lecture seule sur data/."""
import glob, json, re, collections, yaml

def norm(p, lot):
    g = p.get("grain") or (p.get("uid", "?") + "/" + str(p.get("champ", "?")))
    uid = g.split("/")[0]
    return {"lot": lot, "uid": uid, "grain": g, "defaut": p.get("defaut") or p.get("type_defaut") or "?",
            "gravite": p.get("gravite", "?"), "probleme": (p.get("probleme") or "").strip(),
            "extrait": p.get("extrait"), "proposition": p.get("proposition"), "verifie_source": p.get("verifie_source")}

def main():
    rows = []
    for f in sorted(glob.glob("_build/qualite-fr/lot[0-9][0-9].yml")):
        lot = int(re.search(r"lot(\d\d)", f).group(1))
        d = yaml.safe_load(open(f, encoding="utf-8"))
        for p in d.get("propositions") or []:
            if isinstance(p, dict):
                rows.append(norm(p, lot))
    with open("_build/qualite-fr/consolide.jsonl", "w", encoding="utf-8") as o:
        for r in rows:
            o.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(rows), "propositions,", len({r["uid"] for r in rows}), "fiches concernées")
    print("gravité :", dict(collections.Counter(r["gravite"] for r in rows)))
    print("défaut :", dict(collections.Counter(r["defaut"] for r in rows)))
    types = collections.Counter(r["grain"].split("/")[1] if "/" in r["grain"] else "?" for r in rows)
    print("par type de grain :", dict(types.most_common(10)))
    droits = collections.Counter(r["grain"].split("/")[2] for r in rows if r["grain"].count("/") >= 2 and r["grain"].split("/")[1] == "droits")
    print("droits les plus touchés :", dict(droits.most_common(12)))
    par_fiche = collections.Counter(r["uid"] for r in rows)
    print("fiches avec >= 8 propositions :", sum(1 for v in par_fiche.values() if v >= 8))

if __name__ == "__main__":
    main()
