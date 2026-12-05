# Décisions de cedric du 2026-12-05 (qualification avant la nuit)

Source : échange du 2026-12-05 dans la conversation du projet. Les points marqués [À CONFIRMER] attendent un mot de cedric.

## 1. Sensibilité
- Coordonnées arrondies à 1° pour les fiches de peuples isolés ou en conflit signalées par l'audit (8 fiches : baduy-kanekes, jlumaltik-candelaria, reserves-autochtones-piaci-perou, mendha-lekha, tagaeri-taromenane-equateur, reserves-tribales-andaman-nicobar, droits-habitat-pvtg-inde, hadzabe-tanzanie).
- Les noms de personnes vivantes sont gardés quand la source publique est citée et datée (pas de retrait du nom de Daria Egereva).
- Les noms de lieux dans le texte ne sont pas modifiés ; les agents n'en ajoutent aucun. [À CONFIRMER : lecture de « coordonnées seulement »]
- Relecture directe de tagaeri-taromenane-equateur et reserves-tribales-andaman-nicobar avant la nuit.

## 2. Valeurs
- Alaska, consultation : `reconnu` → `partiel` (décret 13175, section 10 : aucun droit opposable). [À CONFIRMER : même valeur pour communaute-metlakatla-annette, nation-cherokee, nations-tribales-etats-unis, navajo-dine, qui citent le même décret avec la même note]
- Michoacán : consentement `non_etabli` → `partiel` ; consultation `reconnu` → `partiel` (décision du 2026-12-04 : le consentement inclut la consultation).
- Macao et Tyrol du Sud : consentement `non_etabli` → `partiel`. Écosse : reste `partiel` pour les deux, avec « à confirmer ».
- Autres incertains de `_build/qualite-fr/fiab/a-arbitrer.md`, Salomon, Afrique du Sud : valeur laissée, « à confirmer » ajouté dans `fiabilite.non_confirme`, rien d'affiché de plus.
- Chaque valeur modifiée porte une note et une source ; le rapport du matin donne les changements de degré.

## 3. Sources bloquées
- Contournement raisonnable : Chrome de cedric, autre version officielle du même texte, base internationale. Jamais de défi anti-robot passé, de faux navigateur ni de proxy. Source qui résiste : reste « à confirmer ».

## 4. Identifiants des grains (étape A)
- Identifiant opaque attribué une fois, stocké dans la fiche, jamais recalculé ; lien lisible (`#c-1996-constitution`) en alias d'affichage.
- Essai sur trois fiches relues par cedric, puis généralisation. Test qui échoue si un identifiant disparaît ou change entre deux commits.

## 5. Nuit
- Conversation du projet, ordinateur allumé et éveillé. Branche de nuit dédiée.
- Publication après chaque lot par `scripts/pousser.sh` si les garde-fous passent, contrôle par `curl`.
- Arrêt : build en échec, plus de 8 changements de valeur de droit dans un lot, modification d'une fiche du fichier de sensibilité hors règle ci-dessus, disque sous 5 Go, agent hors consigne.
- Rapport du matin : document Claude Docs annotable dans l'interface.
- La scission du consentement (drapeau `ATLAS_CONSULTATION`, 39 fiches migrées) n'est pas touchée : la nuit ne change que des valeurs.
