#!/usr/bin/env python3
"""Dépôt incrémental de site/ sur Gandi Simple Hosting (SFTP).
Usage : python3 scripts/deployer_gandi.py <fqdn> [--simuler] [--forcer]
Un manifeste (sha1 de chaque fichier) est gardé dans /vhosts/<fqdn>/deploiement-manifeste.json, hors du site publié.
Seuls les fichiers nouveaux ou modifiés sont envoyés (4 sessions SFTP en parallèle) ; les fichiers disparus sont supprimés.
Le manifeste n'est réécrit qu'après un dépôt vérifié : en cas d'échec, la prochaine passe renvoie ce qui manque."""
import hashlib, json, os, random, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
INSTANCE = "cebe488a-38bf-11ec-bef2-00163e9db362"
HOST = "sftp.sd6.gpaas.net"
KEY = os.environ.get("SSH_KEY", str(Path.home() / ".ssh" / "id_freechi_rsa"))
SRC = Path(__file__).resolve().parent.parent / "site"
PAR = 4
def sftp(batch, cwd=None, check=True):
    cmd = ["sftp", "-4", "-q", "-i", KEY, "-o", "StrictHostKeyChecking=no", "-o", "BatchMode=yes", "-b", "-", f"{INSTANCE}@{HOST}"]
    r = subprocess.run(cmd, input=batch, text=True, capture_output=True)
    if check and r.returncode:
        raise RuntimeError(r.stderr.strip()[-400:] or "sftp a échoué")
    return r
def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        sys.exit(__doc__)
    fqdn = args[0]; simuler = "--simuler" in args; forcer = "--forcer" in args
    if not (SRC / "index.html").exists():
        sys.exit("site/ absent : lancer generate_site.py")
    root = f"/vhosts/{fqdn}"; man_path = f"{root}/deploiement-manifeste.json"
    local = {}
    for p in sorted(SRC.rglob("*")):
        if p.is_file():
            local[p.relative_to(SRC).as_posix()] = hashlib.sha1(p.read_bytes()).hexdigest()
    remote = {}
    if not forcer:
        with tempfile.TemporaryDirectory() as t:
            r = sftp(f"get {man_path} {t}/m.json\n", check=False)
            if (Path(t) / "m.json").exists():
                remote = json.loads((Path(t) / "m.json").read_text())
    à_envoyer = [f for f, h in local.items() if remote.get(f) != h]
    à_retirer = [f for f in remote if f not in local]
    print(f"{len(local)} fichiers locaux, {len(à_envoyer)} à envoyer, {len(à_retirer)} à retirer (manifeste distant : {len(remote)})")
    if simuler:
        return
    if à_envoyer:
        dirs = sorted({str(Path(f).parent) for f in à_envoyer if str(Path(f).parent) != "."}, key=lambda d: d.count("/"))
        parents = set()
        for d in dirs:
            parts = d.split("/")
            for i in range(1, len(parts) + 1):
                parents.add("/".join(parts[:i]))
        sftp("".join(f"-mkdir {root}/htdocs/{d}\n" for d in sorted(parents, key=lambda d: d.count("/"))), check=False)
        lots = [à_envoyer[i::PAR] for i in range(PAR)]
        def envoyer(lot):
            sftp("".join(f'put "{SRC / f}" "{root}/htdocs/{f}"\n' for f in lot))
            return len(lot)
        with ThreadPoolExecutor(PAR) as ex:
            n = sum(ex.map(envoyer, [l for l in lots if l]))
        print(f"{n} fichiers envoyés")
        # Contrôle : taille distante d'un échantillon de 25 fichiers envoyés.
        ech = random.sample(à_envoyer, min(25, len(à_envoyer)))
        for f in ech:
            out = sftp(f"ls -l {root}/htdocs/{f}\n", check=False).stdout
            taille = next((l.split()[4] for l in out.splitlines() if l.endswith(Path(f).name) and not l.startswith("sftp>")), None)
            if taille != str((SRC / f).stat().st_size):
                sys.exit(f"ÉCART sur {f} : distant={taille} local={(SRC / f).stat().st_size} — manifeste non mis à jour")
        print(f"échantillon de {len(ech)} fichiers vérifié (taille)")
    if à_retirer:
        sftp("".join(f"-rm {root}/htdocs/{f}\n" for f in à_retirer))
        print(f"{len(à_retirer)} fichiers retirés")
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "m.json").write_text(json.dumps(local))
        sftp(f"put {t}/m.json {man_path}\n")
    try:
        code = urllib.request.urlopen(f"https://{fqdn}/", timeout=20).status
    except Exception as e:
        code = f"erreur {e}"
    print(f"manifeste mis à jour ; https://{fqdn}/ → {code}")
if __name__ == "__main__":
    main()
