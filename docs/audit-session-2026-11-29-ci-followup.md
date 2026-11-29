# KITN — suivi CI et état des sources
Date : 29 novembre 2026 (UTC)
Branche : `audit/kitn-quality-review-2026-11`
PR : [#22](https://github.com/KINGINTHENORTH988888/KITN/pull/22) — ouverte, en brouillon, non fusionnée
Tête contrôlée : `80519b35b2fd64965d4600b5a2970313c089cd1a`

## 1. État GitHub confirmé

- PR #22 : `open`, `draft=true`, `merged=false`, base `main`.
- 100 fichiers modifiés ; 1 061 commits en avance et 0 en retard sur `main`.
- Métadonnées PR : 279 341 ajouts et 226 015 suppressions.
- Aucun merge, rebase, changement de `main` ou déploiement de production effectué.

## 2. CI sur la tête exacte

Trois workflows associés au SHA `80519b35b2fd64965d4600b5a2970313c089cd1a` sont terminés avec succès le 29 novembre :

| Workflow | Run | Résultat |
|---|---:|---|
| Tests | 637 — 46224708045 | success |
| KITN Veille Automatisée | 794 — 46224708088 | success |
| HCP EMO Live Validation | 405 — 46224708040 | success |

Détails vérifiés dans les logs :
- 259 tests Python réussis.
- 173 tests frontend réussis ; 0 échec.
- Build Vite réussi.
- Build Astro réussi : 6 pages générées.
- Audits npm racine et Astro : 0 vulnérabilité connue chacun.
- Les validateurs nationaux, régionaux, index documentaire, HCP social et Al Alam ont été exécutés dans le job de validation PR.
- Le job `collect-and-update` du workflow principal est `skipped`, ce qui est attendu pour un événement `pull_request` en lecture seule.

Ces résultats valident le code et les contrôles read-only sur ce SHA. Ils ne prouvent pas qu'une collecte complète des 22 sources a eu lieu.

## 3. État du rapport consolidé de santé

Inspection directe des fichiers `data/sources.json` et `data/sources-health.json` sur la branche :

- 64 sources configurées, dont 22 activées.
- Le rapport contient 20 lignes, horodatées `2026-11-28T16:19:02Z`.
- Identifiants actifs sans ligne : `alalam_ar` et `hcp_social_indicators_2026`.
- Répartition des 20 lignes présentes : 12 `ok`, 7 `error`, 1 `warning`.
- Agrégats hérités du snapshot : 1 139 récupérés et 121 acceptés.
- Les 5 entrées OpenAlex sont en HTTP 429 ; MONIA est en HTTP 403 ; HCP marché du travail a 0 document exploitable.
- MEF rapporte 9 éléments récupérés et 0 notice documentaire acceptée ; ce compteur documentaire ne doit pas être confondu avec les séries statistiques.
- BAM CKAN rapporte 1 021 éléments récupérés et 36 acceptés dans ce snapshot.

Le contrôle de couverture non strict du workflow PR détecte encore les deux identifiants manquants, mais le workflow reste vert : ce job est en lecture seule et ne doit pas fabriquer ni dater artificiellement un rapport. Le contrôle strict est positionné après l'exécution réelle du pipeline dans `collect-and-update`, avant toute publication des fichiers générés.

## 4. Validations live de prévisualisation

Le workflow HCP/BAM a terminé avec succès :
- BAM CKAN : 1 048 séries candidates, 1 048 validées, 0 rejetée, réparties sur 42 jeux de données. Une alerte porte sur le classeur d'implantations bancaires, qui est un répertoire d'agences et non une série chronologique.
- MONIA : HTTP 403 renvoyé par le serveur officiel ; le blocage est conservé, sans contournement.
- HCP EMO : 234 séries régionales, 6 indicateurs, 13 géographies et périodes T1/2026 à T3/2026.
- HCP social 2026 : 8 indicateurs nationaux et 108 séries régionales.
- Prévisualisation régionale combinée : 342 séries.
- Le snapshot national existant contient 853 indicateurs ; le contrôle du workflow en retrouve 853 entrées, dont 842 économie/finances publiques et 11 société/développement humain.
- Index documentaire : 269 notices, dont 245 visibles après exclusion des dates futures et 24 dates futures à vérifier.

Les données de prévisualisation HCP/BAM sont conservées comme artefacts de validation. Elles n'ont pas été publiées dans les fichiers de production.

## 5. Décisions et limites

1. Ne pas considérer le succès CI PR comme une collecte complète : `collect-and-update` a été ignoré.
2. Ne pas ajouter de lignes synthétiques au rapport santé et ne pas modifier son horodatage pour faire passer le contrôle.
3. La prochaine preuve attendue est un lancement manuel autorisé du workflow `KITN Veille Automatisée` sur cette branche, suivi du contrôle strict, puis de la vérification des 22 lignes et des miroirs `data/` / `public/data/`.
4. OpenAlex nécessite une clé gratuite activée et un quota disponible pour vérifier la pagination multi-pages ; respecter tout HTTP 429.
5. MONIA reste bloqué tant qu'un accès officiel autorisé ou un flux officiel alternatif n'est pas disponible.
6. Auditer sémantiquement les 1 048 séries BAM et les jeux HCP avant de les traiter comme des indicateurs comparables.

## 6. Progression globale

Estimation globale maintenue à **54 %**. La CI sur la tête exacte est confirmée, mais aucun point de progression n'est ajouté pour les tests et validations déjà comptabilisés. Les données consolidées, la résolution des blocages fournisseurs, l'audit sémantique, la recette navigateur et la revue finale restent ouverts.

## 7. Toutes les phases encore ouvertes

- Collecte complète autorisée sur la branche ; 22 diagnostics frais et miroirs identiques.
- Diagnostic des 22 sources ; résolution autorisée d'OpenAlex 429 et MONIA 403 ; validation live HCP marché du travail.
- Audit sémantique BAM CKAN, HCP EMO/social, Banque mondiale et MEF ; définitions, unités, périodes, provenance, valeurs manquantes et doublons.
- Contrat de données et fraîcheur par série ; réconciliation des 853 indicateurs, 342 séries régionales et 269 notices.
- Recette des six espaces, navigation directe, recherche FR/AR, favoris, bibliothèque et recommandations.
- Couverture pédagogique et exactitude DGSN/IRAT/Administrateur ; QCM, progression, import/export et accessibilité.
- Tests réels desktop/mobile, RTL, clavier, lecteurs d'écran, sécurité des liens/imports/stockage local, XSS et performances.
- Définition éventuelle des contributions et de l'administration protégée.
- Clarification Cloudflare Vite/Astro, preview, comparaison à la production, sauvegarde et rollback.
- Revue exhaustive du diff volumineux de PR #22, surveillance, alertes, quotas gratuits et sauvegardes.
- Fusion et publication uniquement après autorisation explicite.

**Garde-fous :** gratuit, préserver le travail existant, aucun merge, aucun rebase, aucune modification de `main`, aucun déploiement de production et aucune dépense sans autorisation explicite.


## 8. Correctif BAM — classeur de référence non temporel

Après lecture du journal live du 29 novembre, le classeur `Détail_Implantation_Bancaire_2025.xlsx` a été identifié comme un répertoire d'agences (région, province, localité, banque, code guichet, adresse), pas comme une série chronologique. Le collecteur le signalait à tort comme une extraction de série échouée.

Correctif ajouté sur la branche :
- `pipeline/collectors.py` : reconnaissance d'une signature stricte de sept colonnes d'en-tête avant de classer le classeur comme répertoire non temporel ; ce cas est ignoré sans être compté comme échec d'extraction.
- `tests/test_bam_ckan_reference_directory.py` : trois cas couvrent le répertoire officiel, un tableau temporel ordinaire et une signature partielle.
- Les séries temporelles restent traitées par le parseur existant ; le détecteur exige les sept champs ensemble et inspecte les 40 premières lignes seulement.

Commits :
- `d4469263ee4ff42404e47c3ec65e1e040064cc31` — correctif et test ajoutés.
- `e050e86cea4dabcc346582929c503228e2878ff5` — correction du motif regex d'espacement après vérification du diff.

Vérification disponible :
- Les deux fichiers sont relus sur la branche et le diff du correctif est confirmé.
- Test de logique ciblé exécuté isolément : répertoire reconnu ; table temporelle rejetée ; signature partielle rejetée.
- **La suite complète et la CI ne sont pas encore validées sur ces nouveaux commits.** Aucun run GitHub n'est associé au SHA courant ; le contrôle doit être relancé avant de considérer le correctif comme validé.

## 9. Évolution indépendante de `main`

La branche `main` a reçu un commit automatique de collecte `0dbf9abfc6ee44b81ad4f884cfd976041f5f5d7a` (29 novembre 2026, 04:26 UTC) :
- 20 sources activées dans la configuration `main`, 20 lignes dans le rapport santé, aucune source manquante.
- Rapport actualisé : 1 141 éléments récupérés, 123 acceptés.
- Index documentaire : 272 notices, soit trois ajouts.
- Les statuts source restent 12 `ok`, 7 `error`, 1 `warning`.

Cette collecte automatique est un changement indépendant sur `main`, pas un résultat du correctif de cette branche. La branche d'audit est maintenant en avance de 1 065 commits et en retard de 1 commit par rapport à `main`. Aucun rebase ou merge n'a été effectué ; le retard est laissé visible pour une réconciliation ultérieure autorisée.


## 10. Renforcement des tests BAM — 29 novembre

Le fichier `tests/test_bam_ckan_reference_directory.py` comporte maintenant cinq tests :
- en-têtes du répertoire officiel ;
- tableau chronologique non classé comme répertoire ;
- signature partielle refusée ;
- normalisation de la casse et des espaces ;
- limite de recherche : ligne 40 incluse, ligne 41 exclue.

Commit des deux tests supplémentaires : `eee296aca9570180a6944bbb4aa33f521bc5d578`.

État CI vérifié après ce commit :
- aucun nouveau workflow ne cible le SHA de tête `eee296a` ;
- les derniers runs visibles sur la branche portent sur les anciens commits de merge PR `85377cd` et `80519b3`, même si leur métadonnée PR référence maintenant la tête mise à jour ;
- leurs résultats verts ne valident donc pas les deux nouveaux tests ni le correctif BAM dans son état actuel.

La tentative de déclenchement automatique par commit n'a pas produit de nouveau run. Il faut un lancement manuel autorisé ou un nouveau déclencheur GitHub Actions pour obtenir une preuve CI sur la tête actuelle. Ne pas déclarer le correctif validé avant ce résultat.


## 11. Correctif BAM complémentaire — catalogue composé uniquement de répertoires

La revue du chemin d'exécution complet a révélé un cas non couvert par le premier correctif : lorsque tous les classeurs XLSX sélectionnés sont des répertoires de référence, chaque classeur était correctement ignoré, mais la fonction levait ensuite une erreur globale parce qu'aucune série n'avait été extraite.

Correction appliquée :
- le résultat interne de chaque téléchargement distingue maintenant une ressource de référence reconnue d'une erreur réelle ;
- un catalogue ne contenant que des répertoires de référence renvoie une liste vide valide ;
- les erreurs de téléchargement ou d'extraction réelles restent des erreurs et ne sont pas masquées ;
- si le catalogue ne contient aucun XLSX actif et aucun répertoire de référence reconnu, le garde-fou initial reste actif.

Deux tests d'intégration ciblés couvrent les chemins opposés :
- catalogue CKAN contenant uniquement le classeur de détail des implantations bancaires : le collecteur renvoie `[]` sans lever d'exception ;
- erreur réelle de téléchargement XLSX : le collecteur conserve l'erreur et l'expose au pipeline, sans la masquer.

Commit code : `2fba462d4ee0792be34183efd62fff7aec6178a9`.
Commits tests : `158d4fe8274d962d545d0c16d12a08000f0ca675` et `b13a9fadeb52305d41f503ee8c646b1b0f1b047d`.

Le fichier BAM compte désormais sept tests. Ils sont enregistrés sur la branche, mais la CI doit encore s'exécuter sur la tête actuelle avant de considérer cette correction comme validée.


## 12. Diagnostic HCP EMO — absence de publication reconnue

L'analyse du snapshot de santé a confirmé que `hcp_labour_statistics` était en avertissement avec zéro élément récupéré. Le validateur live HCP régional, qui contrôle l'extraction PDF régionale, ne constitue pas à lui seul une preuve que le collecteur de publications trimestrielles trouve son article dans les pages de listing.

Amélioration apportée :
- lorsque les pages officielles sont consultées sans erreur mais qu'aucun article trimestriel EMO n'est reconnu, le collecteur renvoie maintenant un diagnostic explicite au lieu d'une liste vide silencieuse ;
- le diagnostic indique le nombre de pages officielles consultées et le nombre de liens candidats examinés ;
- les véritables erreurs de consultation des pages continuent à être remontées comme erreurs, sans être transformées en avertissement bénin ;
- le pipeline distingue désormais `collecte_statistique_sans_serie` de `collecte_statistique_partielle`, pour ne pas qualifier de « partielle » une collecte qui n'a produit aucune série.

Tests ajoutés :
- listing HCP sans publication trimestrielle : un diagnostic explicite est retourné et les deux pages sont bien comptabilisées ;
- le stade de santé distingue zéro série et collecte partielle.

Commits :
- `76c9c31e62a55e62789660dd3e55c15aa63e5369` — diagnostic collecteur HCP ;
- `21497a8fb2c089f63658c4cf83f0f40b7c04a606` puis `c2a47e76d8cd471bf6ecfbf6d2a01d4a6c625824` — étape de santé pipeline ;
- `896bfc1a462def49a0f59d30727fc79d5c4625e8` et `0213fc6fe42ab25557d25f0c6a528480a0aceaeb` — tests de régression.

La suite complète et la CI doivent encore être exécutées sur le SHA de tête avant validation. Le snapshot santé existant reste inchangé ; aucun diagnostic synthétique ni horodatage artificiel n'a été publié.


## 13. État final de cette reprise — tête `2faa5c6`

Contrôle GitHub après les correctifs HCP :
- PR #22 toujours ouverte, en brouillon et non fusionnée ; 102 fichiers modifiés.
- Branche : 1 079 commits en avance et 1 commit en retard sur `main`.
- Aucun workflow récent ne cible la tête `2faa5c62e6b67f482b4ce975de0daad5cb5a9ac2` ; les derniers résultats verts disponibles restent associés à `85377cd` et à des têtes antérieures.
- Le statut de commit est `pending` avec zéro contrôle associé : ne pas annoncer la CI comme verte sur cette tête.
- `data/sources-health.json` demeure le snapshot du 28 novembre 16:19 UTC : 20 lignes pour 22 sources activées. Les absences de `alalam_ar` et `hcp_social_indicators_2026` sont une question de fraîcheur/couverture du snapshot, pas une preuve que leurs validateurs read-only ont échoué.
- Le snapshot comporte 6 erreurs OpenAlex HTTP 429, une erreur MONIA HTTP 403 et un avertissement HCP EMO sans contenu. Ces diagnostics ne sont pas des états live du 29 novembre.

Aucune collecte complète n'a été lancée, aucune donnée générée n'a été remplacée, aucun rebase/merge/déploiement n'a été effectué. La validation de la nouvelle couverture HCP et du correctif BAM reste conditionnée à une exécution CI sur la tête exacte, puis à un lancement autorisé du workflow manuel `KITN Veille Automatisée` pour régénérer les 22 diagnostics.


## 14. Test de bout en bout du diagnostic HCP dans le pipeline

Un test unitaire du helper de statut ne suffisait pas à démontrer le comportement du pipeline complet. Un test d'intégration isolé a donc été ajouté dans `tests/test_pipeline.py` :
- remplace temporairement les chemins de données par un répertoire temporaire ;
- simule le retour du collecteur HCP avec un avertissement sans série ;
- exécute réellement `run()` avec les accès externes neutralisés ;
- vérifie que l'index documentaire reste vide, que la source est enregistrée en `warning`, que l'étape est `collecte_statistique_sans_serie`, que les compteurs fetched/accepted sont cohérents et que le miroir public du rapport santé est identique au rapport interne.

Le test n'écrit aucune donnée dans le dépôt : tous les fichiers sont confinés au répertoire temporaire. Le module de pipeline est importé explicitement pour rendre le patch des chemins déterministe.

Commits de cette séquence :
- `d6ffd95ebe3189c83c278a6005dff8beba226ae8` — ajout du test d'intégration ;
- `29618c22595057fa05066d46124785dbaab2d76f` — correction du gestionnaire de contextes du test ;
- `a936ba2d76335c14a729f3c9c176871befeaeb34` — création du répertoire de données isolé ;
- `0b3085a5e388e6890dfde2ccaa1951f0dfcf5498` — import déterministe du module de pipeline.

Ce test est écrit, pas encore exécuté. La CI doit le valider sur le SHA de tête exact. Ne pas confondre cette couverture ajoutée avec un résultat de test passé.


## 15. Contrôle après ajout du test d'intégration

La tête de branche est maintenant `352a142c847ebfcf44116281a728f1f8dd93af8d`. La PR #22 est toujours ouverte, en brouillon et non fusionnée. Elle contient 1 085 commits d'avance sur `main` et reste 1 commit derrière `main`.

Les workflows visibles sur la branche restent associés à l'ancien SHA `85377cd69cd312bc2805353c661b27a0518f42e5` (et antérieurs). Aucun résultat CI n'a été trouvé pour `352a142c847ebfcf44116281a728f1f8dd93af8d`. Le test d'intégration ajouté ne doit donc pas être considéré comme exécuté.

## 16. Reprise CI — déclenchement des pushes sur la branche d'audit (29 novembre 2026)

### Constat avant correction
- Tête contrôlée avant cette modification : `d6b4c0f5671d408d86a177485c22611aee88e4c4`.
- L'API GitHub Actions a renvoyé zéro workflow run associé à cette tête ; le statut du commit était `pending` avec zéro status check.
- La comparaison `main...audit/kitn-quality-review-2026-11` indique une branche divergente, 1 310 commits en avance et 1 en retard. Aucun rebase ou merge n'a été tenté.
- La cause de l'absence de run sur les événements push était visible dans les déclencheurs : `tests.yml` ne ciblait que `main`, et `main.yml` ciblait `main` et `chatgpt/kitn-stabilisation-2026-11`, mais pas la branche d'audit.

### Correction
- Ajout de `audit/kitn-quality-review-2026-11` dans les branches push de `.github/workflows/tests.yml`.
- Ajout de la même branche dans les branches push de `.github/workflows/main.yml`.
- Les filtres de chemins sont conservés : les workflows ne se déclenchent que lorsque les fichiers concernés changent.
- Le job de collecte `collect-and-update` reste limité aux événements planifiés, au lancement manuel ou au push sur `main`. Un push sur la branche d'audit exécute donc le job de validation en lecture seule, pas la collecte ni la publication de données.

### Commits
- `19cf1dd1506b2871d9926cfe988449eed1ef4e2e` — déclencheur Python Tests sur la branche d'audit.
- `112f8a610b044f1a82add92c7537ae737168a2c6` — déclencheur de validation Vite/Astro et validateurs read-only sur la branche d'audit.

### Validation à suivre
- Vérifier les runs déclenchés sur la tête exacte après ces changements et examiner leurs jobs/logs.
- Ne pas confondre l'ajout du déclencheur avec un résultat CI réussi.
- Aucun workflow de collecte n'a été lancé, aucune donnée publiée n'a été régénérée, aucun merge/rebase/déploiement de production n'a été effectué.


## 17. Corrections des échecs CI et validation verte — 29 novembre 2026

### Défauts révélés par les premiers runs
Les déclencheurs ajoutés ont permis d'exécuter les workflows sur la branche. Les premiers commits intermédiaires ont révélé :
- Huit erreurs dans les tests HCP EMO : les objets renvoyés par collect_hcp_labour_statistics ne contenaient plus la clé statistics_series. La revue du dictionnaire a aussi révélé deux clés parasites qui redirigeaient incorrectement les fiches statistiques vers academy (default_doc_type=concours, espace=academy).
- Un échec de classification d'une annonce arabe « متصرف — السلم ١١ » : la branche reconnaissait le chiffre arabe mais ne reconnaissait pas le rôle administratif arabe dans le cas sans mention du grade complet.

### Correctifs appliqués
- pipeline/collectors.py : réinsertion de statistics_series: series, suppression des clés parasites et maintien de l'espace chiffres avec le type documentaire statistique.
- pipeline/competition_matching.py : reconnaissance explicite des libellés متصرف / المتصرف lorsqu'un échelon 11 explicite est présent ; les conflits d'échelons et les annonces de première grade restent exclus.
- Aucun résultat HCP, aucune valeur statistique et aucune donnée publiée n'ont été inventés ou modifiés par ces corrections.

Commits :
- aa3b346a704006bf8e71817af38e456415e792d2 — correctif de structure des séries HCP EMO.
- 4ed2abf87641d8696b15211f82cbd660cd7b7824 — reconnaissance du rôle administratif arabe pour l'échelon 11.

### CI confirmée sur la tête exacte 4ed2abf
Les workflows GitHub Actions associés au SHA 4ed2abf87641d8696b15211f82cbd660cd7b7824 sont terminés avec succès :

| Workflow | Run | Résultat |
|---|---:|---|
| Tests Python | [46281725086](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46281725086) | success |
| KITN Veille Automatisée — validation PR | [46281725118](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46281725118) | success |
| Régression frontend recrutement/PDF | [46281725114](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46281725114) | success |
| Smoke test Emploi Public bilingue | [46281725098](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46281725098) | success |

Détails confirmés dans les logs :
- 321 tests Python réussis.
- 174 tests frontend réussis, 0 échec.
- Build Vite racine réussi.
- Build Astro réussi, 6 pages générées.
- Audit npm racine : 0 vulnérabilité connue ; audit npm Astro : 0 vulnérabilité connue.
- Données nationales : 853 indicateurs et 80 186 observations ; miroir public identique octet par octet.
- Données régionales : 342 séries et 930 observations ; miroir public identique octet par octet.
- Index documentaire : 269 notices ; 24 dates futures explicitement signalées ; miroir public identique.
- Les validateurs read-only du workflow PR ont terminé. Le job collect-and-update a été ignoré comme prévu pour un événement PR/push sur la branche d'audit : aucune collecte complète ni publication de données n'a été lancée.

Les runs en échec sur les SHA intermédiaires 19cf1dd, 112f8a6 et aa3b346 sont conservés dans l'historique. Ils ne sont pas présentés comme des échecs du SHA corrigé 4ed2abf, qui dispose de quatre workflows réussis.

### Limite de cette validation
Ces résultats valident les tests, les builds, les validateurs read-only et les miroirs présents dans le commit. Ils ne prouvent pas une collecte complète des 22 sources, ne résolvent pas les limitations externes OpenAlex/MONIA et ne constituent pas une recette navigateur manuelle.
