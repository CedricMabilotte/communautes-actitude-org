# Plan de la nuit du 2026-12-04 : reprise possible par toute session

Échéance : 2026-12-04 12:00 (Europe/Paris). Hypothèse : « demain 12 h » dit à 01 h 27 = ce midi.
Branche de travail : qualite-fr (jamais main). Rien n'est publié, rien n'est supprimé. État vivant : _build/qualite-fr/ETAT.md (battement de cœur en tête). Décisions : docs/chantier/2026-12-04-nuit.md. Consigne des lecteurs : _build/qualite-fr/consigne-lecteur.md.

## Phases (idempotentes : un lot est fait si _build/qualite-fr/lotNN.yml existe et contient un résumé chiffré)
- A1 Relecture du français : lots 01 à 25 (25 fiches chacun, listes dans _build/qualite-fr/lots/). 7 lecteurs au plus en parallèle. Relancer tout lot sans rapport.
- A2 Seconde lecture indépendante : seulement les grains de type droit/effectivité signalés « valeur » ou « source » en A1, regroupés par lot de 25 fiches, par un lecteur qui ne voit pas le premier rapport. Divergences = liste d'arbitrage.
- A3 Application sur qualite-fr : un agent par lot applique les propositions « sure » (et les « probable » confirmées par A2) en éditant data/communautes/*.yml à la main, avec yaml valide, puis python3 scripts/generate_site.py doit réussir. Un commit par lot. Les « probable » non confirmées et les « a_verifier » vont dans _build/qualite-fr/arbitrage.yml, jamais appliquées.
- A4 Correctif unique du générateur pour insécables (%, unités, milliers, n°, art.). Commit séparé.
- A5 Retraduction : les résumés français modifiés font périmer resumes.lock.yml ; retraduire seulement ceux-là, quatre langues, en suivant les glossaires brouillons (data/i18n/<l>/glossaire-brouillon.yml, à créer depuis _build/relecture/*.md) ; marquer ces glossaires « non validés ».
- A6 Contrôle : build complet sur qualite-fr, diff des pages (nombre de fichiers, liens cassés), liste des fiches modifiées.
- B Banc d'essai : 40 fiches choisies pour couvrir les types et les régions ; tester 3 grilles candidates comme hypothèses (droits : UNDRIP/OIT 169 ; autonomie : indice d'autorité régionale ; règles de gestion : grammaire institutionnelle d'Ostrom). Pour chaque fiche et grille, remplir les cases avec source ou « non déterminable » ; mesurer le taux de remplissage et les cas qui résistent. Rapport _build/qualite-fr/banc-essai.md. Statut de tout : émergent.
- C Pilotes : glossaire des notions juridiques et schéma de gouvernance (Mermaid/SVG sobre) pour 3 pays pilotes, dans _build/qualite-fr/pilotes/, non branchés au site.
- Z Rapport final avant 12:00 : synthèse chiffrée, listes d'arbitrage, créée comme document Claude Docs (annotable dans l'interface) et copie dans docs/chantier/RAPPORT.md.

## Garde-fous
Pas de push vers main, pas de déploiement, pas d'écriture hors du dépôt, pas de suppression. vieuxpc ne déploie que main : ne pas y toucher. Aucune mention d'IA dans les contenus. Si un build échoue après une application, annuler ce commit (git revert) et classer le lot en arbitrage. Disque : arrêter si moins de 5 Go libres.

## Latitude donnée par Cedric (2026-12-04, en cours de nuit)
« N'hésite pas à adapter les itérations afin de garantir la qualité. Si tu dois prendre plus de temps sur une étape, ou refaire un passage, pas de problème, décide au mieux. » Midi est donc un objectif, pas une limite : la qualité prime. Toute modification du plan (étape allongée, passage refait, ordre changé) est notée ici avec sa raison.

## Journal des adaptations
- 2026-12-04 : les grains incluent maintenant reconnaissance_onu et reconnaissance_regionale (764 grains) après les lots 09 et 11. Un lexique des valeurs de la grille (reconnu, partiel, non_etabli, non_applicable, conteste, effective) sera rédigé avant A3, car les valeurs ne suivent pas de règle commune (consentement « partiel » alors que la note dit « aucun consentement »).
- 2026-12-04 02:30 : la grille avait déjà son lexique (docs/cadre.md §3 et §3 bis). Les lots 07, 08, 09 et 11 ont signalé « consentement partiel alors que la note dit simple consultation » comme valeur fausse (plus de 20 propositions) ; c'est une limite connue et assumée de la grille (case unique consultation + consentement, voir pages/ce-que-le-cadre-ne-dit-pas.md). Ces propositions sont reclassées « limite_grille », non appliquées. Idée d'amélioration à instruire : scinder la case en consultation / consentement libre, préalable et éclairé. Le lexique à rédiger devient un contrôle des valeurs contre docs/cadre.md, pas un nouveau lexique. Consigne des lecteurs complétée ; les lots 12 à 17 l'avaient déjà lue : leurs propositions de valeur seront refiltrées en A2.
- 2026-12-04 02:45 : même cas pour statut_personnel (lot 13) : le cadre inclut citoyenneté locale et droit de domicile ; reclassé limite_grille. Les notes qui expliquent la case au lieu de citer l'instrument restent à corriger (formulation).
- 2026-12-04 03:20 : « conteste » couvre aussi un droit inscrit mais non appliqué (cadre §3) ; reclassé limite_grille quand la note décrit une non-application (lot 15 : Bosnie-Herzégovine, Mongols, Nagari, Lausanne à refiltrer en A2).
