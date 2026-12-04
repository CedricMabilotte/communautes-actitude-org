# Cadre de catégorisation — peuples.actitude.org

Version 2 — 2026-10-01 : le critère d'entrée s'ouvre aux reconnaissances nationales et régionales ; ajout des chiffres (lieux, villages, surface, population). Version 1.1 — 2026-09-30 (libellés affichés, base territoriale/personnelle, force de la reconnaissance ONU, règle du degré). Ce cadre fixe ce qu'on range, comment on le range, et ce qu'on refuse de conclure.

## 0. Critère d'entrée (périmètre) — v2

Une communauté entre dans l'atlas si les DEUX conditions sont remplies :

1. **Reconnaissance officielle**, à au moins un de ces niveaux :
   - **ONU** : un mécanisme de la liste §2 la vise nommément, ou vise la catégorie à laquelle son État l'a rattachée ;
   - **régional** : Commission ou Cour africaine, Cour ou Commission interaméricaine, Conseil de l'Europe (Convention-cadre pour la protection des minorités nationales, Charte des langues), Union européenne ;
   - **national** : l'État la reconnaît nommément (constitution, loi, décret, liste officielle comme les « Scheduled Tribes » en Inde, registre des peuples autochtones) ou lui délimite un territoire, une institution ou un statut.
2. **Droits spécifiques d'autogestion ou d'autodétermination** attribués à la communauté en tant que collectif par un instrument juridique national ou infranational en vigueur : au moins un droit de la grille §3 au niveau « reconnu » ou « partiel ».

Le niveau de reconnaissance le plus haut est calculé et affiché (`niveau_reconnaissance` : onu / regional / national). Les États non membres de l'ONU (Taïwan) entrent par le niveau national.

Exclus : autonomies purement administratives sans sujet collectif, mouvements sans instrument juridique, États souverains, groupes reconnus sans aucun droit collectif (ex. Aïnous du Japon, loi de 2019).

Cas limites assumés : un territoire non autonome inscrit à la liste de l'ONU entre même si le droit de la puissance administrante est pauvre ; l'effectivité est alors notée à part.

## 0 bis. Chiffres

`population` (avec `perimetre` : qui est compté), `lieux` (nombre et unité : communes, réserves, resguardos, terres indigènes, conseils…), `villages` (nombre de villages ou de localités habitées dans la zone concernée, avec `perimetre`), `surface_km2` (avec `perimetre`). Chaque chiffre porte son année et sa source ; sans source, `valeur: null`. Les chiffres ne se comparent pas entre fiches sans lire le périmètre.

## 0 ter. Fiches agrégées par régime — v3 (2026-10-01)

Un régime national qui confère des droits de gestion ou d'autonomie à de nombreux sites (forêts communautaires du Népal, conservancies de Namibie, domaines ancestraux des Philippines, réserves communautaires de l'Inde) fait l'objet d'UNE fiche agrégée : `uid` du régime, `lieux` = nombre de sites, et si possible un tableau `data/tables/<uid>.csv` (une ligne par site : nom, subdivision, surface_km2, annee, source_url). Le sujet collectif est l'ensemble des communautés titulaires du régime. Un site particulier n'a sa propre fiche que s'il a un régime propre ou une documentation qui change la lecture (ex. Mendha-Lekha). Le critère §0 s'applique : reconnaissance nationale nommée + au moins un droit collectif reconnu ou partiel.

## 1. Types de communautés (`type`) — un seul type principal, `types_secondaires` possibles

| clé | libellé | fondement |
|---|---|---|
| `peuple_autochtone` | Peuple autochtone | DNUDPA 2007, Convention OIT 169 |
| `peuple_tribal` | Peuple tribal ou coutumier | Convention OIT 169 art. 1(a) |
| `minorite_nationale` | Minorité nationale, ethnique, linguistique ou religieuse | Pacte DCP art. 27, Déclaration ONU 1992 |
| `communaute_afrodescendante` | Communauté afrodescendante traditionnelle | Décennie internationale des personnes d'ascendance africaine, OIT 169 (peuple tribal) |
| `peuple_territoire_non_autonome` | Peuple d'un territoire non autonome | Charte art. 73, résolution 1514 (XV), liste du Comité spécial de la décolonisation |
| `peuple_libre_association` | Peuple d'un État en libre association | Résolution 1541 (XV) principe VII |
| `collectivite_insulaire_ou_regionale` | Population d'une région autonome à statut international | règlement international (SDN, traité) ou suivi onusien |
| `communaute_locale` | Communauté locale ou villageoise (sans désignation ethnique) | Convention sur la diversité biologique art. 8 j (« communautés autochtones et locales »), Déclaration sur les droits des paysans 2018 |
| `collectivite_autonome` | Population d'une collectivité autonome sans désignation ethnique (île, montagne, commune à statut spécial) | droit national ; Pacte DCP art. 1 seulement si un organe de l'ONU l'a dit |

## 2. Reconnaissance dans le système ONU (`reconnaissance_onu[].mecanisme`)

| clé | libellé |
|---|---|
| `liste_tna` | Inscrit sur la liste des territoires non autonomes (C-24) |
| `dnudpa` | État ayant voté/rallié la DNUDPA et reconnaissant ce peuple comme autochtone |
| `oit_169` | Convention OIT 169 ratifiée par l'État |
| `rapporteur_special` | Rapport ou communication du Rapporteur spécial sur les droits des peuples autochtones |
| `organe_traite` | Observations d'un organe de traité (CERD, CDH, CDESC) nommant la communauté |
| `instance_permanente` | Instance permanente / MEDPA (EMRIP) : participation ou étude nommant la communauté |
| `forum_minorites` | Forum sur les questions relatives aux minorités / Déclaration 1992 |
| `accord_sous_egide` | Accord de paix ou règlement conclu sous égide ou suivi de l'ONU (ou SDN) |
| `mission_onu` | Mission ou opération de l'ONU liée au statut (ex. MINURSO, MONUB) |
| `cdb_8j` | Document de la CDB (rapport national, décision de la COP) nommant le régime ou la communauté — pas la seule ratification |
| `registre_apac` | Inscription au registre ICCA / base WDPA du PNUE-WCMC comme aire gouvernée par la communauté |
| `undrop` | Déclaration des Nations unies sur les droits des paysans (2018), si l'État l'a votée et qu'un document onusien vise le régime |

Chaque entrée : `{mecanisme, detail, annee, source}` — `source` est une URL onusienne (un.org, ohchr.org, ilo.org, undocs.org) chaque fois que possible.

## 3. Grille des droits (`droits`) — 13 droits, valeur parmi `reconnu` / `partiel` / `conteste` / `non_etabli` / `non_applicable`

`reconnu` = inscrit dans un instrument juridique national en vigueur et appliqué ; `partiel` = inscrit avec limites fortes (portée, tutelle, domaines restreints) ; `conteste` = inscrit mais suspendu, révoqué, non appliqué ou attaqué en justice ; `non_etabli` = on n'a pas trouvé de source qui l'établisse (état honnête, pas un « non ») ; `non_applicable` = sans objet.

| clé | droit | question posée |
|---|---|---|
| `autogouvernement` | Institutions propres | Existe-t-il une assemblée ou un gouvernement élu ou coutumier propre, reconnu par l'État ? |
| `pouvoir_normatif` | Pouvoir normatif | Ces institutions édictent-elles des normes obligatoires (lois de pays, droit coutumier reconnu) ? |
| `justice_propre` | Justice propre | Existe-t-il une juridiction propre ou une reconnaissance de la justice coutumière ? |
| `terres` | Terres et territoire | Propriété ou maîtrise collective des terres, inaliénabilité ? |
| `ressources` | Ressources naturelles | Contrôle ou partage des ressources (sous-sol, eau, forêts, pêche) ? |
| `consultation` | Être consulté | Obligation de consulter la communauté, ou son organe, avant une mesure ou un projet qui la touche ? |
| `consentement` | Donner son accord | Accord libre, préalable et éclairé exigé avant la mesure, ou droit de veto ? |
| `langue` | Langue | Langue officielle ou co-officielle sur le territoire ? |
| `education` | Éducation | Système éducatif propre ou maîtrisé ? |
| `fiscalite` | Fiscalité et budget | Pouvoir fiscal ou budget propre garanti ? |
| `representation` | Représentation garantie | Sièges réservés ou représentation garantie au niveau de l'État ? |
| `statut_personnel` | Citoyenneté ou statut propre | Citoyenneté locale, droit de domicile, statut civil coutumier ? |
| `autodetermination_externe` | Autodétermination externe | Référendum d'indépendance ou droit de sécession prévu par un texte ? |

Chaque droit : `{valeur, note, source}`. `note` = une phrase factuelle qui cite l'instrument (article, année).

## 3 bis. Communautés confessionnelles et statut personnel (règle du 2026-10-05)

- Un tribunal réservé aux membres d'une communauté (statut personnel, successions) compte comme `justice_propre` = « partiel », même si ses juges sont nommés et rémunérés par l'État ; « reconnu » seulement si la communauté désigne elle-même ses juges.
- Le statut personnel seul (droit applicable sans institution propre) ne suffit pas à entrer dans l'atlas ; des sièges réservés seuls non plus ; un organe consultatif non plus.
- Une institution confessionnelle reconnue par la loi (conseil, assemblée, gestion de biens de mainmorte ou waqf) compte comme `autogouvernement` « partiel ».

## 3 ter. Cas limites, rendus explicites (2026-12-04)
Règles appliquées pendant le chantier qualité du 2026-12-04, jusqu'ici implicites. Chacune a été lue sur des cas réels ; les cas encore ouverts sont listés à la fin.
**Appliquées**
- **Consultation (`consultation`).** `reconnu` : un texte oblige à consulter la communauté ou son organe sur les mesures et projets qui la touchent, en général. `partiel` : l'obligation est limitée à un secteur ou à des cas précis, ou elle passe par un organe consultatif de la communauté ou de la région, dont l'avis est rendu sans effet obligatoire. `conteste` : l'obligation est inscrite mais sa mise en œuvre est contestée. Un organe qui ne fait que donner un avis à l'État, sans lien avec la communauté, reste `non_etabli`.
- **Consentement (`consentement`).** `reconnu` : un accord est requis avant la mesure, ou un droit de veto existe. `partiel` : l'accord est requis seulement pour un objet ou un cas limité (limites du territoire, un type de contrat, une réinstallation). Une consultation, même obligatoire, ne donne jamais de consentement.
- **Le consentement inclut la consultation** (décision du 2026-12-04). Quand l'accord de la communauté est exigé, `consultation` reçoit la même valeur et cite le texte qui prévoit l'information ou la réunion préalable.
- **Vetos sur le statut.** L'accord exigé pour modifier le statut d'autonomie (Catalogne, Åland, Navarre, Curaçao, minorités de Slovénie…) reste classé en `consentement`, sans remplir `consultation`. Cas à rouvrir : rubrique à part ou sortie du cadran.
- **Avis d'organes institutionnels.** L'avis d'une assemblée ou d'un conseil de la communauté ou de la région (Sicile, Sardaigne, Jura bernois) compte comme `consultation`, au cas par cas.
- **Droit inscrit mais non appliqué.** `conteste`, jamais `non_etabli` : le texte existe, c'est son application qui manque. Ne pas mêler les deux.
- **Droit qui n'a pas d'objet dans le régime.** `non_applicable` quand le régime ne porte que sur une ressource ou un lieu (forêt communautaire, zone de pêche, réserve) et qu'un droit de la grille n'a pas de sens pour lui : langue, éducation, statut personnel, autodétermination externe. Ce n'est pas un jugement sur l'État : un régime de gestion forestière n'a pas à avoir de langue.
- **Organe consultatif seul.** Il ne fait ni `autogouvernement` ni `pouvoir_normatif` (cf. §0).
- **Tutelle.** Un pouvoir exercé sous approbation préalable de l'État est `partiel`, pas `reconnu`, même si le texte l'appelle « autonomie ».
- **Nomination par l'État.** Des juges ou des responsables nommés par l'État sur simple proposition de la communauté ne font pas `justice_propre` ou `autogouvernement` « reconnu » : `partiel` au mieux, `non_etabli` si la région ne fait que proposer.
- **Rapport remis par l'État lui-même.** Il ne compte pas comme reconnaissance ONU ou régionale (`reconnaissance_*`) ; il se range dans `sources`.
- **Datation de l'effectivité.** « État au <date> » ne s'écrit que sur une source datée ; sinon « au <date de la source> » ou « suite non vérifiée ».
- **Champ `source`.** Une URL ou une liste d'URL (décision du 2026-12-04). Un fait qui s'appuie sur deux textes cite les deux.
**Décidé, pas encore appliqué**
- **Scission du consentement** (décision du 2026-12-04) : en cours. Code prêt (drapeau `ATLAS_CONSULTATION=1`), échantillon de 39 fiches migré ; reste le reste des fiches, les traductions des libellés, puis la bascule du drapeau.
**Ouverts (à arbitrer)**
- Les « Sixth Schedule » indiennes : `pouvoir_normatif` et `justice_propre` « reconnu » pour tous les conseils, ou graduer.
- L'éducation des communautés autonomes espagnoles (Aragon et sept autres fiches codées `reconnu`).
- Le `type: minorite_nationale` pour les quatorze fiches éthiopiennes.
- L'harmonisation de `statut_personnel` entre fiches sœurs (Paraguay et mennonites, Zambie, Zimbabwe, Ghana).
## 4. Degré d'autonomie — CALCULÉ, jamais saisi

Calculé par `scripts/generate_site.py` (fonction `degre`). Seules les valeurs `reconnu` et `partiel` comptent. Première condition remplie, de haut en bas :

- **5 — Autodétermination ouverte** : `autodetermination_externe` reconnu ou partiel.
- **4 — Autonomie législative** : `autogouvernement` reconnu ET `pouvoir_normatif` reconnu.
- **3 — Autogouvernement** : `autogouvernement` ≥ partiel ET (`pouvoir_normatif` ≥ partiel OU `justice_propre` ≥ partiel).
- **2 — Gestion propre** : `autogouvernement` ≥ partiel OU `terres` ≥ partiel.
- **1 — Participation** : au moins un autre droit ≥ partiel.
- **0 — Aucun droit établi**.

Le degré mesure ce que dit le droit, pas ce qui se passe. L'écart se lit dans `effectivite`.

## 4 bis. Libellés publics

`reconnu` → « Inscrit dans un texte » ; `partiel` → « Partiel » ; `conteste` → « Remis en cause » ; `non_etabli` → « Aucune source trouvée » ; effectivité `non_etablie` → « Inconnue ». « Autogestion » évité (sens historique) → « gestion propre ».

## 4 ter. Base (`base`)

`territoriale` / `personnelle` / `mixte` — indépendante du degré (autonomies non territoriales : parlements sámi, communautés nationales de Slovénie).

## 4 quater. Force de la reconnaissance ONU — calculée depuis `mecanisme`

contraignant : `liste_tna`, `oit_169`, `accord_sous_egide`, `mission_onu` ; déclaratif : `dnudpa`, `forum_minorites`, `cdb_8j`, `undrop` ; mention : `rapporteur_special`, `organe_traite`, `instance_permanente`, `registre_apac`.

## 5. Effectivité (`effectivite`) — saisie, sourcée

`effective` / `partielle` / `contestee` / `non_etablie` + `note` (qui cite un rapport ONU, une décision de justice ou une source indépendante).

## 6. Bases nationales (`base_nationale[].nature`)

`constitution`, `loi_organique`, `statut_autonomie`, `loi`, `traite`, `accord_revendication`, `accord_paix`, `jurisprudence`, `coutume_reconnue`.

## 7. Régions (`region`) — géoschéma M49 de l'ONU, niveau 1 en français

`afrique`, `ameriques`, `asie`, `europe`, `oceanie`.

## 8. Ce que le cadre ne dit pas

- Le degré ne classe pas des peuples : il décrit des textes.
- « Non établi » veut dire « pas de source trouvée », jamais « n'existe pas ».
- Un peuple réparti sur plusieurs États a une fiche par régime juridique quand les régimes diffèrent (ex. Sámi de Norvège, de Finlande).
- Le nom de la fiche suit l'usage de la communauté (endonyme) quand il est attesté, le nom administratif vient ensuite.
