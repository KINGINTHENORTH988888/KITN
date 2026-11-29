# KITN — Reprise d'audit et état vérifié
Date : 29 novembre 2026 (UTC)
Branche : `audit/kitn-quality-review-2026-11`
PR : #22 — ouverte, en brouillon, non fusionnée
Tête contrôlée : `e6de2b982a6fbce1dff29423597714549b1a6660`

## 1. Garde-fous
- Aucun merge, rebase, changement de `main` ou déploiement de production effectué.
- La collecte avec écriture n'a pas été déclenchée pendant cette reprise.
- Le job `collect-and-update` du workflow principal est resté `skipped` sur l'événement PR, conformément à sa condition.
- Aucun secret ni quota n'a été consulté ou modifié.
- Les solutions restent gratuites ; aucune dépense ni souscription n'a été effectuée.

## 2. État GitHub vérifié
- PR #22 : `open`, `draft=true`, `merged=false`, base `main`.
- 99 fichiers modifiés et 1 059 commits dans la PR au dernier état observé.
- Comparaison GitHub : branche d'audit en avance de 1 059 commits et en retard de 0 sur `main`.
- Tête exacte : `e6de2b982a6fbce1dff29423597714549b1a6660`.
- Trois workflows associés à cette tête sont terminés avec succès :
  - Tests — job `python-tests`.
  - HCP EMO Live Validation — job `validate-hcp-regional-pdf`.
  - KITN Veille Automatisée — job `validate-pull-request` réussi ; `collect-and-update` ignoré sur PR.
- Logs Tests : 259 tests Python réussis.
- Logs du workflow principal : 173 tests frontend réussis, build Vite réussi, build Astro réussi (6 pages), audit npm racine et audit npm Astro : 0 vulnérabilité connue chacun.
- Avertissements non bloquants observés : dépréciation de `punycode`, de `url.parse()` et avertissement des actions GitHub ciblant Node 20.

## 3. Contrôle des données sur la tête de branche
Les validations read-only du workflow principal confirment :
- 853 indicateurs nationaux dans `data/statistics.json`, tableau réel de 853 entrées, 0 sans pôle.
- Répartition par pôle : 842 économie/finances publiques ; 11 société/développement humain.
- Répartition par source : 828 Bank Al-Maghrib CKAN, 9 MEF DSBB, 8 HCP social 2026, 6 Banque mondiale, 2 Bank Al-Maghrib.
- 269 notices dans l'index documentaire ; 245 visibles après exclusion des dates futures ; 24 dates futures à vérifier.
- 342 séries régionales dans `data/regional-statistics.json`, snapshot généré le 27 novembre à 20:01:29 UTC.
- Les validateurs nationaux, régionaux et d'index, ainsi que les contrôles de synchronisation des miroirs, sont passés sur la tête PR.
- Les deux audits npm ont chacun rapporté zéro vulnérabilité connue.
- Le build Vite et le build Astro ont réussi.

Limites :
- Le connecteur GitHub n'a pas pu lire intégralement le grand fichier `data/statistics.json` dans cette session ; les nombres ci-dessus proviennent des logs CI et du validateur, pas d'une inspection manuelle exhaustive de chaque indicateur.
- La validation structurelle ne remplace pas la vérification sémantique de chaque série auprès de sa source officielle.
- Le rapport de santé de branche est un snapshot ancien et incomplet ; les validations read-only ne le régénèrent pas.

## 4. Sources activées : blocage consolidé confirmé
État de `data/sources.json` et `public/data/sources-health.json` :
- 64 sources configurées, 22 activées.
- Le rapport de santé publié sur la branche est daté du `2026-11-28T16:19:02Z`, et contient 20 lignes.
- Il manque exactement `alalam_ar` et `hcp_social_indicators_2026`.
- Agrégats de ce snapshot : 1 139 récupérés, 121 acceptés.
- 5 requêtes OpenAlex du rapport (et l'entrée policy) ont échoué en HTTP 429 ; MONIA en HTTP 403 ; HCP travail affiche zéro document exploitable ; MEF a 9 séries statistiques mais 0 document accepté ; BAM CKAN rapporte 1 021 récupérés / 36 documents acceptés dans ce snapshot. Ces compteurs documentaires ne doivent pas être confondus avec les séries statistiques validées dans les previews.

Preuves séparées du même workflow PR :
- Al Alam : flux RSS accessible, 20 entrées, 11 correspondances pertinentes.
- HCP Social 2026 : 8 indicateurs nationaux extraits, valeurs attendues confirmées, aucun avertissement.
- Ces validations sont read-only et ne produisent pas de lignes dans le rapport consolidé ; les deux identifiants restent donc absents du snapshot.
- La collecte de toutes les sources n'a pas été exécutée : ne pas déclarer les 22 sources actualisées.

## 5. Prévisualisation HCP/BAM live
Le workflow HCP EMO Live Validation a réussi :
- BAM CKAN : 1 048 séries candidates, 1 048 valides, 0 rejetée, 42 jeux de données ; une alerte concerne un fichier de répertoire d'implantations, non une série chronologique.
- MONIA : HTTP 403 du serveur officiel, explicitement conservé comme bloqué ; aucun contournement.
- HCP EMO : 8 éléments nationaux et 234 séries régionales ; aucune alerte d'extraction.
- HCP social 2026 : 8 indicateurs nationaux et 108 séries régionales.
- Ensemble régional combiné de prévisualisation : 342 séries.
- Frontend et build avec le jeu régional de prévisualisation : réussis.
- Les données de preview sont des artefacts de revue ; elles n'ont pas été publiées en production.

## 6. Analyse technique ciblée
- Le pipeline construit une ligne de santé pour chaque source activée parcourue ; les deux sources absentes du snapshot ne sont donc pas « ignorées » par une branche de dispatch. Le rapport est antérieur à l'ajout/à l'exécution de ces sources et doit être régénéré par le pipeline complet.
- Le dispatch explicite existe pour `rss_atom` (Al Alam) et `hcp_social_indicators_pdf` (HCP Social).
- Le validateur strict de santé compare les identifiants activés au rapport, vérifie les compteurs, statuts, timestamps et agrégats. Il ne fabrique aucune ligne.
- Le workflow sépare les validations PR en lecture seule de la collecte avec écriture. Sur PR, le job de collecte est volontairement ignoré.
- Ne pas modifier artificiellement l'horodatage ou ajouter de lignes de santé synthétiques pour faire passer le contrôle.

## 7. Actions restantes — ordre recommandé
1. Exécuter une collecte complète autorisée sur la branche de revue via le workflow manuel, uniquement après vérification visuelle du nom du workflow et de la branche sélectionnée. Le lancement par navigateur n'a pas été possible pendant cette session car le crédit du navigateur tiers était négatif ; aucun run de collecte n'a démarré.
2. Après une vraie collecte, vérifier 22 lignes, fraîcheur, agrégats et égalité exacte entre `data/sources-health.json` et `public/data/sources-health.json`.
3. Analyser les 22 diagnostics individuels et distinguer sources OK, warning et error.
4. OpenAlex : vérifier le secret gratuit `OPENALEX_API_KEY` côté propriétaire du dépôt, quota et pagination multi-pages ; ne jamais contourner les 429. Aucun secret n'a été lu ni changé pendant cet audit.
5. MONIA : obtenir un accès officiel autorisé ou une alternative officielle ; conserver le statut bloqué tant que le 403 persiste.
6. HCP marché du travail : valider en live la configuration à trois pages officielles.
7. BAM CKAN : échantillonner les classeurs et les séries candidates (définitions, unités, fréquence, périodes, provenance, doublons sémantiques et ressources non temporelles).
8. HCP EMO et HCP social : vérifier les indicateurs et séries par comparaison aux PDF/tableaux officiels, méthode et notes de comparabilité.
9. Banque mondiale et MEF : vérifier la collecte, les séries, les estimations modélisées et les notices documentaires.
10. Contrat de données : provenance, définitions, dates, unités, fraîcheur par série, valeurs manquantes, changements méthodologiques, migrations et synchronisation data/public.
11. Maroc en chiffres : réconcilier les 853 indicateurs, tester graphiques, périodes, filtres, comparaisons régionales et exports.
12. Six espaces : recette fonctionnelle, URLs directes, rechargement, recherche FR/AR, pagination, favoris, bibliothèque et recommandations.
13. Concours & opportunités : fiabilité du collecteur Emploi Public, exactitude des conditions officielles, qualification Administrateur Échelle 11 / IRAT / Commissaire DGSN, recherche FR/AR, échéances, liens et recette mobile.
14. UX et sécurité : navigateur desktop/mobile 360/390/768 px, RTL, clavier, lecteurs d'écran, focus, liens externes, XSS, imports JSON, stockage local, confidentialité et performance.
15. Administration/contributions : définir le périmètre et ne pas exposer de fonctions sensibles sans authentification, rôles et modération.
16. Cloudflare : confirmer le projet, la branche et la sortie Vite/Astro ; comparer preview et production, smoke tests, sauvegarde et rollback.
17. Revue complète du diff de PR #22, snapshots volumineux et stratégie de synchronisation ; fusion uniquement après autorisation explicite.
18. Exploitation durable : surveillance, alertes, quotas gratuits, snapshots, sauvegarde/restauration et documentation.

## 8. Progression
Estimation globale conservée à **54 %**. Aucun point ajouté pour la vérification des workflows, les validations déjà comptabilisées ou la documentation de cette reprise. Les données consolidées, les collecteurs bloqués/à confirmer, l'audit sémantique et la recette produit restent des chantiers majeurs.

**Règles permanentes :** gratuit, préserver le travail, pas de merge, pas de rebase et pas de production sans autorisation explicite.


## 9. Validation de la reprise documentaire — commit du 29 novembre
Tête mise à jour : `c88401dc41327413c35c44471f7f3f7cdc6d6c83`.

Après l'ajout du présent rapport, GitHub Actions a bien relancé les validations PR. Les trois workflows sont terminés avec succès :
- Tests — run 636, job `python-tests` : 259 tests Python réussis.
- KITN Veille Automatisée — run 793, job `validate-pull-request` : succès ; job `collect-and-update` : `skipped`, attendu sur PR.
- HCP EMO Live Validation — run 404, job `validate-hcp-regional-pdf` : succès.

Les logs de la tête `c88401d` confirment à nouveau :
- 173 tests frontend réussis.
- Build Vite réussi et build Astro : 6 pages.
- Zéro vulnérabilité connue dans chacun des deux audits npm.
- 853 indicateurs nationaux / 853 entrées, aucun sans pôle.
- 269 notices, dont 245 visibles et 24 dates futures à vérifier.
- Al Alam : 20 entrées RSS, 11 pertinentes.
- HCP social 2026 : 8 indicateurs extraits.
- Preview BAM CKAN : 1 048 séries valides sur 1 048 candidates ; MONIA reste bloqué en HTTP 403.

Cette nouvelle validation confirme que le rapport de continuité ne casse pas les contrôles existants. Elle ne constitue toujours pas une collecte complète : `collect-and-update` est resté ignoré, et le rapport de santé consolidé doit être régénéré par un vrai run de pipeline.

État PR après ce commit : toujours ouverte, brouillon, non fusionnée ; 100 fichiers modifiés et 1 060 commits au dernier état observé.


## 10. Reprise technique — validation des sources (29 novembre)

Deux contrôles supplémentaires ont été ajoutés au code, sans exécuter de collecte ni contacter les fournisseurs :

- `tests/test_enabled_source_dispatch.py` : vérifie que les 22 sources activées utilisent les 13 types de collecteurs attendus et que chaque source est routée vers sa fonction dédiée. Les appels réseau sont simulés.
- `pipeline/run_pipeline.py` : ajout de `_select_active_sources()`, appelé avant le début de la collecte. Le pipeline échoue explicitement si une source activée possède un `enabled` non booléen, un identifiant absent/vide ou un identifiant activé dupliqué. Les sources explicitement désactivées restent ignorées ; l'absence du champ `enabled` conserve le comportement historique (activée par défaut).
- `tests/test_source_config_validation.py` : six cas couvrent la configuration actuelle (22 sources), les types invalides, les identifiants absents/dupliqués, les sources désactivées et la valeur par défaut historique.

Commits :
- `34574d8bc9323c0c2fb13e738aa4a6bc103123e7` — test de dispatch des sources.
- `9968a765abf9c43b79f7bde9b0df1db4a401f4c8` — validation fail-fast de la configuration des sources.
- `8756f422ba7a54dbadc8b2e46c913c7932624316` — tests de validation de configuration.

**Statut de preuve :** les fichiers sont enregistrés sur la branche d'audit. Aucun run CI associé au HEAD le plus récent n'est visible à cette vérification ; les tests ajoutés ne sont donc pas déclarés réussis. Les trois workflows précédemment verts concernent le SHA `85377cd`, pas les commits ci-dessus. La collecte complète n'a pas été lancée et aucun rapport de santé n'a été régénéré.

**Progression globale : 54 % (inchangée)** tant que les nouveaux tests ne sont pas exécutés et que les chantiers fonctionnels ne sont pas validés.


## 11. Reprise fonctionnelle — Concours & opportunités (29 novembre)

Le périmètre demandé est désormais une rubrique de veille de recrutement, et non un espace de préparation pédagogique. Aucun parcours DGSN/IRAT, cours ou QCM ne doit être proposé dans cette rubrique.

Travaux enregistrés sur `audit/kitn-quality-review-2026-11` :

- Qualification conservatrice dans `pipeline/competition_matching.py` : correspondance forte uniquement sur catégorie ciblée, diplôme confirmé dans le champ officiel et spécialité compatible dans le champ officiel. Les mots présents seulement dans les conditions ne peuvent plus fabriquer une correspondance académique.
- DGSN : l'employeur doit explicitement être la DGSN ; la seule mention « commissaire principal » ne suffit pas.
- Administrateur : exclusion des variantes du premier grade afin d'éviter de les confondre avec le deuxième grade / Échelle 11.
- Collecteur Emploi Public : liens de détail limités au domaine officiel en HTTPS ; extraction du grade bornée avant les champs diplôme, spécialité, conditions et dates ; libellés officiels avec ou sans deux-points acceptés ; liens PDF directs conservés.
- Tests de régression : 17 tests Python dans `tests/test_competition_matching.py` et 11 dans `tests/test_emploi_public_competitions.py`, plus 6 tests Node dans `tests/competition.test.js`, soit 34 cas ciblés présents dans les fichiers. Ils ne sont pas déclarés exécutés.
- Interface Vite et Astro : filtres et libellés arabes, recherche sur les catégories arabes, explications de correspondance et liens PDF localisés, conservation des métadonnées de concours lors de l'enrichissement Astro, affichage de l'âge séparé des conditions et de la date de contrôle propre à la source. Les anciens avis non qualifiés ne sont plus injectés dans la grille documentaire générique ni dans les sélections de la page d'accueil.
- Dates limites : validation stricte des dates calendaires impossibles, exclusion des dates de publication futures/anormales et calcul des échéances selon le fuseau `Africa/Casablanca` dans Astro et Vite. Une date de concours ou une date limite ne peut plus être réutilisée comme date officielle de publication si le champ dédié est absent. Les spécialités proches mais non confirmées (ex. sciences économiques) restent à vérifier plutôt que d'être publiées comme correspondance forte.
- Workflow : suppression de la copie et de l'ajout automatique de l'ancien catalogue pédagogique public. Les données historiques privées du dépôt ne sont pas supprimées par cette modification.

État des données : l'index actuellement versionné contient 21 notices Emploi Public, mais aucune ne porte encore les métadonnées `concours` attendues par la nouvelle interface. Le dernier rapport source consulté indique une collecte Emploi Public réussie le 28 novembre 2026 (16 éléments acceptés). Le prochain vrai passage du pipeline devra enrichir l'index avec les nouveaux champs ; aucun résultat de collecte n'a été fabriqué pendant cette reprise.

État CI : le build Cloudflare Pages du SHA `5cb7b45` a réussi et la prévisualisation de branche est disponible à `https://audit-kitn-quality-review-20.kitn.pages.dev`. Aucun run GitHub Actions n'est associé à ce HEAD ; les derniers workflows GitHub verts visibles concernent `85377cd`, pas les changements de cette série. Les 34 tests ciblés restent donc à exécuter.

**Progression globale estimée : 55 %**. Le moteur et l'interface de la rubrique ont été renforcés, mais l'intégration sur données réellement collectées, l'exécution CI et la recette complète restent ouvertes.

**Garde-fous :** PR #22 reste ouverte et en brouillon ; aucune fusion, aucune collecte avec écriture, aucun changement de `main`, aucun déploiement production et aucun service payant déclenché.


## 12. Durcissement supplémentaire du collecteur et du rafraîchissement (29 novembre)

- Correction d'un motif regex sur le numéro d'échelle : les antislashs doublés empêchaient la reconnaissance de l'échelle explicite. Une échelle 12 pouvait donc être interprétée comme une échelle 11 lorsqu'un deuxième grade était présent. Le parseur lit désormais le numéro réel et les tests couvrent explicitement les échelles 11 et 12.
- Validation calendaire réelle des dates françaises : les dates impossibles (ex. 31/02/2026) sont rejetées au lieu d'être normalisées comme si elles étaient valides.
- Les liens de documents extraits d'un avis sont maintenant limités au domaine officiel Emploi Public en HTTPS ; un lien PDF externe injecté dans la page ne sera pas publié comme document officiel. Un test spécifique couvre le rejet d'un faux PDF hébergé hors domaine.
- Correction du rafraîchissement : si les champs officiels restent identiques mais que le résultat de qualification est recalculé différemment, le changement est désormais marqué pour persistance dans l'index. Un test de non-régression couvre ce cas.

Ces changements sont enregistrés sur la branche d'audit. Les tests ne sont pas déclarés exécutés tant qu'un runner ne les a pas réellement lancés.


## 13. Correction du calcul des échéances dans Vite (29 novembre)

L'audit du parseur de dates côté Vite a révélé des antislashs doublés dans deux expressions régulières. Le moteur cherchait donc littéralement `\\d` au lieu de reconnaître les chiffres, ce qui faisait classer les échéances comme inconnues. Le calcul a été extrait dans `src/competition.js`, utilise des expressions régulières corrigées, valide le calendrier et calcule la journée courante dans `Africa/Casablanca`.

Six tests Node déterministes couvrent les dates ISO, le format `JJ/MM/AAAA`, les échéances ouvertes/expirées, les dates impossibles et le passage de minuit UTC au Maroc. Le calcul a été retiré de `src/main.js` pour éviter les expressions régulières dupliquées et rendre la logique directement testable. La fonction est importée dans l'interface Vite ; aucun comportement de production n'a été déployé.


- Date officielle de publication invalide : la valeur brute est conservée pour audit, mais elle n'est plus affichée comme date fiable ni normalisée dans l'index. Un test couvre explicitement ce cas.

- Le calcul d'échéance Astro a également été aligné sur `Africa/Casablanca`, avec validation des dates calendaires avant comparaison. Les deux interfaces n'utilisent donc plus le fuseau système du serveur pour décider si une candidature est ouverte.


## 14. Vérification de la prévisualisation après corrections (29 novembre)

Cloudflare Pages a terminé avec succès le build du SHA `5cb7b45`. La prévisualisation de branche a été publiée ; ce résultat valide le build du site configuré sur Cloudflare, mais ne remplace pas les workflows Python/Node du dépôt et ne constitue pas une mise en production. Le contrôle GitHub Actions du HEAD courant ne retourne aucun run associé. La dernière collecte Emploi Public connue reste celle du 28 novembre : 16 éléments acceptés ; les deux index versionnés contiennent 21 notices historiques sans objet `concours`, sans résultat de matching. Aucun run de collecte/écriture n'a été lancé pour cette reprise.


## 15. Qualification arabe et validation automatisée ciblée (29 novembre)

- Le moteur de correspondance conserve maintenant les caractères arabes dans sa normalisation, retire le tatweel et les diacritiques, harmonise plusieurs formes d'alif et de ya, puis applique des frontières de mots compatibles avec l'écriture arabe.
- Ajout de variantes arabes pour les grades de متصرف de deuxième et première catégorie, l'échelle/salam 11, l'IRAT, la DGSN, les titres de commissaire, les diplômes de master/licence et les spécialités gestion/marketing/commerce.
- La première catégorie reste explicitement exclue ; la qualification ne certifie toujours pas l'éligibilité juridique.
- Ajout de quatre tests arabes couvrant Échelle 11, exclusion du premier grade, IRAT et commissaire DGSN.
- Ajout d'un workflow GitHub Actions isolé, en lecture seule, pour compiler le pipeline et exécuter les tests ciblés de correspondance et de collecte sans lancer la collecte générale ni écrire dans les données publiques.

### Résultats réels du workflow ciblé

Le workflow `Competition matching regression tests` a réussi sur le commit `ca3732c` :
- `test_competition_matching.py` : 21 tests réussis.
- `test_emploi_public_competitions.py` : 12 tests réussis.
- Compilation Python du pipeline et des deux fichiers de tests : réussie.
- Total : 33 tests ciblés réussis.

Le premier passage du workflow a révélé des défauts réels dans le parseur de date (mois français stockés sous forme de chaîne), l'import du helper de date dans les tests, la borne de capture du code concours et la conservation d'une date officielle invalide. Ces points ont été corrigés, puis le workflow complet a réussi sur le commit indiqué. Les tests ne sont pas une validation de collecte réelle en production.

La prévisualisation Cloudflare du dernier commit reste à contrôler séparément ; aucun déploiement production ni fusion de PR n'a été effectué.


## 16. Recette frontend après migration de l'ancienne Academy (29 novembre)

Les tests Vite historiques supposaient encore que la rubrique Academy exposait des leçons, quiz, plans de révision et sauvegardes de progression. Ils ont été remplacés par des assertions qui vérifient la nouvelle fonction publique de la rubrique : annonces officielles de recrutement, catégories ciblées, correspondance forte uniquement, séparation du flux documentaire générique et absence des anciens contrôles de quiz. Le test des données publiées vérifie maintenant que l'ancien catalogue reste archivé dans `data/academy/` mais n'est plus livré sous `public/data/academy/`.

Le workflow de validation ciblée a été étendu pour couvrir les changements des tests de navigation/données, puis pour exécuter les deux interfaces.

**Résultat réel du commit `9010f1f` :**
- 21 tests de correspondance FR/AR : réussis.
- 12 tests d'extraction, dates, sécurité des liens et persistance : réussis.
- Suite Node/Vite : 173 tests réussis, 0 échec.
- Build de l'application Vite : réussi.
- Build du site Astro : réussi.
- Compilation Python : réussie.

Les anciennes assertions qui échouaient ont été adaptées au nouveau périmètre fonctionnel ; elles ne sont pas simplement ignorées. La recette confirme la cohérence des deux interfaces et des tests automatisés, mais ne remplace pas encore une collecte réelle Emploi Public et une vérification éditoriale d'avis effectivement publiés.


## 17. Collecte bilingue du portail officiel Emploi Public (29 novembre)

Vérification du portail officiel : sa navigation arabe expose une liste dédiée aux concours et ses fiches détaillées emploient des libellés arabes pour l'administration organisatrice, le grade, la spécialité, le nombre de postes, le code, les échéances et la date de publication. La fiche arabe d'un concours d'administrateur de deuxième grade montre notamment le grade « متصرف من الدرجة الثانية - سلم 11 », la spécialité, les 38 postes, le code C 44904/26 et un lien « قرار فتح المباراة ».

Le collecteur prend maintenant en charge :
- les fiches françaises `/fr/concours/details/<uuid>` et arabes `/ar/تفاصيل/المباريات/<uuid>` ;
- les libellés officiels arabes des champs d'administration, grade, spécialité, effectifs, code, délais et dates ;
- les liens de documents libellés « قرار فتح المباراة », toujours limités au domaine officiel en HTTPS ;
- les mois français et arabes du calendrier marocain (janvier/décembre, يناير/دجنبر, نونبر, etc.) avec validation calendaire réelle ;
- l'indication de langue de la fiche source ;
- la déduplication des versions française et arabe d'une même annonce à partir de l'UUID officiel commun.

La source `emploi_public_maroc` surveille désormais la liste arabe officielle en plus des deux listes françaises, avec un plafond de 25 fiches candidates. L'UUID partagé évite de créer deux annonces publiques lorsque le même concours apparaît dans les deux langues.

### Validation automatisée bilingue

Sur le commit `b590d5c`, le workflow `Recruitment migration and frontend regression tests` a terminé avec succès :
- 21 tests de qualification de profil, dont les cas français et arabes ;
- 17 tests de collecte et de persistance, dont extraction arabe, mois arabes, PDF officiel, déduplication FR/AR, contrôle de la configuration des trois listes officielles et rejet des PDF sans texte extractible ;
- 174 tests frontend Node : tous réussis ;
- build Vite réussi ;
- build Astro réussi ;
- compilation Python réussie.

Le build Cloudflare Pages du commit précédent `b590d5c` a également réussi et a publié une prévisualisation de branche. Le commit `5e74385` a ensuite validé 37 tests Python ciblés et 173 tests Node, avec les deux builds frontend réussis. Il s'agit toujours d'un preview, pas de la production. Aucune collecte générale ni écriture de données publiques n'a été lancée pendant cette session.


La configuration source est également couverte par un test dédié : l'URL arabe officielle est décodée puis vérifiée, et les deux listes françaises sont exigées. Le workflow cible donc les changements de `data/sources.json` pour éviter qu'une modification de la surveillance bilingue échappe aux contrôles.


## 18. Preuve de diplôme depuis les PDF officiels et contrôle en direct (29 novembre)

Le collecteur télécharge désormais, uniquement pour les avis susceptibles d'appartenir aux catégories ciblées, les PDF HTTPS hébergés sur le domaine officiel Emploi Public. Il limite l'extraction aux quatre premières pages et à 12 Mo. Quand le texte est réellement extractible, il repère les mentions explicites de Master ou de Licence, conserve la provenance `pdf_officiel` et une courte preuve textuelle, puis transmet ces métadonnées jusqu'à l'index et aux deux interfaces.

Le test automatisé couvre deux cas :
- PDF lisible contenant « الحاصلين على شهادة الماستر » : le niveau Master est extrait, la provenance est conservée après `process_raw_item`, et la combinaison grade Échelle 11 + spécialité marketing/gestion peut devenir une correspondance forte ;
- PDF sans texte extractible : aucune qualification n'est inventée, le dossier reste à vérifier.

### Résultat du contrôle live en lecture seule

Le portail arabe officiel a livré 12 avis au collecteur ; 12 ont été traités. Les résultats du dernier échantillon sont :
- 10 avis classés hors profil ;
- 2 avis d'administrateur de deuxième grade Échelle 11 conservés en `a_verifier` ;
- les PDF de ces deux avis n'ont livré aucun texte extractible par pypdf (0 caractère), donc le niveau de diplôme n'a pas été confirmé automatiquement ;
- aucun de ces avis ambigus n'a été publié comme correspondance forte.

Le site fournit bien les PDF officiels, mais certains sont des documents image/scannés. L'interface affiche maintenant explicitement qu'une vérification manuelle du diplôme est nécessaire lorsque l'extraction du PDF échoue. Il faut ajouter une vraie étape OCR avec validation humaine avant de promouvoir ces avis ; ne pas transformer une simple présence de PDF en preuve de diplôme.

### Dernière recette

Sur le commit `e969217` :
- 21 tests de correspondance ;
- 17 tests de collecte/persistance ;
- 174 tests Node : 174 réussis, 0 échec ;
- build Vite réussi ;
- build Astro réussi ;
- compilation Python réussie ;
- contrôle live Emploi Public en lecture seule réussi ;
- prévisualisation Cloudflare Pages réussie.

Le check Cloudflare Workers `Workers Builds: kitn` est encore en cours au dernier contrôle. Le build Pages est un preview de branche ; aucune fusion de PR n'a été effectuée. Le pipeline live smoke n'écrit aucun fichier de données et ne publie aucune annonce.


## 19. Durcissement du téléchargement des PDF de concours — 29 novembre 2026

### Défaut identifié
Le collecteur vérifiait la limite de 12 Mio des PDF de concours après `resp.read()`. Un serveur pouvait donc transmettre un corps beaucoup plus volumineux avant que le collecteur ne le rejette. La limite logique ne protégeait pas réellement la mémoire pendant le téléchargement.

### Correction appliquée
- `_fetch_pdf_bytes()` accepte maintenant une limite optionnelle `max_bytes`.
- Lorsque cette limite est définie, le collecteur examine d'abord `Content-Length` et rejette immédiatement une taille annoncée supérieure.
- Si l'en-tête est absent ou mal formé, la lecture est plafonnée à `max_bytes + 1` octets ; le dépassement est alors détecté sans lire le reste du flux.
- La limite de 12 Mio est appliquée au téléchargement des PDF officiels de concours uniquement. Les autres usages historiques du helper conservent leur comportement sans plafond ajouté.
- L'exception dédiée est traduite en diagnostic `pdf_too_large`, sans transformer un PDF trop volumineux en preuve de diplôme.
- Aucun OCR n'est encore exécuté ; `no_text_extracted` reste distinct de `no_degree_evidence`.

### Tests ajoutés
- `Content-Length` supérieur au plafond : le corps n'est pas lu.
- `Content-Length` absent : lecture limitée à un octet de plus que le plafond, puis rejet.
- Le collecteur de concours conserve le diagnostic `pdf_too_large`.

Un premier échec des nouveaux tests a révélé un mock qui n'implémentait pas le protocole de gestionnaire de contexte. Le mock a été corrigé avec `MagicMock` ; aucun test n'a été désactivé ou ignoré.

### Validation du commit exact
Commit validé : `65649d1c36607f8af3f1fef29e22e46d41d9629e`.

- Suite Python : **329 tests réussis**.
- Suite frontend : **207 tests réussis, 0 échec**.
- Build Vite : réussi.
- Build Astro : **6 pages générées**.
- Audits npm : **0 vulnérabilité connue** dans les deux projets.
- Régression dédiée concours/PDF : réussie.
- Validation intégrée PR : réussie ; les validateurs HCP régional, HCP social 2026, Al Alam RSS, statistiques nationales/régionales et index documentaire ont réussi.
- Le job `collect-and-update` est resté `skipped`, conformément au garde-fou des PR.

Runs :
- Tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46314757527
- Validation intégrée : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46314757484
- Régression concours/PDF : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46314757540

### État inchangé des chantiers distincts
- Le rapport consolidé de santé contient toujours 20 lignes pour 22 sources activées ; `alalam_ar` et `hcp_social_indicators_2026` restent absentes du snapshot, malgré leurs validations live séparées.
- OpenAlex HTTP 429 et BAM MONIA HTTP 403 restent des incidents non résolus.
- L'OCR des PDF scannés reste à concevoir et valider séparément ; aucune dépendance OCR ni donnée de diplôme n'a été ajoutée.
- PR #22 reste ouverte, en brouillon et non fusionnée. À ce contrôle : 119 fichiers modifiés, 1 499 commits en avance et 2 en retard sur `main`, `mergeable=false`.

**Garde-fous maintenus :** aucun merge, rebase, changement de `main`, déploiement de production, collecte avec écriture, modification manuelle de snapshot, secret consulté ou dépense.


## 20. Réconciliation exacte de la divergence `main` / audit — 29 novembre 2026

### Les deux commits absents de la branche d'audit
La comparaison GitHub actuelle donne 1 499 commits en avance et 2 en retard avant la présente mise à jour documentaire. Le merge-base est `f655503020fe841f7dc91ee4d77f81c5fb80b56f`.

Les deux commits de `main` absents de la branche sont :
- `0dbf9abfc6ee44b81ad4f884cfd976041f5f5d7a` — collecte automatique du 29 novembre à 04:31:59 UTC.
- `52caf3b97c645af7ec83aac9da60a9b2c25cef12` — collecte automatique du 29 novembre à 16:23:54 UTC.

Inspection de leurs métadonnées GitHub : chacun ne modifie que les snapshots générés `data/index/search-index.json`, `data/sources-health.json`, `data/statistics.json` et leurs miroirs publics (index/statistiques). Aucun code applicatif, workflow, configuration source ou test n'est modifié.

**Correction d'une note historique :** les commits `2a134a8` et `f655503` cités dans des sections antérieures ne sont pas les deux commits actuellement absents ; `f655503` est précisément le merge-base de la comparaison actuelle. Ne pas cherry-pick les anciens snapshots isolément.

### Découverte importante sur les 22 sources
Comparaison directe des deux fichiers `data/sources.json` :
- `main` : **20 sources activées**.
- branche d'audit : **22 sources activées**.
- sources activées uniquement sur la branche d'audit : `alalam_ar` et `hcp_social_indicators_2026`.
- aucune source active de `main` n'est absente de la configuration d'audit.

Le rapport `data/sources-health.json` de `main`, daté du `2026-11-29T16:17:56Z`, contient 20 lignes et déclare `active_sources: 20`. Il correspond donc au registre de `main`, pas au registre à 22 sources de la branche d'audit.

**Conséquence :** une collecte automatique lancée sur `main` ne peut pas générer un rapport couvrant les 22 sources de la branche d'audit, puisque les deux sources supplémentaires ne sont pas configurées dans `main`. La divergence des snapshots ne doit pas être résolue en important aveuglément le rapport de `main` dans la branche d'audit.

### Voie sûre à étudier
Si une nouvelle preuve consolidée de 22 diagnostics devient nécessaire, la voie à étudier est une exécution isolée à partir du code et du registre de la branche d'audit, avec permissions GitHub strictement en lecture seule, sans commit ni push, et conservation des fichiers générés uniquement comme artefact de revue. Cette voie doit être examinée avant toute exécution : elle ferait des requêtes réseau sur les 22 sources et produirait des fichiers temporaires dans le runner, mais ne modifierait ni la branche ni les snapshots suivis par Git.

Aucune collecte n'a été déclenchée dans le cadre de cette analyse. Aucun cherry-pick, rebase, merge, changement de `main` ou déploiement n'a été effectué.

## 21. Workflow de prévisualisation santé des sources — CI validée

Fichier ajouté : `.github/workflows/audit-source-health-preview.yml`.

Ce workflow est déclenchable manuellement (`workflow_dispatch`) uniquement sur `audit/kitn-quality-review-2026-11`. Il :
1. vérifie la branche et le SHA exact du checkout ;
2. dispose uniquement de `contents: read` ;
3. supprime les deux snapshots de santé préexistants dans l'espace temporaire du runner avant la collecte, pour empêcher qu'un échec de collecte laisse passer un ancien rapport ;
4. exécute le pipeline sur les 22 sources configurées dans cette branche ;
5. valide couverture, fraîcheur (24 h par défaut), diagnostics et égalité des miroirs ;
6. publie les deux rapports comme artefact de revue conservé 3 jours ;
7. ne comporte aucune étape de commit, push, merge ou déploiement.

Le paramètre de fraîcheur est transmis via une variable d'environnement (`MAX_AGE_HOURS`) plutôt qu'interpolé directement dans une commande shell. Le workflow vérifie aussi le SHA exact du checkout détaché.

Un test de garde-fou a été ajouté dans `tests/workflow-coverage.test.js`, portant la suite frontend de 206 à **207 tests**.

### Déclenchement manuel restant
Dans GitHub : onglet **Actions** → workflow **KITN Audit — source health artifact only** → **Run workflow** → sélectionner `audit/kitn-quality-review-2026-11` → conserver `24` heures → **Run workflow**. À la fin, ouvrir le run et télécharger l'artefact `kitn-audit-source-health-<SHA>`. Examiner les 22 statuts réels, les dates de contrôle et les éventuels motifs d'erreur avant toute décision de publication.

### Validation CI du commit `05d831b9ee6e70465d36f2418281ee0be1f0314e`
- Workflow Tests : succès — **329 tests Python**, **207 tests frontend**, 0 échec.
- Workflow KITN Veille Automatisée : succès — tous les contrôles du job PR sont passés, y compris les validations live HCP régional, HCP social 2026, Al Alam arabe RSS, statistiques nationales/régionales et index documentaire.
- Job `collect-and-update` : `skipped`, comme attendu sur la PR.
- Aucun lancement manuel du workflow de prévisualisation n'a encore été effectué ; son déclenchement nécessite une action `workflow_dispatch` via l'interface GitHub, non disponible dans cette session.

Runs :
- Tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46315635210
- Validation intégrée : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46315635226

**État final de cette session :** le code et les garde-fous du workflow de prévisualisation sont validés par CI. Les 22 diagnostics réels ne sont pas encore générés ; les erreurs OpenAlex 429 et MONIA 403 restent ouvertes. PR #22 demeure en brouillon et non fusionnée.

## 22. Revue ciblée des incidents OpenAlex 429 et BAM MONIA 403

### OpenAlex — ce que l'on peut conclure
Le code actuel :
- espace les requêtes OpenAlex d'au moins 3 secondes ;
- utilise un coupe-circuit partagé après une limitation ;
- lit le corps d'erreur et distingue `daily_budget`, `not_enough_credits`, les limitations temporaires et les réponses 403 ;
- respecte `Retry-After` (secondes ou date HTTP) avec un plafond de 120 secondes ;
- arrête la pagination au plafond de chaque source et ne dépasse pas 100 résultats par page ;
- envoie la clé éventuelle via `Authorization: Bearer`, sans la placer dans l'URL.

La documentation officielle OpenAlex, consultée le 29 novembre 2026, confirme trois causes principales de 429 : dépassement du budget quotidien, débit par seconde, ou rythme de consommation du premier dollar pour un nouveau compte. Une clé gratuite donne un budget quotidien dix fois supérieur au mode sans clé ; `/rate-limit` permet de lire le budget et le temps de réinitialisation. Le code KITN attend déjà 3 secondes entre requêtes, mais le snapshot historique ne contient ni le corps JSON 429 ni les en-têtes de quota. **La cause exacte du 429 historique reste donc indéterminée.** Il ne faut pas affirmer que la clé manque ou que le budget est épuisé sans preuve.

Référence officielle : https://help.openalex.org/api/authentication/

Prochaine vérification utile, sans exposer la clé : dans une exécution autorisée, confirmer seulement si `OPENALEX_API_KEY` est configurée (booléen, jamais sa valeur), puis relever `reason`, `Retry-After`, `X-RateLimit-Remaining` et `X-RateLimit-Reset` si OpenAlex renvoie un 429. Si une clé est présente, vérifier son activation et son budget avec l'endpoint officiel `/rate-limit`. Ne pas multiplier les comptes ou les clés pour contourner les limites.

### Bank Al-Maghrib — MONIA 403
La source `bank_al_maghrib_monia` échoue en HTTP 403 sur la page publique configurée. Le collecteur utilise déjà une requête HTTP standard avec un User-Agent et un Referer ; il ne tente pas de contourner le refus. Le test `test_monia_page_failure_is_reported` confirme que le 403 remonte comme incident explicite.

Une source BAM CKAN distincte (`bank_al_maghrib_ckan`) est activée et avait un statut `ok` dans le snapshot historique, mais ses avertissements concernent des classeurs de patrimoine OPCI et un répertoire d'implantation bancaire ; ce succès ne prouve pas que MONIA est présent dans le catalogue. Aucun jeu CKAN MONIA vérifié n'a été identifié dans cette revue.

Les documents officiels BAM retrouvés confirment la définition de MONIA et la responsabilité de publication quotidienne de Bank Al-Maghrib, mais ne remplacent pas une série de valeurs observées. Références :
- Méthodologie officielle MONIA : https://www.bkam.ma/content/download/685023/7858447/Termes_reference_MONIA_17122019.pdf
- Fiche métadonnées FMI (source déclarée : BAM) : https://dsbb.imf.org/sdds/dqaf-base/country/MAR/category/INR00

**Décision :** conserver le 403 comme indisponibilité réelle du collecteur ; demander un accès autorisé ou trouver un flux public institutionnel alternatif explicitement documenté. Ne pas scraper via un proxy, usurper un navigateur, contourner une protection, ni remplacer les observations BAM par des chiffres de presse ou des valeurs inventées.

## 23. Fiabilisation du diagnostic et navigation des raccourcis statistiques

### Diagnostic de santé : couverture complète ≠ toutes les sources opérationnelles
Une revue du validateur a révélé que son message de succès pouvait être interprété à tort comme une confirmation que toutes les sources fonctionnaient, alors qu'il vérifiait surtout la couverture et la fraîcheur des diagnostics.

Correction dans `scripts/validate_sources_health.py` :
- ajout de `health_status_counts` pour compter séparément `ok`, `warning` et `error` ;
- message `SOURCE HEALTH OK` réservé à une couverture récente sans avertissement ni erreur ;
- message `SOURCE HEALTH COMPLETE WITH ISSUES` lorsque tous les diagnostics sont présents et récents mais qu'au moins une source est en avertissement ou en erreur ;
- le mode strict continue à valider la complétude et la fraîcheur du rapport, sans confondre un diagnostic valide d'échec HTTP avec une panne du validateur.

Deux tests Python couvrent le comptage et le comportement du CLI en présence d'une source en erreur HTTP 403.

### Navigation : raccourcis d'indicateurs statistiques
Le bouton de résultat statistique global utilisait encore un gestionnaire local qui appelait `history.pushState` avant `render()`. Il contournait ainsi le gestionnaire centralisé qui protège déjà la navigation principale.

Correction dans `src/main.js` :
- le bouton utilise désormais `data-space-id="chiffres"` et `data-stat-search-code` ;
- le gestionnaire délégué vérifie que le code indicateur existe avant de modifier l'état ;
- il ouvre la vue nationale, réinitialise la pagination et renseigne la recherche ;
- le rendu précède la mise à jour de l'URL, selon le même mécanisme que les autres espaces ;
- suppression de l'ancien gestionnaire local et de son `pushState` direct.

Un test frontend dédié vérifie ce chemin et empêche le retour de l'ancien gestionnaire.

### Validation CI du commit `1c99ba4315eecbe7aef37e56c52d41bb0144d87f`
- Tests Python : **331 réussis**, 0 échec.
- Tests frontend : **208 réussis**, 0 échec.
- npm audit : **0 vulnérabilité**.
- Build Vite : réussi.
- Validation intégrée PR : au dernier contrôle, les tests Python, la couverture des sources, les contrôles HCP régional, HCP social 2026, RSS Al Alam arabe, statistiques nationales/régionales et index scientifique avaient réussi ; les étapes de build Vite et Astro étaient encore en cours.
- Collecte générale avec écriture : toujours ignorée.

Runs :
- Tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46316395664
- Validation intégrée : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46316395654

Les exécutions intermédiaires ayant échoué pendant l'ajout des tests sont conservées dans l'historique CI ; elles ont révélé une erreur de continuation de ligne Python et une assertion frontend obsolète. Les deux ont été corrigées avant le commit validé ci-dessus.

**État :** aucun test navigateur interactif réel n'a encore été exécuté ; le raccourci est couvert par tests de code et le comportement de clic reste à confirmer sur une preview. PR #22 reste en brouillon, non fusionnée. Aucun snapshot de données n'a été modifié.

## 24. Deux raccourcis de publication : validation et ordre de navigation

Une seconde passe sur les interactions a trouvé deux autres chemins locaux qui modifiaient l'historique avant d'avoir terminé le rendu :
- les contenus associés dans la fenêtre de détail ;
- les cartes et liens d'ouverture d'une publication depuis la page d'accueil.

Les deux gestionnaires vérifient maintenant que la clé correspond à un élément réellement présent dans l'index avant de modifier l'état. Ils rendent ensuite la page, puis engagent l'URL `/publication/<clé>`. Une clé vide ou inexistante ne modifie ni l'article actif ni l'historique du navigateur.

Un test frontend dédié vérifie les deux gestionnaires, leurs validations de cible et l'ordre rendu → historique.

Commit de code : `b166afcf4d524ad820b08d09be2a2c48c2ff0d28`.
Commit du test complémentaire : `c83c2374dd1053e911421c77239f7948176d5cd2`.

Le CI du commit `b166afc` a réussi. Le CI du commit `c83c237` est en cours de vérification au moment de cette mise à jour documentaire ; les résultats ne sont pas présumés avant la fin des jobs.

Cette correction améliore la robustesse de navigation mais ne remplace pas un parcours navigateur E2E sur les liens réels, les boutons de retour/avance et les différents formats d'écran.

## 25. Restauration exacte de l'historique lors d'un échec popstate

Le contrôle du bouton Retour/Avance a révélé un cas limite : en cas d'échec de rendu pendant `popstate`, l'ancien rollback restaurait l'espace précédent mais reconstruisait une URL générique. Si l'entrée précédente était une publication `/publication/<clé>`, cette restauration perdait le chemin de la publication et pouvait également perdre ses paramètres ou son fragment.

Correction dans `src/main.js` :
- capture de `window.history.state` avant de traiter le nouvel emplacement ;
- capture de l'URL précédente complète : `pathname + search + hash` ;
- en cas d'échec de rendu, restauration de l'état et de l'URL exacts avec `replaceState` ;
- conservation du rollback d'état applicatif et du message d'erreur accessible.

Un test frontend vérifie explicitement la capture et la restauration de l'état historique, du chemin, des paramètres et du fragment.

Commits :
- `b3d9f78330768c113ca1f082dbec8b059f4cbfc9` — correction ;
- `53cc088cb2f8da163249d5fb1dc319db048c9401` — test.

CI du commit `53cc088` :
- 331 tests Python réussis ;
- 209 tests frontend réussis ;
- 0 vulnérabilité npm ;
- build Vite réussi.

Le contrôle intégré du commit est encore en cours au moment de cette note. Les validations déjà terminées n'ont signalé aucune étape en échec ; la collecte avec écriture reste ignorée.


## 26. Vérification du PDF HCP 2026 et couverture du snapshot source-health — 29 novembre 2026

### Vérification documentaire indépendante du collecteur
Le lien officiel configuré pour `hcp_social_indicators_2026` répond actuellement avec la publication HCP « Les indicateurs sociaux du Maroc — édition 2026 », un PDF de 296 pages :
`https://www.hcp.ma/file/248623/`.

La consultation du document confirme la présence des huit tableaux explicitement ciblés par le parseur :
- Tableau 1.1 — population selon le milieu ;
- Tableau 1.4 — taux d'urbanisation ;
- Tableau 1.20 — fécondité et ISF ;
- Tableau 2.20 — chômage national ;
- Tableau 3.23 — scolarisation nette au primaire ;
- Tableau 3.38 — scolarisation brute au secondaire qualifiant ;
- Tableau 4.35 — mortalité infanto-juvénile ;
- Tableau 6.23 — indice de Gini.

Les lignes nationales attendues sont présentes dans le document, notamment chômage national 13,3 % en 2024, scolarisation nette au primaire 99,1 % en 2024/25, scolarisation brute au secondaire qualifiant 73,0 % en 2024/25, mortalité infanto-juvénile 22,2 ‰ en 2018 et indice de Gini national 0,405 en 2022. Cette vérification confirme les libellés et les valeurs visibles dans le PDF ; elle ne remplace pas l'exécution du téléchargeur Python et de l'extraction PyPDF2 dans le runner GitHub.

### Écart de couverture du snapshot versionné
Comparaison statique effectuée entre `data/sources.json` et `data/sources-health.json` sur la tête de branche contrôlée :
- 22 sources activées dans la configuration ;
- 20 lignes dans le rapport de santé ;
- deux identifiants absents du snapshot : `alalam_ar` et `hcp_social_indicators_2026` ;
- aucun identifiant inattendu dans les 20 lignes ;
- rapport horodaté `2026-11-28T16:19:02Z`.

L'absence de ces deux lignes est une lacune de couverture du snapshot ancien, pas une preuve de panne ou de succès des collecteurs. Le workflow manuel `audit-source-health-preview.yml` doit produire un rapport temporaire complet de 22 lignes et son artefact avant qu'un statut réel soit attribué à ces sources.

### Contrôle complémentaire
Un test de configuration a été ajouté à `tests/test_hcp_social.py` pour verrouiller l'identifiant, le type, l'activation, l'URL PDF officielle, le référent et le classement documentaire de la source HCP. Commit : `dc66530265b665a6eee9a21700a44a10e03078ae`. L'exécution CI de ce nouveau test est à attendre sur le commit correspondant ; elle n'est pas présumée dans cette note.

Aucune donnée de santé n'a été fabriquée, aucun snapshot n'a été remplacé, et aucune collecte ou publication n'a été lancée depuis cette vérification documentaire.


## 27. Validation live indépendante des deux sources absentes du snapshot — 29 novembre 2026

La validation intégrée en lecture seule du commit `a876143f9795697e8efaf7a6abcd0da5ff6c5e8f` a exécuté les deux validateurs ciblés :

### HCP — PDF des indicateurs sociaux 2026
- Collecteur réellement exécuté contre le PDF officiel, et non une fixture.
- **8 séries nationales extraites**, correspondant exactement aux 8 codes attendus.
- Valeurs les plus récentes extraites : population 36 828,0 milliers ; urbanisation 62,8 % ; fécondité 1,97 ; chômage 13,3 % ; scolarisation nette au primaire 99,1 % ; scolarisation brute au secondaire qualifiant 73,0 % ; mortalité infanto-juvénile 22,2 ‰ ; Gini 0,405.
- **Aucun avertissement d'extraction** ; les 8 valeurs ont été comparées aux valeurs de référence explicites du validateur.
- Cela confirme maintenant le fonctionnement du téléchargement et du parseur PDF en environnement CI.

### Al Alam — flux RSS arabe
- Requête live en lecture seule vers `https://www.alalam.ma/xml/syndication.rss`.
- **20 entrées RSS détectées**, dont **9 pertinentes** selon les mots-clés de veille et **11 filtrées**.
- Le validateur confirme : flux accessible et entrées arabes pertinentes détectées.

### État du snapshot global — ne pas confondre les validations
Le snapshot versionné reste inchangé : 20 lignes pour 22 sources actives, 12 statuts `ok`, 1 `warning` et 7 `error`. Les deux validateurs live ci-dessus prouvent le fonctionnement actuel de HCP social et d'Al Alam, mais ne réécrivent pas le snapshot et ne remplacent pas le workflow manuel qui exécute le pipeline complet des 22 sources.

Les sept erreurs du snapshot historique sont : six requêtes OpenAlex en HTTP 429 et la source BAM MONIA en HTTP 403. L'avertissement concerne `hcp_labour_statistics`, qui n'a retourné aucun contenu exploitable. Ces statuts sont ceux du rapport horodaté du 28 novembre ; ils ne sont pas présentés comme un diagnostic live du 29 novembre.

### CI intégrée du commit `a876143`
- Tests Python : **332 réussis**.
- Tests frontend : **211 réussis**, 0 échec.
- Validation PR / lecture seule : **succès**, y compris HCP régional, HCP social, Al Alam, validateurs de données et builds Vite/Astro.
- Audits npm racine et Astro : **0 vulnérabilité** chacun.
- Job `collect-and-update` : ignoré comme prévu ; aucune collecte générale avec écriture, aucun commit de données et aucune publication n'ont été lancés.

Run intégré : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46318603571  
Run tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46318603543

La tête de branche au moment de cette note est `a876143f9795697e8efaf7a6abcd0da5ff6c5e8f`. PR #22 reste ouverte, en brouillon et non fusionnée.


## 28. Recherche complémentaire sur une voie officielle MONIA — 29 novembre 2026

### Ce que confirment les documents officiels
- Le document méthodologique de Bank Al-Maghrib définit MONIA comme un taux moyen pondéré des opérations de pension livrée au jour le jour, calculé sur les 70 % centraux des volumes après exclusion des 15 % inférieurs et supérieurs. Il est publié chaque jour ouvrable à 10 h, avec le volume retenu, pour la journée ouvrable précédente.
- La fiche SDDS du FMI confirme que MONIA est publié quotidiennement et renvoie vers la page MONIA de BAM.
- Le catalogue public du portail API développeurs de BAM consulté le 29 novembre 2026 affiche trois API : courbe des taux BDT, cours de change et marché des adjudications des bons du Trésor. Le catalogue consulté ne liste pas de service MONIA. Le portail demande une souscription gratuite à une clé pour utiliser les API.

### Conséquence pour KITN
À ce stade, aucune API MONIA officielle exploitable n'a été vérifiée dans le catalogue public. Cela ne prouve pas qu'aucun flux technique interne ou autre mode de distribution n'existe ; cela signifie seulement qu'il n'est pas démontré par les sources publiques consultées.

Il faut donc :
1. conserver le collecteur BAM existant en lecture seule ;
2. conserver le statut HTTP 403 comme blocage d'accès, sans contourner le contrôle ;
3. ne pas remplacer MONIA par le taux directeur, le taux interbancaire moyen ou une série de taux BDT : ces indicateurs ne sont pas équivalents ;
4. ne pas intégrer une API commerciale ou tierce comme source officielle sans vérifier la provenance, la licence, la fréquence et la méthode de reproduction des valeurs ;
5. demander à BAM, via son canal de support développeur, si MONIA est disponible par une API documentée ou un export autorisé, avant tout changement de source.

### Références consultées
- BAM, *Méthodologie de détermination du taux monétaire de référence MONIA* : https://www.bkam.ma/content/download/685023/7858447/Termes_reference_MONIA_17122019.pdf
- Portail API développeurs BAM, catalogue : https://apihelpdesk.centralbankofmorocco.ma/apis
- Portail API développeurs BAM, accueil et modalités d'accès : https://apihelpdesk.centralbankofmorocco.ma/
- FMI, SDDS — Morocco, Interest rates : https://dsbb.imf.org/sdds/dqaf-base/country/MAR/category/INR00

La page MONIA BAM reste refusée en HTTP 403 à la consultation automatisée testée ; aucune donnée ni estimation n'a été extraite de cette tentative.


## 29. Durcissement du validateur MONIA et non-régression — 29 novembre 2026

Un nouveau test des chemins HTTP 401/403 du validateur MONIA a mis au jour un défaut réel : lorsque `OUTPUT_FILE` était redirigé vers un répertoire temporaire (cas courant pour les tests isolés), le validateur écrivait correctement l'artefact `blocked`, puis échouait en essayant d'afficher un chemin obligatoirement relatif à la racine du dépôt.

Correction dans `scripts/validate_bam_monia_live.py` :
- ajout de `_output_path_label()` ;
- affichage du chemin relatif lorsque le fichier se trouve dans le dépôt ;
- repli sur le chemin temporaire lorsque le fichier est hors du dépôt ;
- application identique au chemin de sortie bloqué et au chemin de sortie normal.

Le test `test_authorized_endpoint_refusal_writes_blocked_preview_without_fabricated_series` couvre désormais HTTP 401 et 403 et vérifie que le rapport contient `status=blocked`, le code HTTP reçu et une liste `series=[]`, sans donnée fabriquée.

Validation sur le commit `e7ccedc6eaee432f681329c2160863ff7331d383` :
- Python : **334 tests réussis** ;
- frontend : **211 tests réussis** ;
- npm audit racine : **0 vulnérabilité** ;
- build Vite : réussi.

Les exécutions intermédiaires qui avaient échoué sur ce nouveau test sont conservées dans l'historique CI ; elles ont permis d'identifier le problème de chemin et ne sont pas présentées comme des validations vertes. La dernière exécution du workflow Tests sur le commit ci-dessus est verte.

Run Tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46319134868


## 30. OpenAlex — diagnostic 429 et limites de l'audit isolé — 29 novembre 2026

### Mise à jour de la documentation officielle
La documentation OpenAlex consultée le 29 novembre 2026 distingue explicitement plusieurs causes HTTP 429 :
- `daily_budget` : budget journalier épuisé, réinitialisé à minuit UTC ;
- `requests_per_second` : rythme de requêtes trop élevé ;
- `broad_boolean_query`, `wide_or_filter` et `semantic_search` : limites spécifiques à certaines requêtes ;
- `first_dollar` : cadence d'activation/dépense initiale d'un nouveau compte ;
- certains 429 plus rares peuvent ne pas inclure de champ `reason`.

La réponse peut aussi fournir `Retry-After`, `perSecondLimit`, `dailyRemainingUsd` et les en-têtes `X-RateLimit-Remaining` / `X-RateLimit-Reset`. L'endpoint documenté `/rate-limit` permet de consulter le budget d'une clé sans consommer de crédits.

Références officielles :
- https://help.openalex.org/api/authentication/
- https://help.openalex.org/api/errors/

### Ce que l'on peut conclure pour KITN
- Les six sources OpenAlex configurées utilisent des requêtes de recherche simples et sont espacées par le collecteur avec un intervalle minimal de 3 secondes entre les appels au domaine `api.openalex.org`.
- Cette cadence est très inférieure à la limite documentée de 10 requêtes/seconde sans clé. Elle rend donc peu probable une simple saturation du plafond général par seconde due à la cadence séquentielle propre au collecteur, sans exclure un trafic partagé sur la même adresse IP, une limite spécifique ou une autre cause.
- Sans clé, KITN limite volontairement la collecte OpenAlex à la première page ; la pagination curseur au-delà de cette première page nécessite une clé activée.
- Le workflow de prévisualisation des 22 sources est volontairement sans secrets, conformément au test de sécurité `workflow-coverage.test.js`. Il mesure donc le chemin sans clé et ne doit pas être présenté comme un test de la capacité de production avec `OPENALEX_API_KEY`.
- Le snapshot historique conserve uniquement les statuts HTTP 429, sans corps JSON ni en-têtes de réponse. La cause exacte des six erreurs passées ne peut donc pas être reconstruite rétroactivement.

### Renforcement effectué
Un test supplémentaire dans `tests/test_openalex_pagination.py` vérifie qu'un 429 contenant un motif imbriqué et les en-têtes de quota produit un diagnostic exploitable : motif, délai `Retry-After`, quota restant, temps avant réinitialisation et indication de configuration de clé, sans exposer la valeur de la clé.

Aucune clé API n'a été lue, affichée ou ajoutée au dépôt. Le workflow de prévisualisation reste sans secrets, avec permissions `contents: read`, et sans écriture des snapshots publiés.


## 31. Validation consolidée après le diagnostic OpenAlex — 29 novembre 2026

### Tests du commit `ae9ace5`
- Python : **335 tests réussis**.
- Frontend : **211 tests réussis**, aucun échec.
- Audit npm racine : **0 vulnérabilité**.
- Build Vite : réussi.

Le nouveau test OpenAlex vérifie qu'une réponse 429 comportant un motif `daily_budget` et les en-têtes de quota est restituée dans le diagnostic KITN, sans fuite de clé.

Run Tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46319522741

### Validation intégrée du commit documentaire `a753cd2`
- Workflow intégré : **succès**.
- Collecte et mise à jour : **ignorées comme prévu** sur la branche d'audit.
- Validateur HCP Social : **8 séries**, **0 avertissement**.
- Al Alam RSS : **20 entrées**, **9 pertinentes**, **11 filtrées**.
- BAM MONIA : tests de refus HTTP 401/403 confirmant un rapport bloqué sans série artificielle.
- Audit npm racine et Astro : **0 vulnérabilité**.
- Build Vite et build Astro : réussis ; Astro a construit **6 pages**.
- Aucun snapshot publié n'a été mis à jour.

Run intégré : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46319582113

### Limite non levée
Le snapshot versionné reste à **20 lignes pour 22 sources actives**. Les validations HCP Social et Al Alam sont des tests live ciblés ; elles ne remplacent pas l'exécution manuelle du workflow complet `audit-source-health-preview.yml`. Aucun rapport live complet des 22 sources n'est donc revendiqué dans cette session.


## 32. Alignement de la fraîcheur des diagnostics Python / interface — 29 novembre 2026

### Défaut identifié
Le module frontend `src/source-health.js` accepte une avance d'horloge allant jusqu'à cinq minutes (`SOURCE_HEALTH_FUTURE_TOLERANCE_MS`), alors que `scripts/validate_sources_health.py` rejetait auparavant tout horodatage futur, même d'une seconde. Un rapport pouvait donc être considéré comme frais dans l'interface et rejeté par le contrôle strict CI.

### Correctif
- Ajout d'une tolérance Python de cinq minutes, identique au frontend.
- Application de cette règle à `updated_at` et à chaque `checked_at`.
- Les dates futures de plus de cinq minutes restent invalides.
- Les petites avances tolérées ont un âge effectif de zéro heure, et non un âge négatif.

### Tests et validation
Deux tests Python supplémentaires couvrent les limites de quatre et six minutes. La suite frontend existante vérifie déjà ces mêmes cas.
- Python : **337 tests réussis**.
- Frontend : **211 tests réussis**.
- Audit npm racine : **0 vulnérabilité**.
- Audit npm Astro : **0 vulnérabilité**.
- Build Vite : réussi.
- Build Astro : **6 pages**.
- Validation intégrée : réussie ; collecte/mise à jour ignorée comme prévu sur la branche d'audit.

Run tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46320246263
Run intégré : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46320246243

### Signal live BAM CKAN à conserver
Le validateur CKAN a échoué après deux tentatives sur un délai d'attente du catalogue (`catalogue timeout`). Son comportement prévu a été confirmé : création d'un aperçu avec statut `unavailable`, sans série inventée, et sans bloquer les validations indépendantes. Le run global demeure vert parce que cette indisponibilité externe est rapportée comme donnée de diagnostic, pas parce que le catalogue aurait été vérifié avec succès.

Le validateur MONIA a également confirmé les refus HTTP 401 et 403 dans les tests : il signale l'accès bloqué sans contournement. Les validations HCP Social (8 séries, aucun avertissement) et Al Alam (20 entrées, 9 pertinentes) restent réussies.

Aucune donnée de santé publiée n'a été modifiée ; aucun secret n'a été utilisé ; aucune collecte ni déploiement n'a été déclenché.
