"""Écrit data/i18n/<lang>/resumes.lock.yml : empreinte du résumé français auquel chaque traduction correspond.
À lancer après avoir relu/ingéré des traductions. Si le français change ensuite, la traduction est écartée (repli sur le français)."""
import sys, yaml
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import generate_site as g, i18n
fr = {f["uid"]: f["resume"] for f in g.charger()}
for lang in i18n.LANGS[1:]:
    base = g.ROOT / "data" / "i18n" / lang
    tr = {}
    for p in sorted((base / "resumes").glob("chunk*.yml")):
        tr.update(yaml.safe_load(p.read_text(encoding="utf-8")) or {})
    lock = {u: i18n.sha(fr[u]) for u in tr if u in fr}
    (base / "resumes.lock.yml").write_text(yaml.safe_dump(lock, allow_unicode=True, sort_keys=True), encoding="utf-8")
    print(lang, len(tr), "traductions,", len(lock), "verrouillées,", len(set(fr) - set(tr)), "sans traduction")
