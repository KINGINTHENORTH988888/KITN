# KITN — contrôle du rapport de santé des 22 sources (29 novembre 2026)

## Portée et provenance

- Dépôt : `KINGINTHENORTH988888/KITN`
- Branche de travail : `audit/kitn-quality-review-2026-11`
- PR : [#22](https://github.com/KINGINTHENORTH988888/KITN/pull/22), maintenue en brouillon.
- Exécution : [GitHub Actions #46323075775](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46323075775)
- Commit de l'exécution isolée : `51d813571d8e244021e114d651a79220d3864116`
- Artefact : `kitn-audit-source-health-51d813571d8e244021e114d651a79220d3864116` (ID 15335076746).
- Horodatage du rapport : `2026-11-29T23:23:43Z`.

Le workflow a collecté dans l'espace temporaire du runner, validé le rapport, téléversé l'artefact et confirmé qu'aucune écriture Git (add/commit/push) n'avait été tentée. Aucun snapshot n'a été publié par cette exécution.

## Contrôles reproductibles effectués sur l'artefact

| Contrôle | Résultat |
|---|---:|
| Sources actives attendues | 22 |
| Lignes de diagnostic | 22 |
| Identifiants uniques | 22 |
| Identifiants absents ou dupliqués | 0 |
| Éléments examinés | 1 208 |
| Éléments acceptés | 142 |
| Statuts OK | 13 |
| Avertissements | 7 |
| Erreurs | 2 |
| Âge du rapport au contrôle du workflow | 0,04 h |

Les deux fichiers extraits, `data/sources-health.json` et `public/data/sources-health.json`, sont identiques. SHA-256 des deux fichiers : `3b813ad8c3579f72497489fcdbb4e8a188462dea854be3fb44564535c5d4a5bb`.

## Anomalies à conserver explicitement

### Erreurs

- `openalex_morocco_policy` : HTTP 429, `Retry-After=2177s`. Le rapport recommande une clé OpenAlex gratuite et activée dans le secret GitHub Actions `OPENALEX_API_KEY`. Ne jamais inscrire la valeur de cette clé dans le dépôt ou les logs.
- `bank_al_maghrib_monia` : HTTP 403. L'accès reste refusé ; aucune observation récente ne doit être fabriquée ni marquée comme fraîche.

### Avertissements

- `alalam_ar` : 9 éléments examinés, 0 accepté par les filtres de pertinence. Le flux a répondu, mais cela ne valide pas la qualité éditoriale du résultat.
- Cinq sous-sources OpenAlex ont été différées par le coupe-circuit commun après le HTTP 429 initial.
- `hcp_labour_statistics` : 8 éléments examinés, 1 accepté ; certaines séries régionales sont rejetées faute d'observations numériques exploitables, notamment pour Dakhla-Oued Ed-Dahab et Laâyoune-Sakia El Hamra.
- Les autres avertissements sont détaillés directement dans le JSON de l'artefact.

## Décision de réconciliation des snapshots

Ne pas copier aveuglément l'artefact de santé dans le dépôt : il s'agit d'un diagnostic de collecte, pas d'une autorisation de publication automatique.

La réconciliation connue doit préserver les données récentes de `main` :
- index documentaire de `main` : 272 notices, dont 3 annonces technicien 4e grade / échelle 8 absentes de l'ancien index de la branche ; conserver ces notices ;
- statistiques nationales : 845 indicateurs communs identiques ; la branche apporte 8 indicateurs HCP Social 2026 supplémentaires ; fusionner par identité de série et conserver les 845 données de `main`, puis réintégrer les 8 séries après validation ;
- statistiques régionales : 342 séries HCP dans la branche, absentes de `main` ; conserver ce flux distinct et ses valeurs manquantes, sans les convertir en zéros ;
- santé des sources : le rapport embarqué dans la branche avant l'audit ne comptait que 20 lignes et datait du 28 novembre ; le rapport frais de 22 lignes reste un artefact tant que sa revue n'est pas terminée.

Les fichiers volumineux de statistiques doivent être récupérés et comparés par un moyen qui préserve leur contenu complet avant toute fusion. Une réponse de lecture sans contenu ne doit jamais être interprétée comme un fichier vide.

## Garde-fous

- Ne pas fusionner la PR #22.
- Ne pas modifier `main`.
- Ne pas déployer en production.
- Ne pas remplacer les snapshots historiques par les fichiers temporaires de l'artefact.
- Ne pas présenter MONIA ou OpenAlex comme rétablis.
- Conserver la distinction entre tests applicatifs réussis, diagnostic des sources et validation des données réellement publiées.

Ce document consigne les résultats du contrôle de l'artefact ; il ne constitue pas une publication de nouvelles données statistiques.


## Annexe — détail HCP vérifié dans l'artefact brut

Le diagnostic brut précise les volumes qui n'étaient pas détaillés dans le premier résumé :

- 8 indicateurs nationaux HCP EMO examinés/collectés, dont 1 accepté dans la collecte statistique de cette source ;
- 210 séries régionales effectivement collectées ;
- 24 avertissements de séries régionales rejetées, correspondant à 6 indicateurs × 2 milieux (rural/urbain) × 2 régions (Dakhla-Oued Ed-Dahab et Laâyoune-Sakia El Hamra).
- Les rejets concernent : `COMBINED_UNEMPLOYMENT_POTENTIAL`, `COMBINED_UNEMPLOYMENT_UNDEREMPLOYMENT`, `EMPLOYMENT_RATE`, `LABOUR_FORCE_PARTICIPATION`, `STRICT_UNEMPLOYMENT` et `UNDERUTILIZATION`.

Ces 24 rejets ne doivent pas être interprétés comme 24 valeurs égales à zéro ni comme 24 observations manquantes à imputer. Le collecteur les a écartés parce qu'il n'a pas trouvé de valeurs numériques exploitables dans les données sources pour ces combinaisons précises. Les 210 séries collectées restent à contrôler séparément dans le snapshot régional avant publication.

## Annexe — distinction importante sur les 7 avertissements globaux

Le détail des statuts du rapport brut montre exactement :
- 1 avertissement Al Alam (9 documents examinés, 0 retenu par le filtre de pertinence) ;
- 5 avertissements OpenAlex différés par le coupe-circuit après la première limitation HTTP 429 ;
- 1 avertissement HCP EMO (collecte partielle et rejets régionaux listés ci-dessus).

Le rapport contient donc 13 statuts `ok`, 7 `warning` et 2 `error`. Les cinq avertissements OpenAlex sont une conséquence de protection contre la limitation, pas cinq erreurs HTTP 429 indépendantes.


## Annexe — comparaison directe des snapshots nationaux et de l'index

Les blobs Git complets ont été récupérés par leur SHA et analysés en mémoire ; la réponse tronquée de l'endpoint de contenu n'a pas été assimilée à un fichier vide.

### Statistiques nationales

- `main` : 845 indicateurs, génération `2026-11-29T16:17:56Z`.
- Branche d'audit : 853 indicateurs, génération `2026-11-27T20:01:29Z`.
- Identifiants communs : 845 ; objets JSON entièrement identiques pour les 845.
- Ajouts de la branche : exactement 8 identifiants HCP Social 2026 : `HCP_SOCIAL_POPULATION`, `HCP_SOCIAL_URBANIZATION`, `HCP_SOCIAL_FERTILITY`, `HCP_SOCIAL_UNEMPLOYMENT`, `HCP_SOCIAL_PRIMARY_NET_SCHOOLING`, `HCP_SOCIAL_UPPER_SECONDARY_GROSS_SCHOOLING`, `HCP_SOCIAL_UNDER5_MORTALITY`, `HCP_SOCIAL_GINI`.
- Aucun indicateur de `main` n'est absent de la branche et aucun des 845 indicateurs communs ne diffère.

Conclusion : une fusion par identifiant peut conserver les 845 objets de `main` inchangés et ajouter les 8 séries HCP uniquement après contrôle de leurs définitions, périodes, unités et valeurs. Attention particulière au taux net de scolarisation primaire : la série HCP ajoutée présente 111,6 % en 2023/24 puis 99,1 % en 2024/25 ; le point de 111,6 % doit rester signalé pour examen méthodologique et ne doit pas être « corrigé » arbitrairement.

### Index documentaire

- `main` : 272 notices, génération `2026-11-29T16:17:56Z`.
- Branche d'audit : 269 notices, génération `2026-11-28T16:19:02Z`.
- Les deux index n'ont aucun identifiant dupliqué.
- Les 269 identifiants de la branche existent dans `main`.
- Les 3 notices uniquement présentes dans `main` sont les concours technicien 4e grade / échelle 8 des communes de Guigou (8 postes), Aït El Mane (3 postes) et Imouzzer Marmoucha (4 postes), avec dates limites indiquées au 30 novembre 2026.

Conclusion : l'index de `main` est plus récent et strictement plus complet selon les identifiants ; il doit être conservé intégralement. Ne pas remplacer l'index de `main` par celui de la branche.

## Annexe — audit structurel indépendant des 342 séries régionales

L'analyse directe du JSON régional de la branche donne :

- 342 séries déclarées et 342 réellement présentes ;
- 342 identifiants uniques ;
- 234 séries EMO et 108 séries sociales HCP ;
- 12 régions territoriales, chacune avec 27 séries EMO ; les 18 séries restantes sous le code géographique `MAR` sont des séries de niveau national, pas une treizième région ;
- 13 codes géographiques au total si l'on compte le niveau national `MAR` ;
- 234 séries EMO portent une rupture méthodologique explicite ; elles ne doivent pas être raccordées automatiquement aux anciennes séries ENE ;
- 79 observations nulles dans l'historique : 72 portent `not_available`, 7 portent `insufficient_significance` ; aucune des 79 n'est dépourvue de justification qualité ;
- 25 séries ont une dernière observation nulle, explicitement signalée par leur drapeau qualité ;
- toutes les séries ont un historique non vide et une dernière observation présente dans le champ `latest`.

Les valeurs nulles sont donc documentées, pas des zéros. Elles doivent être conservées telles quelles dans toute fusion. Le contrôle structurel confirme les identifiants, les historiques et les drapeaux qualité ; il ne remplace pas une validation métier de chaque valeur source ni une vérification visuelle de l'interface.


## Annexe — état Git de la PR et risque de fusion

Contrôle GitHub effectué après les commits de documentation :

- PR `#22` : ouverte, brouillon, non fusionnée.
- Branche source : `audit/kitn-quality-review-2026-11`.
- Base `main` : `52caf3b97c645af7ec83aac9da60a9b2c25cef12`.
- Tête audit : `d692376b3a652efbf57ae4464b0e43660e3bfc23`.
- Comparaison GitHub : état `diverged`, 1 567 commits en avance et 2 commits de retard sur `main`.
- API Pull Request : `mergeable=false`, `mergeable_state=dirty`.
- 121 fichiers modifiés ; 285 253 additions et 226 930 suppressions selon l'API GitHub.

Ce statut est un bloqueur majeur indépendant de la qualité des tests. Il ne faut pas tenter de fusionner la PR en l'état, ni conclure qu'un simple rafraîchissement des snapshots suffira. Les fichiers de données volumineux (`data/statistics.json`, index et miroirs publics), les workflows, le pipeline et l'application doivent être comparés au point de divergence avant toute résolution.

L'API consultée ne fournit pas ici une liste fiable des chemins exacts en conflit. Aucun chemin de conflit n'est donc inventé dans ce rapport. Prochaine opération sûre : identifier le merge-base, récupérer les deux commits de `main` absents de la branche, produire un plan de réconciliation fichier par fichier et seulement ensuite proposer une branche de préparation dédiée. Ne pas rebaser, fusionner ou écraser `main` sans validation explicite.


## Annexe — réintégration sûre de l'index Emploi Public de main

Après comparaison des commits de `main` depuis le merge-base `f655503020fe841f7dc91ee4d77f81c5fb80b56f`, les deux commits manquants sont exclusivement des actualisations automatiques de veille :

- `0dbf9abfc6ee44b81ad4f884cfd976041f5f5d7a` (29 novembre 2026, 04:31:59 UTC) ;
- `52caf3b97c645af7ec83aac9da60a9b2c25cef12` (29 novembre 2026, 16:23:54 UTC).

Les chemins touchés par ces actualisations sont `data/index/search-index.json`, son miroir public, `data/sources-health.json` et `data/statistics.json` (ce dernier uniquement pour l'horodatage racine dans le diff de main).

### Réintégration réalisée sur la branche d'audit uniquement

Les deux fichiers d'index de la branche ont été remplacés par le blob exact de `main` (SHA Git du blob utilisé : `ff25b83cf36b78a2d3055ebee5b06e52e04c0d97`). Les deux chemins sont désormais strictement identiques à ce blob :

- `data/index/search-index.json` ;
- `public/data/index/search-index.json`.

Contrôle après écriture :
- 272 entrées déclarées et 272 objets présents ;
- 272 identifiants uniques ;
- horodatage `2026-11-29T16:17:56Z` ;
- trois annonces Emploi Public supplémentaires conservées (Guigou, Aït El Mane, Imouzzer Marmoucha) ;
- SHA Git des deux miroirs identique : `ff25b83cf36b78a2d3055ebee5b06e52e04c0d97`.

Les données statistiques nationales de la branche (853 indicateurs, dont les 8 ajouts HCP) n'ont pas été remplacées par le fichier de `main` (845 indicateurs). Le fichier de santé à 22 diagnostics issu du workflow isolé n'a pas été remplacé par le fichier historique de santé à 20 sources actives de `main`. Ces décisions évitent de perdre les ajouts HCP et le diagnostic dédié.

Les commits de synchronisation de l'index sur la branche sont `e27da97538c9c8143dc523c2f61e2bae97c8fa45` et `43092fcdfeb7e35db38304100fc8782efa14e261`. Aucun commit n'a été poussé sur `main`.

### CI après synchronisation

Le workflow `.github/workflows/tests.yml` se déclenche sur les pushes de la branche d'audit lorsque des fichiers `docs/**` changent. Le présent ajout documentaire déclenche donc les suites Python et frontend. Les résultats doivent être lus depuis GitHub Actions avant de déclarer les tests réussis ; aucun résultat n'est présumé dans ce document.


## Annexe — reconstruction sur main courant et contrôle de l'archive Academy

### Réconciliation Git sans réécriture d'historique

- Branche isolée `audit/kitn-reconciled-main-2026-11-29` créée depuis `main` au commit `52caf3b97c645af7ec83aac9da60a9b2c25cef12`.
- Les 116 chemins de contenu différents de la branche d'audit ont été réappliqués en un commit, en réutilisant les blobs Git existants.
- Les six chemins présents dans main mais absents de l'ancienne branche ont été conservés à la reconstruction : cinq fichiers `__pycache__` et l'ancien asset public Academy.
- Comparaison Git : `ahead`, 1 commit devant, 0 derrière, merge-base égal au commit courant de main. Aucune modification de main et aucune fusion.
- Les workflows Tests et KITN Veille Automatisée ont été activés pour cette branche. Le job de collecte/mise à jour reste exclu sur cette branche.

### Contrôle Academy : archive conservée, copie publique retirée

Le premier contrôle frontend a échoué sur `legacy Academy course catalogue remains archived but is no longer a public asset`, car la copie publique avait été conservée lors de la reconstruction.

Avant retrait, les données ont été comparées :
- Archive `data/academy/academy.json` : version 1.1, pistes FR et AR, 9 identifiants.
- Ancienne copie publique : version 1.1, pistes FR et AR, 3 identifiants.
- Les 3 identifiants de la copie publique sont tous présents dans l'archive.

Le correctif retire uniquement `public/data/academy/academy.json` et conserve intégralement `data/academy/academy.json`. L'historique pédagogique est donc conservé dans l'archive non publique.

### Santé des sources : snapshot versionné et audit temporaire

Le registre déclare 22 sources activées. Le snapshot versionné contient 20 diagnostics, horodatés `2026-11-28T16:19:02Z` : 12 OK, 1 avertissement et 7 erreurs. Les identifiants absents sont `alalam_ar` et `hcp_social_indicators_2026` ; ils restent non vérifiés.

L'artefact temporaire du workflow en lecture seule `46323075775` a produit le 29 novembre à 23:23:43 UTC un rapport de 22 lignes : 13 OK, 7 avertissements, 2 erreurs, 1 208 éléments collectés et 142 acceptés. Il n'a pas été publié ni copié dans les snapshots versionnés. Anomalies observées : OpenAlex HTTP 429, MONIA HTTP 403 et 9 éléments Al Alam collectés dont aucun n'a passé le filtre de pertinence. Les cinq sous-sources OpenAlex différées par coupe-circuit ne sont pas cinq erreurs HTTP indépendantes.

### Cibles de déploiement et recette interactive

Le site public Pages actif est l'application Vite racine (`index.html`, `src/`, build `dist/`). `web/` est un prototype Astro distinct ; `wrangler.jsonc` pointe vers `web/dist`. Un succès de build Worker Astro ne valide donc pas à lui seul la version Vite publique. Aucun déploiement de production n'a été effectué.

La recette navigateur interactive (clics d'en-tête, précédent/suivant, RTL) n'a pas démarré : le portefeuille du fournisseur d'automatisation était négatif. Aucun rechargement de crédit n'a été effectué. Les tests unitaires ne remplacent pas cette recette réelle.
