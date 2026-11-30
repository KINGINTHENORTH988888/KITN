# KITN — Feuille de route complète jusqu'à finalisation

**État au 28 novembre 2026 — branche `audit/kitn-quality-review-2026-11` — PR #22**

Ce document est le point de reprise global. Une fonctionnalité codée n'est considérée terminée qu'après validation des données, tests, rendu preview et comportement réel. Les cases restent ouvertes tant que la preuve correspondante n'existe pas.

## État déjà réalisé sur la branche

- Pipeline Python multi-sources et workflows GitHub Actions conservés et renforcés.
- OpenAlex : espacement, Retry-After, backoff, pagination, coupe-circuit 429, authentification par secret documentée et tests.
- HCP EMO : extraction nationale, régionale (234 séries) et recueil social 2026 (108 séries régionales), contrôles live PDF.
- BAM CKAN : extraction multi-feuilles XLSX, parsing numérique FR/EN, identifiants de séries renforcés et validation structurelle de 1 048 séries candidates sur 42 jeux.
- MONIA : erreurs diagnostiquées proprement ; le collecteur reçoit toujours HTTP 403 en environnement automatisé, sans contournement ni données inventées.
- Banque mondiale : 14 indicateurs configurés, dont emploi, santé, démographie et éducation ; collecte effective complète encore à confirmer.
- Statistiques : conservation de l'historique, filtres de périodes, tri chronologique, exclusion des observations futures, contrôles de valeurs, séries régionales et avertissements méthodologiques.
- Veille : rapprochement registre/rapport santé, états non vérifiés, fraîcheur du rapport, détails des erreurs.
- Bibliothèque : qualité documentaire, titres/sources/dates manquants, liens sûrs, DOI/URL et doublons potentiels.
- Navigation publique Vite autour des six espaces : Accueil, Maroc en chiffres, Veille, Études & recherche, Bibliothèque, KITN Academy ; vues dédiées, URLs, recherche, pagination et recommandations transversales.
- Academy : parcours DGSN, IRAT, Administrateur, contenus FR/AR, leçons, QCM avec explications, progression locale, tableau de bord, export/import JSON.
- Tests Python/JavaScript ajoutés, Vite mis à niveau, documentation d'audit et inventaire des sources créés.

## Limites confirmées au dernier contrôle

- Dernier contrôle distant : tête `a12ac859fc33491759e11a8725a361c46067e9c5` (28/11/2026, contrôle de session).
- PR #22 ouverte, en brouillon, non fusionnée ; GitHub indique `mergeable=false`.
- Comparaison actuelle avec `main` : 714 commits en avance et 2 commits de `main` absents de la branche ; PR de 81 fichiers, 312 560 ajouts et 265 307 suppressions selon les métadonnées PR. Le diff reste volumineux et doit être revu avant toute fusion.
- Aucun workflow Actions ni status check n'est associé à la tête exacte `a12ac859` lors du dernier contrôle. Les anciens résultats verts ne valent pas validation de ce SHA.
- MONIA reste bloqué en HTTP 403 dans le runner automatisé.
- OpenAlex doit être confirmé en collecte réelle multi-pages avec le secret gratuit `OPENALEX_API_KEY` configuré.
- La production `https://kitn.pages.dev/` est volontairement inchangée. Une preview réussie ne vaut pas publication.
- Le contrôle manuel navigateur complet (console, réseau, interactions, mobile, RTL) reste à certifier.
- `web/` est un prototype Astro séparé ; l'application principale du dépôt est Vite. Ne pas basculer de framework sans décision d'architecture.

## Phases restantes

### A — Stabilisation de la branche et revue du diff
- [x] Identifier les deux commits de `main` absents de la branche : `2a134a864fbed7747c78e1cbfa96217e603e7fb6` (04:32 UTC) et `f655503020fe841f7dc91ee4d77f81c5fb80b56f` (16:26 UTC), tous deux `chore(data): mise à jour automatique de la veille KITN`. Ils ne changent que des snapshots générés : index de recherche, rapport santé et statistiques (avec copies publiques des index/statistiques). Aucun code applicatif n'est modifié. Ne pas cherry-pick ces snapshots séparément ; relancer une collecte cohérente sur la branche après stabilisation.
- [ ] Examiner les 81 fichiers et les énormes diffs JSON : distinguer code, données générées, changements utiles et bruit.
- [ ] Contrôler les secrets, fichiers temporaires, données personnelles et fichiers compilés.
- [x] La liste exhaustive des 81 fichiers du PR ne contient aucun chemin `node_modules/`. L'ancienne mention de 191 fichiers suivis n'est pas étayée par le PR actuel et est retirée.
- [ ] Obtenir tous les workflows verts sur le SHA exact de tête : Python, frontend, build Vite, HCP/BAM et publication.
- [ ] Analyser les logs des échecs/annulations et vérifier qu'aucun workflow PR ne publie de données dans `main` ou en production.

**Sortie attendue :** branche cohérente, diff compris, aucun secret, CI verte sur la tête exacte.

### B — Fiabilité de toutes les sources
- [ ] OpenAlex : configurer la clé gratuite dans GitHub Secrets, exécuter une collecte multi-pages réelle, vérifier les six requêtes, quotas, pagination, cache, doublons et reprise après 429.
- [ ] MONIA : demander à Bank Al-Maghrib un accès ou flux officiel autorisé ; garder le statut bloqué tant qu'aucun accès n'est fourni. Aucun contournement.
- [ ] BAM CKAN : échantillonner les classeurs et les 1 048 séries candidates ; vérifier définition, unité, fréquence, période, feuille/cellule, valeurs aberrantes, doublons sémantiques et ressources non temporelles.
- [ ] HCP EMO : comparer indicateurs nationaux/régionaux aux PDF officiels, conserver la rupture ENE/EMO et les drapeaux de significativité.
- [ ] HCP social 2026 : contrôler les 8 indicateurs nationaux et 108 séries régionales sur les tableaux officiels.
- [ ] Banque mondiale : confirmer la collecte/publication des 14 indicateurs et étiqueter correctement les estimations modélisées OIT.
- [ ] MEF : contrôler les neuf séries, séparer séries statistiques et notices documentaires.
- [ ] Vérifier chaque source activée, les 14 types de collecteurs, calendriers, erreurs réseau, retries, timeouts et fraîcheur.
- [ ] Vérifier que les anciennes données sont conservées en cas de panne et signalées comme anciennes.

**Sortie attendue :** chaque source activée a une provenance, une date, un statut honnête et un comportement d'échec testé.

### C — Contrat de données et traçabilité
- [ ] Définir/versionner le schéma des séries : identifiant, définition, unité, fréquence, période, géographie, valeur, source/URL, date de référence, collecte, statut et notes.
- [ ] Définir migrations et compatibilité des anciens JSON ; sauvegarder avant toute transformation.
- [ ] Distinguer date de publication, observation, référence, collecte et génération.
- [ ] Contrôler la fraîcheur par série, pas uniquement par rapport global.
- [ ] Formaliser valeurs manquantes, non significatives, confidentielles, non applicables et révisées ; jamais les convertir silencieusement en zéro.
- [ ] Journaliser les rejets avec source, feuille/ligne/colonne et raison.
- [ ] Détecter doublons sémantiques, ruptures, changements d'unité/définition/géographie.
- [ ] Vérifier fusion des notices DOI/URL/titres/auteurs et conservation des champs riches.
- [ ] Comparer systématiquement `data/` et `public/data/`.
- [ ] Documenter méthodes, limites, licences et droits de réutilisation.

**Sortie attendue :** tout chiffre est traçable, interprétable et daté.

### D — Finalisation de « Maroc en chiffres »
- [ ] Réconcilier le nombre de séries entre catalogue, JSON, preview et interface.
- [ ] Vérifier pôles, unités, fréquences annuelles/trimestrielles/mensuelles/quotidiennes et filtres de dates.
- [ ] Tester tri chronologique, `latest`/`previous`, périodes futures et séries irrégulières.
- [ ] Tester graphiques avec séries vides, nulles, longues, fréquences et unités différentes.
- [ ] Vérifier comparaisons régionales, milieux urbain/rural/ensemble et notes de significativité.
- [ ] Compléter les fiches indicateurs : définition, méthode, source, unité, date de référence, collecte et historique.
- [ ] Vérifier export/téléchargement, accessibilité et performance des gros JSON sur mobile.

**Sortie attendue :** chiffres exacts, lisibles, datés, comparables seulement lorsque la méthode le permet.

### E — Finalisation des espaces publics
- [ ] Accueil : six espaces visibles, recherche globale, sélection éditoriale équilibrée et pas de surreprésentation d'un concours.
- [ ] Veille : filtres institution/domaine/date, pagination et distinction entre nouvelle publication et contenu réindexé.
- [ ] Études & recherche : auteurs, disciplines, années, DOI, dédoublonnage et liens officiels.
- [ ] Bibliothèque : filtres, catégories, formats, qualité ; ne jamais afficher un lien HTML comme un PDF direct.
- [ ] Fiches de lecture : métadonnées, résumé/analyse identifiés, citation, source/DOI/PDF et respect des licences.
- [ ] Recommandations : pertinence réelle, pas de liens faibles, équilibre inter-espaces.
- [ ] Recherche globale : accents, français/arabe, fautes courantes, pertinence et rapidité.
- [ ] Favoris : persistance/export si nécessaire, sans prétendre à une synchronisation cloud inexistante.
- [ ] Vérifier URL directe, rechargement, retour navigateur, liens partagés et fallback Cloudflare.
- [ ] Harmoniser états vides, erreurs, chargements et textes FR/AR.

**Sortie attendue :** chaque espace est cohérent, utile et complet selon son rôle.

### F — Finalisation de KITN Academy
- [ ] Inventorier les matières, objectifs, leçons, fiches et QCM de DGSN, IRAT et Administrateur.
- [ ] Vérifier exactitude/actualité des cours et corrections ; distinguer sources officielles et conseils.
- [ ] Compléter la couverture matière par matière selon le périmètre pédagogique final.
- [ ] Vérifier les 30 QCM et les explications de chaque option.
- [ ] Tester progression locale, rechargement, langue, reset d'un parcours et conservation des autres.
- [ ] Tester import/export entre appareils, JSON invalide, gros fichier, version future et sauvegarde partielle.
- [ ] Expliquer clairement que la progression est locale à l'appareil, sans compte/synchronisation actuellement.
- [ ] Tester accessibilité clavier/lecteur d'écran, mobile et RTL.
- [ ] Maintenir les contenus et fonctions gratuits, sans API payante.

**Sortie attendue :** parcours complets selon le périmètre validé, fiables, bilingues et sans perte de progression.

### G — UX, accessibilité, sécurité et performance
- [ ] Parcours navigateur complet desktop et largeurs 360/390/768 px.
- [ ] Test FR et AR RTL sur menus, tableaux, graphiques, QCM, modales et pagination.
- [ ] Clavier, focus visible, focus trap/restauration, Escape, labels, ARIA et contrastes.
- [ ] Liens externes, protocoles, nouvelles fenêtres et données importées.
- [ ] XSS/injection HTML, import JSON, taille de fichier, stockage local et erreurs.
- [ ] Mesurer démarrage, navigation, gros jeux de données, images et dépendances.
- [ ] Vérifier console, réseau, 404, requêtes cassées et erreurs runtime.
- [ ] Audit dépendances et traitement des alertes ; aucun service payant sans accord.
- [ ] Politique de confidentialité claire sur les données locales.

**Sortie attendue :** application accessible, sûre et fluide sur les appareils ciblés.

### H — Contributions et administration
- [ ] Décider si les contributions publiques sont nécessaires.
- [ ] Si oui, créer authentification, rôles, validation, modération, anti-spam et journal d'audit.
- [ ] Ne pas présenter les fonctions locales actuelles comme une administration multi-utilisateur sécurisée.
- [ ] Garder outils de pilotage/santé des sources dans un espace interne protégé.
- [ ] Prévoir sauvegarde/restauration et historique éditorial.
- [ ] Ne pas ajouter de coût récurrent sans approbation.

**Sortie attendue :** aucune fonction sensible exposée sans contrôle d'accès.

### I — Cloudflare, preview et production (après autorisation explicite seulement)
- [ ] Vérifier le vrai projet Cloudflare : dépôt, branche production, répertoire racine, commande, sortie et variables.
- [ ] Confirmer que le projet cible bien Vite racine et non le prototype Astro.
- [ ] Déployer sur preview seulement et vérifier le SHA servi.
- [ ] Comparer routes, JSON, compteurs et ressources entre preview et production.
- [ ] Smoke test : accueil, six espaces, publication, statistiques, recherche, Academy, Veille et endpoints JSON.
- [ ] Préparer sauvegarde et rollback.
- [ ] Réconcilier avec `main` après revue du commit divergent et du diff.
- [ ] Fusionner uniquement après autorisation explicite ; publier en production uniquement après autorisation explicite.
- [ ] Après publication, vérifier le domaine réel, les routes, données, workflows et premières collectes.

**Sortie attendue :** version approuvée effectivement servie et retour arrière possible.

### J — Exploitation durable
- [ ] Alertes sur source bloquée, données périmées, chute anormale de volume et échec workflow.
- [ ] Revue régulière des rapports santé et workflows planifiés.
- [ ] Procédure de revue des nouvelles sources et changements de format.
- [ ] Snapshots/versionnage des données et historique de changements.
- [ ] Sauvegardes gratuites et test de restauration.
- [ ] Suivi des quotas : privilégier les services gratuits, aucune souscription sans accord.
- [ ] Maintenir ce document à jour à chaque session.

## Ordre recommandé

1. A — branche, diff et CI.
2. B + C — sources, qualité et traçabilité.
3. D — statistiques.
4. E + F — espaces publics et Academy.
5. G — audit navigateur, sécurité, accessibilité et performance.
6. H — contributions/admin si le besoin est confirmé.
7. I — preview puis production, après accord.
8. J — exploitation continue.

## Consignes de reprise pour chaque nouveau chat

1. Lire ce document avant de modifier le dépôt.
2. Vérifier la tête de branche, le PR #22, le comparatif avec `main` et les derniers workflows.
3. Ne pas refaire les tâches déjà réalisées sans avoir identifié un défaut concret.
4. Continuer sur la branche d'audit, sauf instruction contraire.
5. Ne jamais merger, rebaser, fermer le PR ou déployer en production sans autorisation explicite.
6. Toujours distinguer test unitaire, CI, validation live source, preview et production.
7. Rester sur des solutions gratuites ; demander avant toute dépense.
8. À chaque session, mettre à jour ce document et terminer le compte rendu par toutes les phases encore ouvertes.

**Prochaine reprise technique :** vérifier d'abord le SHA de tête actuel de la branche d'audit et rechercher les workflows associés à ce SHA exact (ne pas supposer que les commits précédents ont déclenché Actions). Ensuite, poursuivre l'audit des données statistiques et de leur schéma. Les commits de correction booléenne régionale sont consignés dans la section 8. La production reste inchangée.


## 6. Mise à jour de l'audit de branche — 28 novembre 2026, après ajout de la feuille de route

### Divergence avec `main` : cause du commit manquant identifiée

Le comparatif GitHub confirme :
- branche d'audit : 690 commits en avance sur `main` ;
- branche `main` : 1 commit en avance sur la base commune ;
- base commune : `08a51613ae4c5c795767ccb8a9cd89a590b58394` ;
- commit présent uniquement sur `main` : `2a134a864fbed7747c78e1cbfa96217e603e7fb6`, intitulé `chore(data): mise à jour automatique de la veille KITN`.

Ce commit ne contient pas de nouvelle logique applicative. Il actualise les fichiers générés :
- `data/index/search-index.json` et sa copie publique ;
- `data/sources-health.json` ;
- `data/statistics.json` et sa copie publique.

La publication du 28 novembre indique 269 notices, 20 sources actives, 1 139 éléments récupérés et 121 acceptés. Les cinq collecteurs OpenAlex apparaissent toujours en HTTP 429 et MONIA en HTTP 403 dans le rapport. Le rapport de branche est plus ancien (27 novembre 16:33 UTC) et indique 662 récupérés / 120 acceptés. Ces données ne doivent pas être fusionnées séparément du jeu statistique associé : relancer la collecte sur la branche après stabilisation est préférable à un cherry-pick aveugle de snapshots.

Le gros fichier `data/statistics.json` dépasse la capacité de lecture du connecteur GitHub dans cette session ; son contenu n'a donc pas été déclaré comparé ou validé. Son diff représente la majeure partie du volume PR et reste un point d'audit obligatoire avec un checkout local ou un artefact CI.

### Inventaire réel du PR

- 81 fichiers modifiés.
- 312 164 ajouts et 265 306 suppressions selon les métadonnées GitHub du PR.
- Aucun chemin `node_modules/` dans la liste exhaustive des 81 fichiers modifiés.
- Cinq caches Python suivis apparaissent supprimés : quatre dans `pipeline/__pycache__/` et un dans `tests/__pycache__/`. Les règles `.gitignore` les excluent déjà.

L'ancienne mention de 191 fichiers `node_modules/` n'est pas confirmée par le PR actuel et ne doit pas être reprise comme un fait.

### Fraîcheur des données de veille

La branche contient encore un rapport de santé et un index datés du 27 novembre à 16:33:58 UTC ; `main` contient la publication du 28 novembre à 04:25:26 UTC. Les copies `data/` et `public/data/` sont synchronisées sur la branche, mais elles sont plus anciennes que le dernier snapshot de `main`. Ne pas remplacer uniquement certains fichiers générés : synchroniser le jeu complet après une collecte cohérente sur la branche.

### Reproductibilité du prototype Astro

Le prototype `web/` déclare `astro: ^4.16.0`, mais ne possède pas de `web/package-lock.json`. Le workflow construit ce prototype avec `npm --prefix web install --no-package-lock`. Le build peut donc résoudre des versions différentes dans le temps. Cette cible est distincte de l'application Vite active et du déploiement Pages ; si le Worker Astro reste nécessaire, ajouter une stratégie de verrouillage reproductible et tester le Worker séparément, sans changer ses assets ou sa destination de production implicitement.

### État CI de la tête courante

Le commit documentaire `9154b6afd9c27386109a5d40b3b260b04089fd78` est la tête de branche au moment du contrôle. Aucun status check ni workflow associé à ce SHA n'a été retourné. Les derniers workflows visibles réussis sont encore rattachés à des SHA antérieurs. La CI complète sur la tête exacte demeure donc non vérifiée.


## 7. Contrôle qualité de l'index documentaire et santé des sources — 28 novembre 2026

Comparaison calculée directement sur les fichiers JSON de la branche et de `main` :

### Index documentaire (269 notices)
- Les deux snapshots contiennent exactement 269 notices et le champ `total` est cohérent.
- Répartition identique : 229 `valide`, 40 `a_verifier`.
- 22 identifiants de source historiques présents dans l'index, pour 20 sources actuellement actives.
- Aucun identifiant de notice dupliqué et aucun DOI dupliqué.
- 24 notices portent une anomalie/date future et restent correctement classées `a_verifier`.
- 113 notices ont un DOI ; 58 n'ont pas d'auteur et 32 n'ont pas de résumé. Ces champs ne sont pas obligatoires pour toutes les sources.
- Trois notices n'ont volontairement pas d'URL externe : les contributions éditoriales internes `manual_studio`, origine `manuel`, sans DOI ni PDF. Ce n'est pas une erreur de source.

### Test de non-régression renforcé
Le test `tests/published-data.test.js` ajoute maintenant une règle explicite :
- une notice avec URL de publication doit utiliser HTTP ou HTTPS ;
- une URL PDF éventuelle doit utiliser HTTP ou HTTPS ;
- une notice sans URL externe n'est admise que pour une contribution manuelle KITN explicitement marquée `source_id=manual_studio` et `origine=manuel`, sans DOI ni PDF fictif.

Contrôle statique du vrai index de branche : 269 notices parcourues, les trois exceptions manuelles identifiées, aucune autre URL absente et aucun protocole non HTTP(S) détecté. Le fichier de test a été compilé en JavaScript après retrait des imports Node pour vérifier sa syntaxe. **La suite Node complète n'a pas été exécutée dans cette session** ; le nouveau test attend donc encore le résultat CI.

### Santé des sources — snapshot le plus récent disponible sur main
Le rapport du 28 novembre à 04:25:26 UTC indique :
- 20 sources actives ;
- 1 139 éléments récupérés, 121 acceptés ;
- 12 sources en état OK, 7 en erreur et 1 en avertissement ;
- les 6 requêtes OpenAlex restent en HTTP 429 ;
- MONIA reste en HTTP 403 ;
- HCP Labour Statistics reste en avertissement : aucun document exploitable détecté.

Le snapshot de la branche est daté du 27 novembre à 16:33:58 UTC (662 récupérés, 120 acceptés), mais conserve la même répartition des statuts. Le commit de données de `main` a amélioré le volume récupéré sans résoudre les erreurs de disponibilité. La clé gratuite `OPENALEX_API_KEY` et le budget/quota fournisseur doivent être vérifiés avant d'attribuer les 429 à un défaut de code.

### Tête de branche après les corrections de documentation et de test
- Dernier correctif de code ajouté : `918c086` — test des URLs et des exceptions de contributions manuelles.
- Vérification syntaxique du test : réussie.
- Contrôle statique des 269 notices : aucune anomalie sur les URLs selon la règle ajoutée.
- CI complète sur la tête actuelle : toujours non confirmée.
- PR #22 : ouverte, brouillon, non fusionnée ; aucune publication production.

## 8. Contrôle des types numériques régionaux — 28 novembre 2026

- Un défaut subtil a été identifié dans `_merge_regional_statistics_series` : en Python, `bool` hérite de `int`, donc `True` et `False` satisfaisaient le contrôle `isinstance(value, (int, float))` et pouvaient être publiés comme observations 1/0.
- Correction : les booléens sont désormais rejetés explicitement avant le contrôle des nombres et des valeurs finies.
- Test de non-régression ajouté pour les deux valeurs booléennes, en complément du test qui rejette déjà les chaînes numériques mal formatées.
- Commits : `0ac0a57d396b04068b40e3bafc3c9638e6fc45c9` (correction) et `17ee00fed104e9e37353d35cd9c87087d3fa141e` (test).
- Validation : modification ciblée du code et ajout du test effectués sur la branche d'audit. La suite Python/Node complète et les workflows CI doivent encore être exécutés sur la nouvelle tête ; aucun résultat CI n'est revendiqué.
- Impact : les observations régionales booléennes ne peuvent plus être converties implicitement en 1/0. Les valeurs numériques finies et les valeurs manquantes explicites `null` restent acceptées.
- Contrôle approfondi complémentaire : les anciennes observations déjà présentes dans l'historique étaient copiées sans validation. Les snapshots historiques pouvaient donc conserver des booléens ou des chaînes numériques invalides, même après le premier correctif.
- Deuxième correction : l'historique repris est désormais assaini avant fusion ; les valeurs booléennes, les chaînes non numériques et les nombres non finis sont écartés, tandis que les valeurs numériques valides et `null` sont conservés.
- Test supplémentaire : un historique antérieur contenant `True` et une chaîne invalide est fusionné avec de nouvelles observations ; seules les observations valides sont conservées.
- Commits complémentaires : `4fc9ae9b8168e714c4f0e3a6d76390c301089dc7` (assainissement de l'historique) et `cef26fd796488fb132905e26064b4a082d8ea50f` (test).

- Troisième défaut identifié : si l'historique existant était valide mais que la nouvelle collecte ne contenait aucune observation exploitable (période vide ou points mal formés), la fonction pouvait conserver l'ancien historique et marquer à tort la collecte comme réussie.
- Correction : au moins une observation entrante valide est désormais obligatoire pour déclarer la fusion réussie.
- Test ajouté : un historique antérieur valide ne doit pas transformer une collecte entrante vide/inexploitable en succès.
- Commits : `12be926de8be0868a899b9911c292d1a003f2ca8` (correction) et `2553f1adb3458a4fbc7eada3816d583153bbaf8b` (test).



## 9. Contrôle numérique extrême des séries régionales — 28 novembre 2026

- Un cas limite supplémentaire a été identifié dans la validation des observations : la conversion `float(value)` d'un entier Python arbitrairement grand peut lever `OverflowError` avant que `math.isfinite` puisse décider si la valeur est publiable.
- Correction : ajout de `_is_finite_statistics_value`, qui accepte les valeurs manquantes explicites (`None`), les nombres finis et rejette les booléens, les types non numériques, les valeurs non finies et les entiers impossibles à représenter en nombre flottant JSON. Les valeurs historiques invalides sont écartées ; une valeur entrante invalide fait rejeter la série.
- Test de non-régression : un historique contenant un entier de 10 000 chiffres est assaini sans interrompre la fusion, et une observation entrante du même type est rejetée.
- Commits : `0da483c` (correctif) et `6121a0e` (test).
- Vérification distante : les deux fichiers contiennent le helper et le test sur la tête `6121a0e`. **Aucun workflow CI ni status check n'est associé à cette tête à l'instant du contrôle** ; l'exécution réelle des tests reste à confirmer.
- Revue des workflows : les workflows de validation PR déclarent `permissions: contents: read`. Le job de collecte avec écriture est limité aux événements planifiés, `workflow_dispatch` et aux pushes sur `main`; le job de collecte ne s'exécute pas sur les PR. Le workflow de collecte n'écoute pas les pushes sur la branche d'audit.
- Limite opérationnelle : le connecteur disponible permet de lire les exécutions et de relancer des jobs existants, mais ne fournit pas d'action de déclenchement manuel d'un nouveau workflow. Les validations ne sont donc pas présentées comme réussies.



## 10. Intégrité de l'historique statistique général — 28 novembre 2026

- L'audit a révélé que la validation numérique stricte ne s'appliquait qu'aux séries BAM CKAN. Les autres séries pouvaient accepter des booléens, des chaînes numériques, des valeurs infinies ou une structure `history` mal formée.
- Correction : `_is_valid_statistics_series` vérifie désormais pour toutes les sources la structure des observations, les périodes non vides et les valeurs numériques finies. Les règles BAM spécifiques (unité exploitable, périodes autorisées, au moins deux périodes et exclusion des périodes futures) sont conservées.
- La fusion générale assainit les anciennes observations invalides au lieu de les republier. Les valeurs `null` avec période valide sont explicitement conservées : elles représentent une donnée indisponible/non significative, jamais un zéro.
- Le chemin `carried_forward` est maintenant assaini lui aussi. Il conserve la date de dernière collecte réussie et ne la remplace pas par la date de génération du nouveau snapshot. Une série sans observation numérique exploitable n'est pas republiée.
- Les nouvelles protections sont couvertes par cinq tests : booléens/NaN/inf/chaînes, assainissement de l'historique, conservation des valeurs nulles, conteneur d'historique invalide et reprise d'une série ancienne sans fausse date de collecte.
- Commits : `6bf750a` (validation et assainissement généraux), `baf0d49` (tests), `71869ea` (échappement des expressions régulières), `c21b8e7` (assainissement des séries reportées), `5d16ddc` (test de reprise).
- Contrôle distant : helper, règles de validation, fusion, chemin carried-forward et cinq tests confirmés sur la branche. Les expressions régulières BAM ont été vérifiées après correction.
- **Tests Python et CI non exécutés dans cet environnement** : aucun workflow ni status check n'est associé à la tête au moment de la revue. Ne pas interpréter la présence des tests comme une exécution réussie.


## 11. Mise à jour de reprise — contrôle du 28 novembre 2026, 16:xx UTC

### État Git et divergence

- Tête de la branche d'audit : `a12ac859fc33491759e11a8725a361c46067e9c5`.
- PR #22 : ouverte, brouillon, non fusionnée ; `mergeable=false`.
- Comparaison `main...audit/kitn-quality-review-2026-11` : 714 commits en avance, 2 commits de `main` en retard.
- Les deux commits manquants sont des publications automatiques de données, par `github-actions[bot]` :
  - `2a134a864fbed7747c78e1cbfa96217e603e7fb6`, généré le 28 novembre à 04:32 UTC ;
  - `f655503020fe841f7dc91ee4d77f81c5fb80b56f`, généré le 28 novembre à 16:26 UTC.
- Leur diff ne touche qu'aux snapshots : `data/index/search-index.json`, `public/data/index/search-index.json`, `data/sources-health.json`, `data/statistics.json` et `public/data/statistics.json`. Le dernier commit actualise principalement les horodatages et le rapport santé ; les volumes restent à 269 notices, 20 sources actives, 1 139 éléments récupérés et 121 acceptés.
- Les rapports continuent de signaler les requêtes OpenAlex en HTTP 429 et MONIA en HTTP 403. Cette nouvelle publication n'apporte pas de correction de collecteur.
- Décision de stabilisation : aucun cherry-pick, merge ou rebase de ces snapshots. La branche d'audit devra produire un snapshot cohérent lors d'une collecte autorisée et réussie.

### CI et portée de la validation

- Sur la tête exacte `a12ac859fc33491759e11a8725a361c46067e9c5`, GitHub ne retourne aucun workflow PR et aucun status check.
- Les tests ajoutés aux commits de validation statistique restent donc non exécutés dans cet environnement. La vérification distante du code et de la présence des tests ne vaut pas exécution.
- PR #22 : 81 fichiers, 312 560 ajouts et 265 307 suppressions selon les métadonnées actuelles.
- La liste exhaustive des chemins du PR ne contient pas de répertoire `node_modules/`. Ne pas réintroduire l'ancienne hypothèse de 191 fichiers suivis.
- La production `https://kitn.pages.dev/` n'a pas été modifiée ; aucune fusion ni publication n'a été effectuée.

### État de la phase A après ce contrôle

- [x] Comprendre les deux commits de retard de `main` et confirmer qu'ils sont uniquement des snapshots automatiques.
- [x] Vérifier que la liste des fichiers du PR ne contient aucun `node_modules/`.
- [ ] Revoir le diff applicatif complet et les grands fichiers JSON sur un checkout local ou un artefact CI.
- [ ] Contrôler secrets, fichiers temporaires et données sensibles sur l'ensemble du diff.
- [ ] Obtenir les workflows et tests verts sur le SHA exact.
- [ ] Vérifier les règles de sécurité et les effets des workflows avant toute fusion éventuelle.

La suite recommandée reste l'audit du contrat statistique et de la traçabilité, sans synchroniser des snapshots isolés.


## 12. Intégrité des séries régionales reportées — 28 novembre 2026

### Défaut identifié et correction

- Le chemin national `_carry_forward_statistics_series` assainissait déjà les anciennes séries lors d'une collecte manquante, mais le chemin régional conservait encore `dict(previous)` sans validation.
- Une série régionale HCP ancienne pouvait donc conserver des booléens, chaînes numériques, valeurs non finies ou périodes mal formées si elle n'était pas renvoyée par la collecte courante.
- Ajout de `_carry_forward_regional_statistics_series` : filtrage des périodes scalaires non vides, rejet des booléens et valeurs non numériques/non finies, conservation des `null` explicites, reconstruction chronologique de `history`, `latest` et `previous`, conservation de la véritable date de dernière collecte réussie et statut `carried_forward`.
- Le chemin de report dans `run()` utilise désormais ce helper ; une série sans observation numérique exploitable n'est pas republiée.
- Renforcement complémentaire de `_merge_regional_statistics_series` : une nouvelle collecte régionale entièrement composée de valeurs `null` n'est plus déclarée comme une collecte valide ; les périodes non scalaires ou vides sont rejetées et les valeurs booléennes restent refusées.
- Quatre tests ciblés ajoutés : nettoyage d'une série régionale reportée, conservation des valeurs nulles et de la date de collecte, suppression d'une série sans observation numérique, rejet d'une collecte entièrement manquante / d'une période mal formée et rejet des booléens.
- Commits : `d73e054` (report régional assaini), `70f1ad9` (validation de collecte régionale), `148421e` et `c9b7a11` (tests).
- Vérification distante : helper, branche d'appel, garde contre les collectes entièrement nulles et quatre tests confirmés sur la branche.
- **Aucune exécution de la suite Python ou CI n'est revendiquée** : aucun résultat d'exécution sur la tête exacte n'a encore été obtenu.

### État actualisé

La validation de report couvre désormais les séries nationales et régionales. Cela renforce l'intégrité des snapshots existants, mais ne remplace pas l'audit complet du schéma, de la provenance et des collecteurs prévu dans les phases B et C.


## 13. Cohérence des pointeurs régionaux — 28 novembre 2026

- Audit complémentaire de `_merge_regional_statistics_series` : la fusion reconstruisait `history` et `latest`, mais pouvait conserver un champ `previous` copié de l'ancien snapshot ou fourni par le collecteur. Ce pointeur pouvait donc ne plus correspondre à l'avant-dernière observation de l'historique fusionné.
- Correction : `previous` est maintenant recalculé depuis l'avant-dernière ligne chronologique de `history`; il est supprimé lorsqu'il n'existe qu'une observation.
- Durcissement : une ligne entrante qui n'est pas un objet invalide désormais toute la collecte régionale au lieu d'être silencieusement ignorée et de produire une série partielle présentée comme valide.
- Deux tests de non-régression ajoutés : pointeur `previous` périmé avec historique fusionné, et ligne d'observation malformée.
- Commits : `883262a` (correctif pipeline) et `72eb0ce` (tests).
- Validation : modifications et tests écrits sur la branche d'audit. L'exécution Python et la CI sur la nouvelle tête restent à obtenir ; aucun résultat de test n'est revendiqué.
- Aucun merge, rebase ou déploiement de production.


## 14. Compatibilité sémantique des séries régionales — 28 novembre 2026

- L'audit a identifié un risque de mélange historique : une clé de série stable ne garantit pas que l'unité, la fréquence, la géographie ou le groupe de comparabilité soient restés identiques.
- La fusion régionale refuse maintenant de raccorder les historiques lorsque deux métadonnées renseignées divergent parmi : unités FR/AR, fréquence, niveau/code géographique, champ de résidence et groupe de comparabilité. La collecte courante reste disponible sans être mélangée à l'ancien historique.
- La projection des séries nationales HCP utilise désormais le point previous réellement immédiat. Si cette période est explicitement manquante, KITN n'ignore plus cette absence pour afficher une valeur numérique plus ancienne comme comparaison.
- Trois tests de non-régression ajoutés : changement d'unité, changement de fréquence et période précédente explicitement manquante.
- Commits : ca78972 (garde de compatibilité), e9c92dc (tests), b438284 (projection du point précédent), c792451 (test du point précédent).
- Vérification distante : les fonctions et les trois tests sont présents sur la branche. La suite Python et la CI sur la tête exacte restent à exécuter/confirmer.
- Limite à traiter dans le contrat de données : les anciennes observations d'une série dont les métadonnées changent ne sont pas fusionnées dans la nouvelle série ; leur archivage/versionnement explicite reste à concevoir. Ce choix évite de publier une comparaison numériquement fausse.
- Aucun merge, rebase ou déploiement de production.


## 15. Audit exhaustif du jeu régional HCP et métadonnées vides — 28 novembre 2026

- Audit statique de `data/regional-statistics.json` : 342 séries réelles, conforme au compteur déclaré ; 342 clés et identifiants uniques ; 930 observations historiques ; aucune période dupliquée, aucune ligne invalide et aucun décalage détecté entre `history`, `latest` et `previous`.
- Les métadonnées structurantes sont renseignées sur les 342 séries : indicateur, unité FR/AR, fréquence, niveau/code géographique, résidence et groupe de comparabilité. Les 234 séries EMO trimestrielles et 108 séries sociales/enquête ont des distributions cohérentes avec les familles publiées.
- Défaut corrigé dans `_merge_regional_statistics_series` : une chaîne vide reçue comme métadonnée ne remplace plus une valeur connue. Les métadonnées existantes sont conservées, tandis que les nouvelles observations valides sont fusionnées.
- Test de non-régression ajouté pour les sept champs structurants (unités FR/AR, fréquence, géographie, résidence, comparabilité) et la conservation de l'historique.
- Commits : `4bbb03a` (correctif), `bebbda3` (test).
- Vérification distante du contenu des commits effectuée. La suite Python/CI sur la nouvelle tête n'a pas encore été exécutée ou confirmée ; aucun résultat de test n'est revendiqué.
- Aucun merge, rebase ou déploiement de production.


## 16. Audit de configuration des sources et fraîcheur du rapport — 28 novembre 2026

- `data/sources.json` contient 64 définitions, dont 22 sources activées sur la tête auditée. Le rapport `data/sources-health.json` date du 27 novembre 2026 à 16:33:58Z et annonce 20 sources actives : il est donc antérieur à l'état de configuration observé et ne doit pas être présenté comme un état temps réel de ces 22 sources.
- Deux sources activées dans la configuration n'apparaissent pas dans ce snapshot historique : `alalam_ar` et `hcp_social_indicators_2026`. Ce constat est compatible avec un snapshot ancien ; une nouvelle collecte cohérente est nécessaire avant de conclure à une panne.
- Le snapshot ancien documente 6 collecteurs OpenAlex en HTTP 429, MONIA en HTTP 403, HCP marché du travail sans document exploitable, MEF avec 9 éléments collectés et 0 notice documentaire acceptée (les séries statistiques sont un flux distinct), et BAM CKAN avec 543 éléments parcourus / 34 acceptés. Ne pas confondre les notices acceptées et les séries statistiques valides.
- Les workflows définissent déjà une validation PR avec tests Python, validation live HCP/BAM et build Vite/Astro. Toutefois, aucun workflow ni status check n'est actuellement attaché à la tête audit `7f2e6b3` ; l'exécution réelle reste à obtenir.
- Les copies publiques de `sources-health.json`, `regional-statistics.json` et `search-index.json` sont identiques aux fichiers sources dans cette branche. La lecture du gros `statistics.json` par le connecteur a renvoyé un contenu vide pour les deux chemins : leur parité complète reste non vérifiée.
- Aucun secret GitHub n'a été lu. L'existence, l'activation et le quota de `OPENALEX_API_KEY` ne sont pas vérifiables depuis cet audit ; ne pas en déduire que la clé est absente ou invalide.
- Aucun changement de configuration ni de données générées n'a été effectué ; aucune source n'a été désactivée pour masquer les erreurs.


## 17. OpenAlex — correction de la classification des HTTP 429 — 28 novembre 2026

- Relecture du collecteur à la lumière de la documentation OpenAlex actuelle (mise à jour le 23 novembre 2026) : first_dollar et les 429 sans motif explicite peuvent être temporaires et fournir Retry-After. Ils ne doivent pas être assimilés à daily_budget.
- Correction de _fetch_text : les motifs daily_budget et not_enough_credits restent non réessayables et déclenchent le coupe-circuit local ; les autres motifs, y compris first_dollar et les réponses sans motif, suivent Retry-After ou un backoff exponentiel borné (4 tentatives maximum).
- Tests de non-régression ajoutés : first_dollar retenté avec le délai fournisseur ; 429 non classé retenté avec backoff ; test du coupe-circuit rendu explicite sur daily_budget.
- Le collecteur conserve l'authentification Bearer (clé absente de l'URL), le délai global entre requêtes et la limite dure de résultats par source.
- Commits : 24a0a8d (correctif), 55d48ea (tests).
- Vérification du contenu distant effectuée. Les tests Python n'ont pas été exécutés dans cette session ; CI exacte non confirmée.
- Source de référence : OpenAlex Help Center, Authentication et Error Handling, consultés le 28 novembre 2026.


## 18. OpenAlex — plafond officiel de pagination — 28 novembre 2026

- La documentation OpenAlex actuelle fixe per_page à 100 maximum. Le collecteur acceptait une configuration jusqu'à 200, ce qui pouvait provoquer une requête invalide si une source était configurée au-delà de 100.
- Le plafond est maintenant aligné sur 100 ; ajout d'un test vérifiant qu'une configuration à 150 produit une requête à 100.
- Commits : bad1e54 (correctif), 58a2f0d (test). Vérification distante du code et du test uniquement ; aucun résultat d'exécution Python/CI n'est revendiqué.


## 19. Recherche, périodes régionales et rapprochement des sources — 28 novembre 2026

### Recherche multilingue
- Normalisation de la recherche : suppression du tatweel arabe U+0640, en plus des signes diacritiques déjà normalisés.
- Les valeurs scalaires falsy comme le nombre `0` et le booléen `false` ne sont plus transformées en chaîne vide par `value || ""`.
- Deux tests ajoutés pour le tatweel et la conservation des valeurs `0` / `false`.
- Commits : `254881d` (correctif), `695f83f` (tests).

### Statistiques régionales
- Défaut identifié dans `buildRegionalStatisticsModel` : une période mal formée pouvait être conservée dans la liste pour traçabilité, mais aussi devenir la « dernière période » et fausser la couverture régionale et la moyenne.
- Correction : le tableau conserve les périodes non interprétables, mais les métriques « dernière période », couverture et moyenne utilisent uniquement la dernière période chronologique valide.
- Test de non-régression ajouté avec une date impossible (`2026-02-31`).
- Commits : `a942fa9` (correctif), `f35b6e0` (test).

### Rapprochement du rapport de santé
- Défaut identifié : un identifiant source préféré contenant uniquement des espaces empêchait le repli vers un identifiant secondaire valide, aussi bien côté configuration que côté rapport.
- Correction : ajout de `firstNonEmptySourceId` pour retenir le premier identifiant textuel non vide après trim.
- Test ajouté pour une configuration et un rapport dont le premier identifiant est composé d'espaces.
- Commits : `b779a85` (correctif), `7768856` (test).

### Contrôles complémentaires
- Contrôle statique de `data/sources.json` : 64 définitions, 22 activées, 14 types de collecteurs, aucun identifiant dupliqué et aucune URL d'entrée activée invalide selon le contrôle de schéma élémentaire.
- Le rapport de santé embarqué contient 20 lignes (12 OK, 7 erreurs, 1 avertissement) et ne couvre pas deux sources activées. Il s'agit d'un snapshot antérieur, pas d'une nouvelle collecte.
- Lecture du code des collecteurs OpenAlex, HCP et BAM ainsi que des tests de pagination/retry. Les erreurs OpenAlex 429 et MONIA 403 demeurent des incidents réels à résoudre avec les fournisseurs ; aucun contournement ni secret n'a été tenté.
- Aucun workflow PR ni status check GitHub n'est retourné pour le SHA `776885699471e545b2070b06f4ed7d3f623579c3`. Les tests ajoutés dans cette session sont présents sur la branche, mais leur exécution n'est pas revendiquée.
- PR #22 reste ouverte, en brouillon et non fusionnée ; aucun déploiement de production.


## 20. Robustesse de la pagination et du score de recommandations — 28 novembre 2026

- Le calcul des recommandations transversales pouvait compter plusieurs fois un même terme contextuel lorsqu'il apparaissait simultanément dans les titres/mots-clés et les résumés des deux documents. Ce double comptage gonflait le score sans apporter de signal thématique supplémentaire.
- Correction : les termes contextuels partagés sont désormais dédupliqués avant le calcul du score. Les termes partagés restent exposés sans répétition et le classement conserve les pondérations prévues.
- Test ajouté : deux documents qui répètent les mêmes termes dans plusieurs champs ne reçoivent que deux termes contextuels distincts et un score de 10, au lieu d'un score artificiellement gonflé.
- La pagination pouvait lever une exception si une valeur non coercible (par exemple un Symbol ou un objet dont valueOf() lève une erreur) était fournie comme numéro de page. Correction : ces entrées retombent désormais proprement sur la page 1.
- Test ajouté pour Symbol et pour un objet dont la conversion numérique échoue.
- Commits : 29fb0e0 (score contextuel), f0e8b17 (test recommandations), f19aaf8 (pagination), f1d3e29 (test pagination).
- Vérification : modifications et tests présents sur la branche via l'API GitHub. L'exécution locale de Node et la CI sur la tête finale ne sont pas confirmées ; aucun succès de test n'est revendiqué.
- Aucun merge, rebase ou déploiement ; main et https://kitn.pages.dev/ restent intacts.


## 21. Exactitude du compteur de recherche globale — 28 novembre 2026

- Défaut identifié dans la recherche globale : les résultats statistiques étaient limités à 12 éléments avant le calcul du compteur général. Lorsque plus de 12 indicateurs correspondaient à la requête, l'interface affichait un total inférieur au nombre réel de correspondances.
- Correction : la recherche conserve désormais le nombre complet de correspondances statistiques, tout en limitant séparément l'affichage à 12 éléments. Le compteur combine le total documentaire et le total statistique exact ; la limite d'affichage reste inchangée.
- Ajout d'un helper `getSearchResultWindow` et de tests vérifiant 17 correspondances avec 12 éléments affichés, ainsi que les entrées/limites invalides.
- Intégration dans `src/main.js` : le compteur utilise le total complet tandis que le rendu conserve la fenêtre limitée.
- Commits : `849829d` (intégration), `ae8c26c` (helper), `d9bd8e8` (tests).
- Vérification distante du code, des tests et de l'intégration à effectuer après écriture ; tests Node et CI exacte non exécutés/confirmés dans cette session.
- Aucun merge, rebase ou déploiement ; `main` et la production restent inchangés.


## 22. Réinitialisation de la pagination via les raccourcis de catégories statistiques — 28 novembre 2026

- Défaut confirmé dans les raccourcis de navigation « Économie & finances publiques » et « Société & développement humain » : ils modifiaient la catégorie statistique sans remettre le numéro de page à 1. Un utilisateur déjà placé sur une page avancée pouvait donc arriver sur une page sans résultats, même si la nouvelle catégorie contenait des indicateurs.
- Correction : ajout de `getStatisticsCategoryNavigationState`, utilisé par le gestionnaire des raccourcis. Le changement effectif de catégorie remet la pagination à 1 ; la sélection répétée de la même catégorie conserve la page actuelle. Les valeurs de page invalides sont normalisées.
- Tests de non-régression ajoutés pour le changement de catégorie, la même catégorie, une catégorie vide et un numéro de page invalide.
- Commits : `af52b17` (helper), `9b98d8d` (intégration), `127ea0e` (tests).
- Vérification distante : helper, gestionnaire d'événement et tests retrouvés sur la branche. Les gestionnaires des filtres de catégorie, recherche et période réinitialisent déjà la pagination ; les boutons de page rejettent les numéros non entiers ou inférieurs à 1.
- Aucun status check ni workflow PR n'est retourné pour le SHA final vérifié (`127ea0eb51d1e5deafea9a96112236ff8d56eba2`). L'exécution complète de `npm run test:frontend` et du build reste à faire ; aucun succès de test n'est revendiqué.
- PR #22 toujours ouverte, en brouillon et non fusionnée ; aucun merge, rebase, déploiement ou changement de `main`/production.


## 23. Synchronisation des raccourcis d'espaces avec l'URL — 28 novembre 2026

- Défaut confirmé sur les cartes d'accès rapide de l'accueil : le clic changeait `activeSpace` et rerendait l'interface, mais ne mettait pas à jour l'URL ni l'historique du navigateur. L'espace affiché pouvait donc ne pas correspondre à l'URL, et un rafraîchissement pouvait perdre la navigation effectuée.
- Correction : ajout de `getSpaceNavigationTarget` dans `src/navigation.js`, puis utilisation dans le gestionnaire `data-jump-space` pour normaliser l'espace, effacer l'article actif et appeler `history.pushState` avec la route canonique de l'espace.
- Tests ajoutés : résolution des routes connues, rejet des clés inconnues/héritées, fallback sûr et vérification du raccordement du gestionnaire à l'historique navigateur.
- Commits : `ec80f6c` (helper), `8788d86` (intégration), `e3c4409` (tests).
- Vérification distante du helper, de l'événement et des tests après écriture. L'exécution réelle de la suite Node et du build reste non confirmée ; aucun résultat de test n'est revendiqué.
- Aucun merge, rebase ou déploiement ; `main` et le site public restent intacts.


## 24. Remplacement exclusif des filtres de pôle par thème — 28 novembre 2026

- Défaut confirmé dans le parcours « Thématiques » : lorsqu'un filtre de pôle simple était déjà actif, le bouton d'application d'un thème ajoutait le filtre multi-pôles sans effacer le filtre simple. Les deux conditions étaient appliquées simultanément dans `getFilteredItems()`, ce qui pouvait réduire artificiellement les résultats ou afficher un état vide.
- Correction : ajout de `getThemePoleFilterState()` dans `src/navigation.js`. L'application d'un thème remplace désormais explicitement le filtre simple par le filtre multi-pôles du thème et actualise son libellé.
- Tests ajoutés : remplacement d'un filtre simple par un thème multi-pôles, normalisation des entrées invalides et vérification du raccordement dans le gestionnaire d'événement.
- Commits : helper, intégration, tests et documentation enregistrés sur la branche d'audit.
- Limite de validation : le code et les tests sont écrits sur GitHub ; l'exécution complète de `npm run test:frontend`, le build et la CI sur le SHA final restent à obtenir. Aucun succès d'exécution n'est revendiqué.
- Aucun merge, rebase ou déploiement ; `main` et `https://kitn.pages.dev/` restent intacts.


## 25. Libellé de thème synchronisé avec la langue de l'interface — 28 novembre 2026

- Défaut d'interface confirmé : après l'application d'un filtre thématique en français, le changement de langue vers l'arabe rerendait les contenus traduits, mais conservait le libellé français du filtre actif (et inversement).
- Correction : lors du changement de langue, KITN retrouve le thème actif à partir de ses pôles et actualise le libellé dans la langue sélectionnée. Les filtres de pôle simples ne sont pas affectés.
- Test statique de non-régression ajouté pour vérifier le recalcul du libellé depuis la configuration linguistique active.
- Vérification distante du raccordement et du test à effectuer après écriture. La suite Node, le build et la CI sur le SHA final restent non exécutés/non confirmés.
- Aucun merge, rebase ou déploiement ; `main` et le site public restent intacts.


## 26. Harmonisation des favoris entre Vite et Astro — 28 novembre 2026

- Défaut confirmé dans la nouvelle interface Astro : les pages `/favoris` et `/fiche` lisaient et écrivaient les identifiants bruts (`abc123`), alors que l'interface principale stocke les clés canoniques `id:abc123`. Les favoris enregistrés depuis l'interface principale n'étaient donc pas reconnus par les pages Astro.
- Correction : ajout de `src/favorites.js` pour centraliser la normalisation des clés côté application principale ; les deux scripts Astro utilisent la même convention de clé et reconnaissent aussi les anciennes clés brutes.
- La suppression d'un favori efface les deux formats (clé canonique et ancien identifiant brut), sans toucher aux autres entrées. L'ajout depuis la fiche utilise désormais la clé canonique. L'interface principale reconnaît elle aussi les anciennes clés brutes dans le filtrage, l'affichage et la bascule des favoris.
- Tests ajoutés dans `tests/favorites.test.js` : normalisation, compatibilité legacy, suppression, raccordement Vite (y compris les anciens identifiants), et raccordement des deux pages Astro.
- Audit des artefacts : la liste des fichiers modifiés de la PR montrait cinq suppressions de fichiers `.pyc`. L'arbre actuel de la branche ne contient aucun `.pyc`, et `.gitignore` comporte déjà les règles `__pycache__/` et `*.py[cod]`. Aucun retrait supplémentaire n'était nécessaire.
- Limite : tests et builds complets non exécutés dans cette session ; la CI doit valider le SHA final.
- Aucun merge, rebase ou déploiement ; `main` et le site public restent intacts.


## 27. Déclenchement CI sur les changements de données publiées — 28 novembre 2026

- Défaut confirmé dans le filtre `paths` du workflow principal : les Pull Requests ne déclenchaient pas la validation complète lorsque seuls les jeux de données générés ou leurs copies frontend changeaient. Les tests `tests/published-data.test.js` (cohérence des copies, structure des séries régionales, intégrité de l'index et de l'Académie) pouvaient donc ne pas être exécutés sur une modification de données.
- Correction : le filtre `pull_request` surveille désormais `data/**` et `public/data/**`. Le filtre `push` reste inchangé et plus ciblé afin d'éviter de relancer la collecte automatique à chaque publication de ses propres fichiers générés.
- Contrôle préalable : les empreintes Git de `statistics.json`, `regional-statistics.json`, `search-index.json`, `academy.json` et `sources-health.json` correspondent entre les emplacements source et frontend examinés. Les tailles identiques sont également visibles dans l'arbre Git ; l'API de contenu n'a pas restitué le texte des deux fichiers statistiques de 8,1 Mo, donc leur parsing intégral n'est pas revendiqué ici.
- Limite : la modification du workflow est enregistrée sur la branche ; aucune exécution CI sur le nouveau SHA n'est encore confirmée.
- Garde anti-régression ajoutée dans `tests/workflow-coverage.test.js` : vérifie statiquement que les PR couvrent les deux arbres de données et que les filtres de push ne s'élargissent pas à ces sorties générées (prévention des relances de collecte en boucle). Cette vérification doit encore être exécutée par la suite Node/CI.
 Les tests frontend et les builds restent à exécuter par GitHub Actions.
- Aucun merge, rebase ou déploiement ; `main` et `https://kitn.pages.dev/` restent intacts.


## 28. Écart de fraîcheur entre la branche d'audit et main — 28 novembre 2026

- Comparaison en lecture seule des arbres Git actuels : les snapshots de `main` sont plus récents que ceux de la branche d'audit. Le dernier snapshot `main` a été généré le 28 novembre à 16:19:02 UTC ; les jeux correspondants de la branche d'audit portent le 27 novembre à 20:01:29 UTC.
- Statistiques nationales : `main` contient 845 indicateurs ; la branche d'audit en contient 853, dont huit indicateurs sociaux HCP ajoutés. Les deux fichiers ont des compteurs cohérents avec la longueur réelle de leur tableau.
- Séries régionales : la branche d'audit contient 342 séries (234 EMO + 108 sociales). Aucun `data/regional-statistics.json` n'a été trouvé dans l'arbre actuel de `main` : ce jeu régional reste donc un apport propre à la PR.
- Index documentaire : 269 notices sur les deux branches ; le snapshot `main` est plus récent. Rapport de santé : 20 lignes sur les deux branches, mais le snapshot `main` est plus récent (16:19 UTC contre 27 novembre 16:33 UTC sur la branche d'audit).
- Décision de sécurité : aucun cherry-pick isolé, rebase, fusion ou remplacement des données de la PR n'est effectué. Il faut conserver les ajouts HCP et les 342 séries régionales, puis effectuer une collecte cohérente sur la branche ou préparer une synchronisation contrôlée avant toute fusion.
- CI : les trois workflows PR (KITN Veille Automatisée, Tests et HCP EMO Live Validation) sont verts sur l'ancien SHA `465fb1b32ce9f90a69410a47b099faca694b8b28` (28 novembre 04:25 UTC). Aucun workflow PR ni status check n'est associé à la nouvelle tête après les commits de correction du filtre CI et du test de non-régression. La validation du SHA final reste donc ouverte.

- Test national ajouté dans `tests/published-data.test.js` : compteur déclaré, unicité des IDs/codes, provenance HTTPS, historique non vide, périodes uniques, valeurs numériques finies ou `null`, cohérence de `latest` et `previous`. L'audit statique du snapshot de 853 indicateurs satisfait ces contrôles ; l'exécution de la suite Node sur la tête finale reste à obtenir via CI.
- Contrôle national sur la branche d'audit : 853 IDs/codes uniques, aucun historique vide, aucune période dupliquée ou non triée, aucun décalage entre `latest` et la dernière observation ni entre `previous` et l'avant-dernière, aucune URL source non HTTP(S), aucune valeur numérique invalide détectée. 845 séries n'ont pas de champ `frequency` renseigné ; cette métadonnée ne doit pas être inventée et reste à compléter à partir des sources.
- Aucun changement de `main`, aucune fusion et aucun déploiement de production.


## 29. Renforcement des invariants des séries régionales — 28 novembre 2026

- Le contrôle des historiques régionaux acceptait des périodes égales consécutives : il vérifiait un ordre non décroissant, pas une chronologie strictement croissante. Deux observations de la même série sur la même période pouvaient donc passer le test.
- Le contrôle d'inventaire vérifiait l'unicité des `id`, mais pas celle des `series_key` ni leur présence.
- Renforcement de `tests/published-data.test.js` : chaque série doit posséder une `series_key` non vide et unique ; les périodes d'un historique doivent être strictement croissantes, ce qui exclut les doublons.
- Commit du test : `ce8e7da90e7dbf7e9517a73ca223ca239ed301f5`.
- Vérification GitHub : le fichier modifié est bien présent sur la branche. Aucun workflow PR ni status check n'a été retourné pour ce commit ; l'exécution du test et la CI ne sont donc pas revendiquées.
- Aucun changement des données, de `main`, aucun merge ni déploiement.


## 30. Validateur BAM MONIA — rejet des codes dupliqués (28 novembre 2026)

- Revue du script `scripts/validate_bam_monia_live.py` : l'indexation par compréhension de dictionnaire écrasait silencieusement une série si deux lignes portaient le même `indicator_code`. Le validateur pouvait donc continuer avec une série perdue sans signaler le doublon.
- Ajout de `index_monia_series` : refuse les codes vides, détecte les codes répétés avant indexation et vérifie la présence des deux codes attendus (`BAM_MONIA_RATE`, `BAM_MONIA_VOLUME`).
- Ajout de quatre tests unitaires : index valide, doublon, indicateur attendu manquant et code vide.
- Commits : `c81ff3a` (correctif), `9b882ed` (tests).
- Validation : présence des fichiers sur GitHub vérifiée. L'exécution des tests sur la tête finale doit être confirmée par Actions ; aucune exécution locale n'est revendiquée.
- La collecte MONIA reste bloquée par le HTTP 403 constaté dans le dernier rapport de santé ; ce correctif améliore le contrôle qualité et ne contourne pas le refus d'accès.
- Aucun changement des données publiées, de `main`, aucun merge ni déploiement de production.

## Contrôle de l'état réel de la PR #22 — 28 novembre 2026

- PR #22 toujours ouverte, en brouillon, non fusionnée ; tête contrôlée avant le correctif MONIA : `ac062395b1aa11d3c8688f8862e9641d35585b94`.
- Comparaison avec `main` : branche divergente, 798 commits en avance et 2 en retard. Le diff contient 85 fichiers, dont deux très gros snapshots statistiques (environ 265 000 lignes de changements) ; une synchronisation prudente des données est requise avant toute fusion.
- Deux checks sur la tête contrôlée sont verts : Cloudflare Pages preview et Workers preview. Les runs Python/Tests et HCP EMO les plus récents trouvés sont associés à l'ancien SHA `465fb1b`, pas à `ac062395`. Le statut de commit retournait `pending` avec zéro status context. La réussite de la prévisualisation ne doit donc pas être présentée comme une validation des tests.
- L'état actuel des données de santé sur la branche reste un snapshot daté du 27 novembre 2026 16:33:58 UTC : 20 sources actives recensées, dont 6 erreurs OpenAlex 429 et une erreur MONIA 403. La configuration source comprend 64 entrées et 22 activées selon l'audit documenté ; le rapport de santé n'est donc pas une photographie à jour de la configuration.
- La PR embarque toujours les fichiers compilés Python suivis dans Git en statut supprimé ; vérifier le résultat final du diff et les règles d'exclusion avant fusion.
- Aucun merge, rebase, cherry-pick de snapshots ni déploiement de production.


### Complément MONIA — exactitude du résumé (28 novembre 2026)
- Le résumé du validateur utilisait la longueur maximale d'un historique comme `observation_count`, au lieu de compter les observations de toutes les séries. Pour deux séries de 2 et 3 observations, il annonçait 3 au lieu de 5.
- Extraction de `summarize_monia_series` et correction du total ; test unitaire couvrant deux séries et cinq observations.
- Commits : `0f95604` (correctif), `b62d686` (test).
- Les tests MONIA couvrent désormais les codes vides, les codes dupliqués, les séries attendues manquantes et le comptage total des observations. Exécution CI sur le SHA final encore à confirmer.


## 31. Contrôle de couverture du rapport de santé des sources — 28 novembre 2026

- Ajout d'un validateur en lecture seule : `scripts/validate_sources_health.py`.
- Le validateur compare les sources activées de `data/sources.json` aux lignes de `data/sources-health.json`, et détecte les IDs manquants, inattendus ou dupliqués.
- Six tests unitaires ajoutés dans `tests/test_sources_health.py`.
- Le workflow `KITN Veille Automatisée` exécute désormais ce contrôle après les tests Python. Les sources manquantes dans un snapshot ancien restent un avertissement explicite ; les doublons et lignes inattendues font échouer le contrôle.
- Sur les données actuelles de la branche : 22 sources activées contre 20 lignes de santé ; `alalam_ar` et `hcp_social_indicators_2026` sont absentes du snapshot du 27 novembre.
- Commits : `0962774` (validateur), `0bc833e` (tests), `cefa09d` (workflow), puis mise à jour documentaire.
- Vérification GitHub : scripts, tests et étape CI présents sur la branche. Les tests n'ont pas été exécutés localement ; attendre les workflows déclenchés par le dernier commit pour confirmer leur réussite.
- Aucun appel réseau de collecte, aucune modification de `main`, aucun merge ni déploiement de production.


### Durcissement du validateur de couverture — complément du 28 novembre 2026

- Le contrôle détecte aussi les sources activées sans identifiant, les lignes de santé sans `source_id` et un compteur `active_sources` incohérent avec la configuration.
- Deux tests supplémentaires couvrent l'identifiant absent et le compteur déclaré incorrect.
- Commits : `e38b54e` (validateur renforcé), `b5f9324` (tests).
- Le dernier SHA de la PR est `b5f9324` au moment de cette mise à jour. Aucun workflow ni status check n'est actuellement associé à ce SHA ; les tests ne sont donc pas déclarés réussis.
- Les trois workflows verts précédemment visibles sont attachés à `465fb1b`, pas à cette tête récente.


### Contrôle de fraîcheur du rapport de santé — complément du 28 novembre 2026

- Le validateur signale désormais les rapports âgés de plus de 24 heures, les horodatages absents/illisibles et les dates futures incohérentes.
- La fraîcheur est un avertissement, pas un échec bloquant : la CI ne doit pas être rouge simplement parce que le snapshot de données n'a pas encore été rafraîchi.
- Tests ajoutés pour les snapshots périmés, les horodatages absents, invalides ou futurs et les lignes sans `source_id`.
- Commits : `8e76851` (fraîcheur), `07b2b13` (tests), puis renforcement complémentaire des cas malformés.
- Le seuil est fixé à 24 heures, cohérent avec une veille planifiée deux fois par jour.
- L'état réel du snapshot versionné est toujours à rafraîchir par une collecte ; aucun appel réseau n'a été effectué par ce validateur.


### Vérification croisée de la configuration et de la collecte sur main — 28 novembre 2026

- Correction d'interprétation importante : les deux IDs absents du rapport de la branche d'audit (`alalam_ar` et `hcp_social_indicators_2026`) sont deux sources ajoutées à la configuration de cette branche. Ils ne démontrent pas, à eux seuls, une panne de collecteur.
- Sur `main`, la configuration consultée contient 62 sources, dont 20 activées ; le rapport généré le 28 novembre à 16:19:02 UTC contient bien 20 lignes et couvre les 20 sources activées.
- La collecte programmée sur `main` a réussi au run GitHub Actions **46164483776**, SHA `2a134a8` au démarrage. Le pipeline a exécuté 46 tests Python avec succès, la collecte, puis le build Vite. Le job a ensuite publié ses données générées sur `main` via son mécanisme automatique existant ; aucune écriture manuelle de cette session n'a ciblé `main`.
- Le rapport actuel de `main` conserve 7 erreurs OpenAlex HTTP 429, une erreur MONIA HTTP 403 et un avertissement HCP Emploi. Ces états restent à résoudre ; aucune tentative de contournement du 403.
- L'audit npm exécuté dans le workflow a signalé 2 vulnérabilités (1 modérée, 1 élevée). Le workflow ne bloque pas dessus car la commande utilise `|| true`. Les dépendances doivent être identifiées précisément avant toute mise à jour.
- Ce run concerne exclusivement `main` et ne valide pas les nouveaux changements de la branche d'audit. Au dernier contrôle, aucun run Actions n'était attaché au SHA de tête de la PR.


### OpenAlex — diagnostic précis du coupe-circuit partagé et quotas gratuits — 28 novembre 2026

- Le collecteur utilise un coupe-circuit commun après une réponse HTTP 429. Les requêtes des autres sources thématiques OpenAlex sont alors volontairement interrompues avant tout nouvel appel réseau.
- Avant le correctif, ces interruptions synthétiques pouvaient être enregistrées comme six erreurs HTTP 429 indépendantes. Le collecteur les classe désormais comme **collectes différées / avertissements** lorsqu'elles proviennent du coupe-circuit, en réservant l'état erreur au refus réel ou à une autre panne de la source.
- Test ajouté dans `tests/test_openalex_pagination.py` pour garantir qu'une source ultérieure reçoit un avertissement de report plutôt qu'une erreur fournisseur.
- OpenAlex confirme dans sa documentation officielle (mise à jour le 23 novembre 2026) que l'usage sans clé dispose d'un budget quotidien gratuit de 0,10 USD, tandis qu'une clé gratuite activée porte ce budget à 1 USD/jour et autorise la pagination par curseur. Une clé n'est pas payante et doit rester dans le secret GitHub `OPENALEX_API_KEY`, jamais dans le dépôt.
- Référence : https://help.openalex.org/api/authentication/
- Commits : `ca3abed` (classification des sources différées), `6878294` (test).
- Les tests du nouveau correctif ne sont pas encore confirmés par CI sur la tête actuelle ; aucun appel OpenAlex réel n'a été déclenché par cette modification.


### Optimisation OpenAlex des appels gratuits — 28 novembre 2026

- Les six requêtes thématiques utilisaient `per-page=15` ou `25`, alors que l'API autorise jusqu'à 100 résultats par requête.
- Passage des six requêtes à `per-page=100`, tout en conservant les plafonds applicatifs `max_items` (50 pour la requête générale, 30 pour chaque requête thématique). Le collecteur récupère ainsi davantage de résultats dans le même appel, sans ajouter de pagination ni augmenter le nombre de requêtes par source.
- Test de configuration ajouté pour vérifier les six URLs et le respect du plafond de 100.
- Cette optimisation suit la recommandation officielle OpenAlex d'utiliser `per_page=100` pour mieux utiliser le budget gratuit : https://help.openalex.org/api/authentication/#rate-limits
- Commits : `522b7e2` (configuration), `f1996af` (test).
- Pas de collecte réseau déclenchée par cette modification ; le résultat doit être confirmé dans une exécution du pipeline sur la branche d'audit.


### Inspection des deux commits absents de la branche d'audit — 28 novembre 2026

- La comparaison Git confirme que les deux commits de retard sur `main` sont exclusivement des publications automatiques de données :
  - `2a134a8` — première actualisation planifiée ;
  - `f655503` — seconde actualisation planifiée.
- Les deux touchent cinq chemins : index de recherche source/public, rapport de santé source, statistiques nationales source/public.
- Le second diff inclut environ 107 746 ajouts et 107 746 suppressions dans chacun des deux snapshots statistiques (source et miroir), ainsi que 422 ajouts / 53 suppressions dans le rapport de santé.
- Ce sont des données générées, pas deux correctifs de code. Les intégrer mécaniquement pourrait écraser les snapshots spécifiques à la branche d'audit ou provoquer des conflits volumineux. Aucune synchronisation, fusion ou rebase n'a été tentée.
- Une réconciliation dédiée devra comparer les indicateurs et historiques série par série, intégrer les ajouts HCP/BAM validés et vérifier la cohérence source/public avant toute décision de fusion.

### OpenAlex — tests des délais et des budgets — 28 novembre 2026

- Cinq tests supplémentaires couvrent désormais : `Retry-After` en secondes, `Retry-After` au format HTTP-date, le refus d'attendre plus de 120 secondes, le backoff borné lorsque l'en-tête est invalide et le cas de budget quotidien épuisé.
- Le test de budget quotidien vérifie qu'aucune nouvelle attente/requête n'est lancée et que le coupe-circuit est enregistré.
- Ces tests sont ajoutés au fichier `tests/test_openalex_pagination.py`. Ils ne sont pas déclarés exécutés : aucun statut ni workflow n'est attaché au SHA courant.
- Commit : `511fd8c`.

### Durcissement du schéma de configuration des sources — 28 novembre 2026

- Le validateur rejette désormais les lignes de configuration qui ne sont pas des objets, les valeurs `enabled` qui ne sont pas de vrais booléens et les compteurs `active_sources` booléens (Python traite sinon `True` comme l'entier 1).
- Les nouveaux cas sont intégrés au résultat `coverage_complete` et au code de sortie bloquant.
- Trois tests supplémentaires couvrent ces entrées malformées.
- Le fichier de tests santé contient maintenant 15 tests ; le fichier OpenAlex contient 15 tests.
- Commits : `f283e2a`, `4a55d0b`, `3d19962`.
- Les statuts CI du commit final restent absents ; ces tests ne sont pas déclarés exécutés.

### Audit structurel des 342 séries régionales — 28 novembre 2026

Lecture statique du snapshot de la branche d'audit (aucun appel aux fournisseurs) :
- 342 séries déclarées et 342 objets présents ; 342 clés uniques.
- 234 séries trimestrielles EMO et 108 séries de recensement/enquête HCP Social.
- 930 observations historiques au total.
- 13 codes géographiques et 13 codes d'indicateurs.
- 2 URL sources HTTPS.
- Aucun champ obligatoire manquant, aucune période dupliquée ou désordonnée, aucune valeur non numérique/non finie, aucun décalage entre `latest` et la dernière observation.
- Les deux fichiers `data/regional-statistics.json` et `public/data/regional-statistics.json` ont le même SHA Git, donc le même contenu versionné.
- Ajout de `scripts/validate_regional_statistics.py` et de tests de snapshot pour automatiser ces contrôles.
- Commits : `472f7e9`, `db85379`.
- Le snapshot analysé est daté du 27 novembre 2026 à 20:01 UTC ; ce contrôle structurel ne prouve pas que les données sont les plus récentes publiées par le HCP.

### Audit de l'index de recherche scientifique et documentaire — 28 novembre 2026

- 269 documents dans l'index, compteur déclaré cohérent.
- Aucun identifiant, DOI ou URL en doublon.
- Aucun titre, source ou pôle de classification manquant.
- 3 fiches `manual_studio` n'ont volontairement pas d'URL publique ; aucune fiche externe n'est dépourvue d'URL.
- 24 dates futures sont explicitement marquées `date_future_a_verifier` et `date_anomalie=true`.
- 20 dates sont absentes, 156 documents n'ont pas de DOI, 58 n'ont pas d'auteurs et 32 n'ont pas de résumé : ce sont des lacunes de métadonnées à enrichir, pas des doublons.
- 27 classifications sont de confiance faible ; 70 moyennes et 172 élevées.
- Les miroirs `data/index/search-index.json` et `public/data/index/search-index.json` ont le même SHA Git.
- Ajout du validateur `scripts/validate_search_index.py` et des tests `tests/test_search_index_quality.py`.
- Commits : `65634e2`, `3aa83f2`.


### Audit du jeu national de statistiques — 28 novembre 2026

- Lecture complète du blob Git du snapshot national (sans appel aux fournisseurs) : 853 indicateurs déclarés et 853 objets présents ; 80 186 observations historiques.
- Répartition : 842 indicateurs économie/finances publiques et 11 indicateurs société/développement humain. Les cinq sources déclarées sont représentées.
- Identifiants et codes d'indicateur uniques ; aucun champ essentiel manquant ; toutes les URL de source sont en HTTPS.
- Aucun historique vide, aucune période dupliquée ou désordonnée, aucune valeur non numérique/non finie, aucun décalage entre `latest` et la dernière observation ni entre `previous` et l'avant-dernière.
- Les formats de période réellement présents sont hétérogènes et légitimes : années numériques, années textuelles, périodes scolaires, trimestres, mois et dates journalières. Le validateur les traite comme des clés de période textuelles sans les convertir arbitrairement en nombres.
- Les blobs de `data/statistics.json` et `public/data/statistics.json` ont exactement le même SHA Git : les deux snapshots sont identiques.
- Snapshot daté du 27 novembre 2026 à 20:01:29 UTC : audit structurel uniquement, pas une preuve de fraîcheur auprès de chaque fournisseur.
- Ajout de `scripts/validate_statistics_data.py` et de 10 tests dans `tests/test_statistics_data_quality.py`.
- Le workflow PR exécute désormais explicitement les validateurs national, régional et index de recherche après la suite unitaire.
- Commits : `8e5d740` (validateur), `7d77def` (tests), puis mise à jour du workflow et de cette feuille de route.
- Les tests Python et la CI sur la tête courante ne sont pas encore confirmés ; le build Cloudflare Pages est en cours de vérification.


### Contrôle de rendu de la prévisualisation — 28 novembre 2026

- Déploiement Pages confirmé sur le commit `9716195` : https://154979d3.kitn.pages.dev (prévisualisation de branche, pas production).
- Extraction du contenu rendu sur les routes directes : la Bibliothèque affiche bien 37 notices, 5 sources, 36 résumés, 7 notices à vérifier, 0 titre/source manquant et 0 doublon potentiel ; les collections et liens institutionnels sont présents.
- La route Academy contient bien le tableau de progression (DGSN, IRAT, concours administratifs), les deux modules de cours du parcours DGSN et le QCM ; l'extracteur de page peut aussi remonter la section Recherche masquée, donc son texte brut ne doit pas être interprété comme l'écran visible sans contrôle navigateur.
- Maroc en chiffres expose les séries et les filtres ; les pages sont rendues dans le HTML de prévisualisation. Le contrôle par navigateur interactif (clics, console, largeur mobile et RTL) n'a pas été exécuté : l'automatisation navigateur n'a pas démarré, et aucun crédit ni service payant n'a été ajouté.
- Sur le SHA contrôlé, Cloudflare Pages est réussi ; le build Workers était encore en cours au dernier relevé. Aucun workflow GitHub Actions n'est attaché aux derniers commits créés via l'intégration ; la suite Python n'est donc pas certifiée sur cette tête.
- Aucun changement de production, aucun merge, aucun rebase.


## Correctifs complémentaires des validateurs et déclenchement CI — 28 novembre 2026

### Défauts corrigés
- Le validateur national et le validateur régional appelaient directement `math.isfinite()` sur les entiers Python. Un entier arbitrairement grand pouvait lever `OverflowError` et interrompre le validateur au lieu de produire une anomalie de qualité.
- Les deux validateurs utilisent désormais un contrôle numérique défensif : booléens, types non numériques, valeurs non finies et entiers trop grands sont rejetés sans faire planter le contrôle.
- Le validateur régional vérifie désormais explicitement que `latest` est un objet d'observation et que `previous`, lorsqu'il est renseigné, est un objet d'observation cohérent. Avant ce correctif, certains types malformés pouvaient échapper au contrôle.
- Tests de non-régression ajoutés pour les entiers de 10 000 chiffres dans les jeux national et régional, ainsi que pour les pointeurs régionaux `latest/previous` malformés.

### Fiabilisation des déclenchements
- Le workflow Python dédié surveille maintenant `scripts/**` en plus du pipeline et des tests : une modification d'un validateur déclenche donc aussi les tests Python.
- Les workflows Python et de validation complète surveillent maintenant `docs/**`, afin que la mise à jour de la feuille de route et des documents de contrôle déclenche une validation traçable.
- Les workflows restent en lecture seule sur les pull requests. Aucun secret n'a été lu ou modifié.

### Commits de cette session
- `0b9565e` — déclenchement des tests Python lors des modifications de scripts.
- `b9aedc5`, `4610c8f` — protections numériques des validateurs national et régional.
- `d4b6ce3`, `d231e20` — tests de non-régression associés.
- `42dc139`, `4349607` — déclenchement CI sur les modifications de documentation.
- Ces commits sont sur la branche d'audit. La présence des fichiers et des commits a été vérifiée sur GitHub.

### État de validation à ne pas surinterpréter
- Au dernier contrôle après ces changements, les endpoints de statut et de runs interrogés ne retournaient encore aucun status check ni workflow associé aux nouveaux commits.
- Les nouveaux tests ne sont donc **pas déclarés réussis**. Il faut attendre ou obtenir une exécution GitHub Actions sur la tête exacte, puis lire les logs des éventuels échecs.
- La correction du validateur ne signifie pas que les 853 indicateurs nationaux ou les 342 séries régionales ont été revalidés par une exécution CI récente.
- Aucun merge, rebase, cherry-pick, changement de `main`, déploiement de production ou service payant.

### Prochaines actions obligatoires
1. Confirmer la tête exacte de la PR et les workflows déclenchés par les commits de cette session.
2. Exécuter et corriger toute la suite Python, les validateurs national/régional/index/sources, les tests frontend et les builds Vite/Astro.
3. Examiner les logs des workflows ; ne jamais considérer un ancien run vert comme preuve pour un SHA plus récent.
4. Poursuivre l'audit des collecteurs et de la provenance des données, puis les tests navigateur mobile/RTL et la revue de sécurité.


## Durcissement supplémentaire des validateurs et des contrats CI — 28 novembre 2026

### Défauts supplémentaires corrigés
- Le validateur régional utilisait une appartenance à un ensemble pour contrôler `geography_level`. Une valeur malformée de type liste ou objet pouvait déclencher `TypeError` et arrêter le contrôle. Il exige désormais une chaîne avant de vérifier les valeurs `region` / `country`.
- Le validateur de l'index documentaire utilisait également une appartenance à un ensemble pour `confiance_classification`. Une valeur JSON malformée de type liste ou objet pouvait interrompre le validateur. Le type chaîne est maintenant vérifié avant l'appartenance.
- Le parseur d'URL du validateur documentaire pouvait lever `ValueError` sur certaines URL malformées (ex. IPv6 entre crochets incomplets). La validation passe maintenant par une fonction défensive qui retourne une anomalie au lieu de faire planter le contrôle.
- Tests de non-régression ajoutés pour les valeurs géographiques non textuelles, les niveaux de confiance non textuels et les URL malformées.

### Contrats CI rendus testables
- Le test `tests/workflow-coverage.test.js` vérifie maintenant les chemins qui déclenchent la validation PR principale (pipeline, scripts, tests, documentation, données source et miroirs publics).
- Il vérifie aussi les déclencheurs du workflow Python dédié, l'exécution des validateurs de publications, les tests frontend, le build Vite et le build Astro.
- Un contrôle vérifie que les permissions de validation PR restent en lecture seule et que le job de collecte n'est pas exécuté sur une pull request.
- Un contrôle protège contre la récursion des collectes : les pushes automatiques de données ne sont pas ajoutés aux chemins du déclencheur push principal.

### Commits de cette session
- `90f8dad` — validation défensive de `geography_level`.
- `8922a63` — validation défensive de la confiance et des URL de l'index.
- `2bc8ac7`, `89cfb3d` — tests de non-régression.
- `8d921fb`, `a940e3c`, `567aa5b`, `c4a32ce`, `00b6e61`, `a72dbd7` — renforcement puis correction du contrat de tests CI.
- Les fichiers et commits sont présents sur la branche d'audit. Aucun test n'est déclaré exécuté localement ou sur GitHub pour le SHA final.

### Pourcentage d'avancement — méthode de suivi
- Estimation globale vers une version réellement finalisée : **41 %** (contre 40 % au point de contrôle précédent).
- Cette estimation porte sur la réalisation, la validation, l'intégration et la préparation de production des chantiers fonctionnels ; elle ne dépend ni du nombre de commits ni du nombre de lignes modifiées.
- Les validateurs sont implémentés et couverts par des tests, mais la validation CI sur la tête actuelle n'est pas encore prouvée. Les collectes réelles, la revue des sources, les tests navigateur mobile/RTL, la sécurité, la réconciliation Git et la mise en production restent des travaux significatifs.
- Ne pas augmenter ce pourcentage sur la seule base d'un correctif de code : une hausse nécessite une preuve de validation ou l'achèvement mesurable d'un chantier.

### État Git et validation
- La tête de la PR #22 a été mise à jour par les commits de cette session ; la comparaison avec `main` doit être recalculée après le dernier commit.
- La PR demeure en brouillon et non fusionnée. Aucun déploiement de production.
- Les endpoints de statuts et de workflows associés aux SHA contrôlés ne fournissent pas de preuve de réussite CI. La validation reste en attente.


### Point de contrôle après les derniers commits — 28 novembre 2026
- Tête vérifiée : `65551b99a41f72556e4b9e87b3343fc72c4e4f3d`.
- PR #22 : 869 commits, 94 fichiers modifiés, toujours en brouillon, non fusionnée ; GitHub retourne `mergeable=false`.
- Comparaison Git recalculée : 869 commits en avance sur `main`, 2 commits de `main` absents de la branche ; état `diverged`.
- Le endpoint de statuts ne retourne aucun check et le endpoint de runs associé à ce SHA ne retourne aucun workflow. Aucun résultat CI vert ou rouge n'est donc disponible à ce point de contrôle.
- La hausse de l'estimation globale reste limitée à 41 % : le durcissement du code est réel, mais l'exécution effective de la suite et les chantiers de validation/production restent à accomplir.



## Mise à jour — validation stricte des URL sources statistiques (28 novembre 2026)

### Défaut corrigé
- Les validateurs national et régional vérifiaient uniquement que `source_url` commençait par le texte `https://`. Cette vérification acceptait des valeurs sans hôte (ex. `https:///missing-host`) et pouvait laisser passer des chaînes malformées.
- Ajout d'un parseur défensif fondé sur `urllib.parse.urlparse` : une URL doit être une chaîne non vide, utiliser HTTPS et contenir un nom d'hôte ; les URL malformées qui déclenchent `ValueError` sont rejetées sans interrompre le validateur.
- Les deux validateurs utilisent maintenant la même règle de qualité pour les URL des sources statistiques.
- Tests de non-régression ajoutés pour HTTP, URL HTTPS sans hôte, IPv6 malformé et type JSON non textuel.
- Les URL officielles HCP déjà présentes dans les 342 séries restent inchangées ; aucune donnée ni provenance n'a été réécrite.

### Fichiers et commits
- `scripts/validate_statistics_data.py` — `0d040cf`
- `scripts/validate_regional_statistics.py` — `2f4233e`
- `tests/test_statistics_data_quality.py` — `b6687b3`
- `tests/test_regional_statistics_data.py` — `1661f1b`
- Les quatre fichiers ont été relus sur la branche et la présence des helpers/tests a été vérifiée. Les tests Python n'ont pas été exécutés dans cet environnement.

### État de validation et progression
- Tête de PR après ces changements : `1661f1b5ca2cec84a8e1f4ecf81db814375a102b`.
- PR #22 : 874 commits en avance sur `main` (à recalculer si de nouveaux commits arrivent), 2 commits en retard, 94 fichiers modifiés, brouillon et non fusionnée.
- Les endpoints GitHub de statuts et de workflows ne retournent aucun résultat pour cette tête ; aucun succès CI n'est revendiqué.
- Progression globale inchangée : **41 %**. Le correctif renforce les garde-fous mais ne remplace pas l'exécution CI ni la validation des sources et données en conditions réelles.
- Aucun merge, rebase, changement de `main`, déploiement de production, achat ou service payant.


## Correctif du contrôle de couverture du rapport de santé — 28 novembre 2026

- Défaut identifié : `active_sources` dans `sources-health.json` est le nombre de lignes réellement enregistrées dans le rapport d'exécution (20), et non le nombre de sources actuellement activées dans `sources.json` (22).
- L'ancien validateur comparait ce compteur à la configuration (22) au lieu du nombre de lignes du rapport (20). Le snapshot partiel connu déclenchait donc à tort une erreur bloquante, alors que la documentation prévoyait de signaler les deux sources absentes comme avertissement.
- Correction : le compteur déclaré est désormais comparé au nombre de lignes de santé. La couverture des sources configurées reste contrôlée séparément par `missing_source_ids` et reste incomplète tant que les deux sources ne sont pas rapportées.
- Tests ajoutés : distinguer un rapport partiel correctement compté d'un compteur incohérent, et vérifier le snapshot versionné (20 lignes, 20 déclarées, deux sources manquantes).
- Fichiers : `scripts/validate_sources_health.py`, `tests/test_sources_health.py`.
- Commits : `9d8ac5a`, `35f6be1`, `e1e5f16`.
- Relecture des fichiers et du snapshot effectuée sur la branche. Exécution Python/CI sur la tête exacte encore à obtenir ; aucune réussite de test n'est revendiquée.
- Impact : ce correctif retire un faux échec sur le compteur du rapport, sans masquer l'absence de `alalam_ar` et `hcp_social_indicators_2026`.
- Progression globale inchangée à ce stade : **41 %**.


### Extension — cohérence des compteurs de santé

- Le contrôle vérifie maintenant les totaux agrégés et par source (entiers non négatifs, sans booléens), refuse qu'une source annonce plus d'éléments acceptés que récupérés et compare les totaux du rapport aux sommes des lignes lorsqu'elles sont disponibles.
- Tests ajoutés pour les compteurs booléens, les compteurs par source impossibles et les agrégats incohérents.
- Le snapshot versionné reste cohérent : 662 récupérés et 120 acceptés, totaux identiques aux sommes des lignes.
- Fichiers concernés : `scripts/validate_sources_health.py`, `tests/test_sources_health.py`, `docs/audit-sources-inventory-2026-11-28.md`.
- Commits supplémentaires : `6b92dbe`, `dba45c2`, `4e598b6`, `07dcfa0`.
- Relecture du code et contrôle des valeurs du snapshot effectués ; tests et CI non exécutés sur la dernière tête.


## Point de reprise consolidé — fin de session (28 novembre 2026)

### Avancement
- Estimation globale révisée à **42 %** : les correctifs de validation statistique et de cohérence du rapport de santé sont implémentés et documentés. Cette hausse ne signifie pas que la CI a été validée sur la tête courante.
- Les deux validateurs statistiques exigent désormais des URL HTTPS absolues avec hôte.
- Le validateur de santé compare `active_sources` au nombre de lignes du rapport (et non au nombre de sources activées dans le registre), puis distingue les sources manquantes de l'incohérence du compteur.
- Les compteurs de collecte sont vérifiés : entiers non négatifs, booléens refusés, acceptés ne dépassant pas récupérés, agrégats cohérents avec les lignes.
- Tests de non-régression ajoutés pour ces cas, y compris le snapshot réel du dépôt : 22 sources activées, 20 lignes déclarées, deux sources absentes du rapport, totaux 662 récupérés / 120 acceptés.

### Dernier état Git vérifié
- Branche : `audit/kitn-quality-review-2026-11`.
- PR #22, tête : `32678c44dcb5f16261ceb8a9b45cc4a2babbf083`.
- Comparaison à `main` : 885 commits en avance, 2 en retard, divergence ; 94 fichiers modifiés.
- PR toujours en brouillon, non fusionnée, `mergeable=false`.
- Aucun workflow ni statut CI associé à cette tête exacte dans les résultats consultés. Les derniers workflows verts retrouvés sont sur un ancien SHA et ne valident donc pas ces modifications.
- Les cinq fichiers `__pycache__` listés dans le diff sont des suppressions par rapport à la base, pas des ajouts de caches à conserver.
- Aucun merge, rebase, push sur `main`, déploiement de production ou service payant.

### À faire en priorité
1. Obtenir une exécution CI sur la tête exacte et corriger chaque échec ; exécuter également les tests Python et frontend/build sur le même SHA.
2. Reprendre la couverture des 22 sources activées : actualiser le rapport de santé et traiter les deux sources absentes.
3. Résoudre les incidents fournisseurs sans contournement : OpenAlex 429 (secret gratuit activé/quota), BAM MONIA 403 (accès autorisé ou alternative officielle), HCP zéro document exploitable.
4. Vérifier les données statistiques nationales/régionales et les 1 048 séries candidates BAM CKAN par provenance, granularité, unités et périodes.
5. Compléter l'audit documentaire de l'index, les espaces publics et Academy, puis tests navigateur/mobile/RTL/accessibilité.
6. Audit sécurité/performance et validation Cloudflare préproduction ; fusion/déploiement seulement après autorisation explicite.

### Commits de cette séquence
`0d040cf`, `2f4233e`, `b6687b3`, `1661f1b`, `cef39b2`, `9d8ac5a`, `35f6be1`, `e1e5f16`, `85f60fd`, `f3b36b4`, `6b92dbe`, `dba45c2`, `4e598b6`, `07dcfa0`, `32678c4`.


## Extension du contrôle de couverture — identifiants et compteurs incomplets (28 novembre 2026)

- Les identifiants de source doivent maintenant être de véritables chaînes non vides. Les nombres, listes et autres types JSON ne sont plus convertis silencieusement en identifiants textuels.
- Quand un total global `total_fetched` ou `total_accepted` est déclaré, chaque ligne du rapport doit fournir le compteur correspondant. Une ligne manquante ne peut plus désactiver implicitement la vérification de somme.
- `coverage_complete` tient désormais compte des compteurs invalides et des agrégats incohérents, en plus de l'alignement des identifiants.
- Trois tests supplémentaires couvrent les identifiants non textuels, les compteurs par ligne manquants et la couverture faussement complète malgré un total incohérent.
- `tests/test_sources_health.py` compte maintenant 24 méthodes de test.
- Vérification statique du snapshot : 20 lignes ; 20 compteurs déclarés ; 662 éléments récupérés (somme des lignes = 662) ; 120 acceptés (somme des lignes = 120) ; aucune ligne sans compteur fetched/accepted.
- Fichiers : `scripts/validate_sources_health.py`, `tests/test_sources_health.py`.
- Commits de correction : `e1b861c`, `7ead7de`, `e54405c`.
- Le code et les tests ont été relus sur la branche ; l'exécution des tests et la CI sur la tête courante restent à obtenir.
- Progression globale : **42 %** (inchangée ; correctif de qualité additionnel, non validé par exécution).


## Contrôle HCP régional — lecture seule par défaut et couverture exacte (28 novembre 2026)

- Défaut corrigé : `scripts/validate_hcp_emo_regional_live.py` écrivait les deux snapshots `data/` et `public/data/` même lorsqu'il était invoqué depuis le workflow PR présenté comme lecture seule.
- Le validateur n'écrit plus rien par défaut ; l'écriture est opt-in avec `--write`. Le workflow de prévisualisation HCP utilise explicitement ce paramètre pour conserver les fichiers comme artefacts de revue.
- La validation exige maintenant une et une seule série pour chaque combinaison indicateur × périmètre (national/urbain/rural) × région. Les doublons et combinaisons manquantes/inattendues bloquent la génération du snapshot.
- La série témoin de Dakhla est recherchée avant toute écriture, afin qu'une absence de cet élément ne laisse pas un artefact partiel déjà produit.
- Quatre tests Python couvrent l'absence d'écriture par défaut, l'opt-in explicite, l'identité des deux miroirs et le rejet d'une combinaison dupliquée. Un test frontend vérifie la commande sans `--write` dans le workflow PR et avec `--write` dans le workflow de prévisualisation.
- Vérification statique des fichiers et des appels de workflow effectuée. Les tests Python/Node et les workflows GitHub Actions n'ont pas été exécutés sur la tête courante.
- Progression globale estimée : **43 %**. Cette hausse reflète une correction concrète du comportement d'écriture et un contrôle de couverture plus strict ; elle ne vaut pas validation CI.
- État avant l'ajout du présent checkpoint documentaire : branche `audit/kitn-quality-review-2026-11`, PR #22, SHA `04ea8a5eed1356057657f2f07af3d97c4592d86c`, 900 commits en avance et 2 en retard sur `main`, 95 fichiers modifiés, PR brouillon/non fusionnée/non mergeable.
- Aucun merge, rebase, changement de `main` ni déploiement de production.

### À poursuivre
1. Obtenir une CI sur la tête exacte, exécuter les suites Python/Node et les builds Vite/Astro, corriger chaque échec.
2. Actualiser le rapport de santé des sources et traiter les sources activées absentes du snapshot.
3. Vérifier les collecteurs et leur provenance/fraîcheur réelle (OpenAlex, HCP, BAM MONIA/CKAN, MEF, World Bank, etc.).
4. Vérifier la qualité métier des séries nationales/régionales et des jeux BAM, puis la bibliothèque/index documentaire.
5. Finaliser les espaces publics, Academy, navigation, mobile, RTL arabe, accessibilité et sécurité.
6. Audit de performance, configuration Cloudflare, sauvegardes, préproduction ; fusion et déploiement seulement avec autorisation explicite.


## Durcissement complémentaire HCP et workflow manuel (28 novembre 2026)

- Le contrôle régional vérifie désormais l'unicité et l'exhaustivité des combinaisons indicateur × périmètre × région, et vérifie la série témoin de Dakhla avant toute écriture.
- Le workflow `HCP EMO Live Validation` avait un déclencheur `workflow_dispatch` mais son unique job était conditionné uniquement aux événements `pull_request` : le lancement manuel ne faisait donc rien. La condition accepte maintenant `workflow_dispatch` et le checkout utilise `github.head_ref || github.ref_name`.
- Tests ajoutés/renforcés : quatre tests Python pour le validateur régional ; tests Node pour la voie de déclenchement manuel et l'option `--write` explicite.
- Le workflow de validation PR reste sans écriture de fichiers versionnés ; le workflow de prévisualisation HCP utilise `--write` pour produire les artefacts de revue.
- Relecture statique du script, des tests et des workflows effectuée. Aucune exécution CI ni lancement manuel n'a été observé sur le SHA courant.
- Progression globale maintenue à **43 %** : amélioration fonctionnelle et tests ajoutés, mais validation automatisée toujours en attente.



## État de contrôle après les corrections HCP (28 novembre 2026)

- SHA vérifié avant ce checkpoint : `5b7efb11b86891053b6017837401c69b3f707e6f`.
- PR #22 : 908 commits en avance, 2 en retard sur `main` ; 95 fichiers modifiés ; brouillon, non fusionnée, non mergeable.
- Contrôles statiques des fichiers : 4 tests Python dans `tests/test_hcp_regional_live_validator.py`, 7 tests Node dans `tests/workflow-coverage.test.js` ; invocation PR sans `--write`, workflow preview avec `--write`, déclenchement manuel configuré.
- Aucun statut de commit et aucun workflow associé au SHA vérifié. Ces tests sont ajoutés mais pas exécutés ; les builds ne sont pas validés.
- Aucun fichier `__pycache__` ne reste dans l'arbre de la branche ; les cinq fichiers de bytecode apparaissent comme suppressions par rapport à `main`.
- Progression globale : **43 %**.

## Contrôle défensif des résultats du collecteur HCP régional (28 novembre 2026)

- Nouveau défaut corrigé : le validateur live construisait des ensembles directement à partir des champs du collecteur. Une valeur JSON inattendue (liste/objet à la place d'un code) pouvait lever une exception Python non contrôlée ; des éléments ou avertissements mal formés pouvaient également interrompre le contrôle avant son diagnostic.
- Le validateur contrôle maintenant explicitement les conteneurs retournés par le collecteur, les objets de résultat, les listes de séries et d'avertissements, les codes indicateur/périmètre/région, les historiques non vides, chaque observation et la cohérence de `latest` avec la dernière observation.
- Les structures mal formées sont rejetées avec un message précis avant toute écriture. Le mode lecture seule par défaut et l'écriture explicite `--write` restent inchangés.
- Cinq tests de non-régression supplémentaires couvrent : dimension non textuelle/non hashable, observation d'historique non objet, pointeur `latest` périmé, résultat collecteur non objet et avertissement non textuel.
- Le fichier de tests HCP régional contient maintenant neuf méthodes de test. Les fichiers modifiés ont été relus sur la branche ; aucune exécution de ces tests ni CI sur la tête exacte n'est revendiquée.
- Progression globale maintenue à **43 %** : durcissement utile, mais la couverture métier réelle et les validations CI restent à faire.
- Aucun merge, rebase, changement de `main`, déploiement de production ou activation d'un service payant.

### HCP EMO — validation numérique et périodes (28 novembre 2026)
- Le validateur live contrôlait la structure des observations, mais pas encore le type ni la finitude de `value`. Une chaîne numérique, un booléen, `NaN`, `Infinity` ou un entier extrême pouvait atteindre le chemin de validation.
- Ajout de `_is_finite_number` : seuls les nombres finis ou `null` explicite sont admis ; les booléens et les entiers provoquant `OverflowError` sont rejetés proprement.
- Chaque période doit respecter le format trimestriel `T1/AAAA` à `T4/AAAA` ; une expression régulière mal échappée repérée lors de la relecture a été corrigée avant de terminer la modification.
- Quatre tests de non-régression ajoutés : chaîne numérique, booléen/NaN/Infinity, entier de 10 000 chiffres et trimestre mal formé. Le fichier contient maintenant 13 méthodes de test.
- Fichiers relus après modifications sur la branche ; les tests et workflows ne sont pas encore confirmés sur la tête actuelle. Le dernier statut CI consulté avant ces changements était vide (aucun workflow associé au SHA antérieur).
- Progression globale maintenue à **43 %** : cette correction améliore l'intégrité du validateur, mais ne remplace ni la validation CI ni l'audit des données réelles.
- Aucun merge, rebase, changement de `main`, déploiement de production ou service payant.

- **Complément HCP EMO live** : validation de la chronologie de chaque historique (périodes uniques et ordonnées) et des indicateurs de qualité (standard, medium_significance, not_available, insufficient_significance). Les types non textuels sont rejetés proprement avant écriture.
- Trois tests supplémentaires couvrent les périodes dupliquées/désordonnées, un indicateur de qualité inconnu et un indicateur de qualité non hashable. Les fixtures utilisent désormais les métadonnées de qualité réellement produites par le parseur PDF.
- Le fichier tests/test_hcp_regional_live_validator.py contient maintenant **16 méthodes de test**. Relecture distante du code et des fixtures effectuée ; aucune exécution de la suite ou CI sur la tête exacte n'est revendiquée.


## Horodatages du rapport de santé — contrat strict (28 novembre 2026)

- Le validateur Python n'acceptait pas uniquement les dates ISO complètes avec fuseau : datetime.fromisoformat pouvait aussi interpréter une date seule ou une heure locale sans fuseau comme un instant exploitable.
- Le contrôle exige désormais une date-heure complète avec secondes et fuseau explicite (Z ou décalage ±HH:MM). Les dates seules et horodatages naïfs deviennent invalid_timestamp et ne sont jamais évalués comme frais.
- Les décalages horaires explicites restent acceptés et sont comparés correctement en UTC.
- Quatre tests de non-régression ajoutés : date seule refusée, horodatage sans fuseau refusé, décalage explicite accepté, date calendrier impossible et décalage horaire invalide refusés.
- Vérification de code distante effectuée sur la branche. Les tests ne sont pas exécutés localement dans cette session ; aucun statut CI n'est revendiqué tant qu'un workflow n'a pas confirmé le SHA exact.
- Progression globale maintenue à **43 %** : durcissement ciblé du contrat temporel, sans preuve nouvelle sur la collecte réelle ni sur le fonctionnement complet du site.


## Point de reprise — fin de session (28 novembre 2026)

- Dernière tête de branche avant ce point documentaire : `59825858e1d1d50a8dfaf62dfd85884039773de0`.
- PR #22 : ouverte, brouillon, non fusionnée, non mergeable ; 95 fichiers modifiés.
- Comparaison avec `main` : 933 commits en avance et 2 en retard ; historique divergent. Ne pas rebaser/forcer ni fusionner sans revue de l'historique.
- Contrôle du SHA exact : aucun statut de commit et aucun workflow GitHub Actions associé (0 exécution trouvée avec le filtre `head_sha`). Les workflows verts visibles sur des SHA antérieurs ne valident pas les derniers changements.
- `tests/test_sources_health.py` contient 28 méthodes de test après l'ajout des quatre cas de timestamp. Elles n'ont pas été exécutées dans cette session.
- Vérification ciblée indépendante du motif de date : formats UTC, décalage explicite et fractionnaire reconnus ; date seule, heure naïve et format incomplet rejetés. Les dates calendrier impossibles et offsets hors limites sont ensuite rejetés par le parseur datetime.
- Progression globale inchangée : **43 %**. Le chantier reste dominé par les validations de bout en bout, la collecte réelle des sources, l'intégration des six espaces, le déploiement et la réconciliation Git.
- Aucun merge, rebase, changement de `main`, déploiement de production ou activation de service payant.


### Audit croisé des horodatages de santé — 28 novembre 2026

- Revue croisée Python / JavaScript : le parseur navigateur acceptait encore une date seule (sans heure ni fuseau), alors que le validateur Python venait d'être durci. Ce décalage de contrat est corrigé : les deux couches exigent désormais une date-heure complète avec fuseau explicite.
- Les deux parseurs rejettent les dates impossibles, les heures hors limites et les offsets dépassant ±14:00. Les états invalides restent « unknown » côté interface et « invalid_timestamp » côté validateur statique.
- Tests frontend ajoutés pour date seule, heure sans fuseau, offset +25:00 et offset +14:30.
- Tests Python : quatre cas de timestamp ont été replacés dans la classe unittest. L'audit avait révélé qu'ils étaient situés après le bloc `if __name__ == "__main__"` et n'étaient donc pas découverts par unittest discovery ; ils sont maintenant enregistrés comme méthodes de test. Un cas supplémentaire couvre l'offset +14:30.
- État vérifié à la fin du lot : 28 méthodes de test Python présentes avant le garde principal ; 17 tests frontend dans `tests/source-health.test.js`.
- Limite de validation : aucun workflow GitHub Actions n'a été trouvé pour les SHA modifiés dans cette session. Le clonage réseau depuis l'environnement de travail n'a pas été possible ; les suites complètes ne sont donc pas déclarées exécutées.
- Dernier commit de code/tests de ce lot : `363ccb0a8ca275b5a58501d9ea9b66eef5ab22c7`.
- Progression globale : **44 %**. Cette hausse reflète la correction d'un défaut de couverture des tests et l'alignement effectif du contrat de fraîcheur dans les deux couches, pas une validation CI ou une collecte réelle.
- Aucun merge, rebase, changement de `main`, déploiement de production ou service payant.



## Rectification de l'état Git et de la CI — contrôle du 28 novembre 2026 (tête 04761fd)

Les sections historiques ci-dessus décrivent des contrôles effectués à des têtes antérieures. Elles ne doivent pas être lues comme l'état courant. Le contrôle direct du PR #22 et du comparatif GitHub remplace les anciens nombres contradictoires.

### État Git faisant autorité pour cette reprise
- Branche : `audit/kitn-quality-review-2026-11`.
- PR #22 : ouverte, brouillon, non fusionnée, `mergeable=false`.
- Tête exacte : `04761fdba81e1a243f09e3cdda82cbefe9e99cdb`.
- Comparaison avec `main` : **940 commits en avance et 2 en retard**, statut `diverged`; base commune `08a51613ae4c5c795767ccb8a9cd89a590b58394`.
- Métadonnées PR : **95 fichiers modifiés**, 316 241 ajouts et 265 324 suppressions. Ces chiffres remplacent les anciennes mentions de 81/94 fichiers, 714/885/933 commits et les anciens totaux d'ajouts/suppressions.
- Les deux commits absents de la branche sont toujours des mises à jour automatiques de données sur `main`. Aucun rebase, cherry-pick isolé de snapshots, merge ou modification de `main` n'a été effectué.

### CI sur la tête exacte
- Le contrôle de statut combiné du SHA `04761fd...` retourne zéro status check.
- La recherche des exécutions GitHub Actions associées à ce SHA retourne zéro workflow.
- Cela signifie **non vérifié**, et non « tests échoués » ou « tests réussis ». Les validations historiques vertes sur des SHA antérieurs ne certifient pas cette tête.
- Les tests complets Python/Node, les builds Vite/Astro et les validateurs live restent donc à exécuter sur un environnement capable de récupérer la branche. Le clonage depuis l'environnement de travail de cette session a échoué sur la résolution DNS de `github.com`.

### Contrôle du correctif de santé temporelle
- Le parseur JavaScript et le validateur Python exigent maintenant une date-heure complète avec fuseau explicite et bornent les offsets à ±14:00.
- `tests/test_sources_health.py` contient 28 méthodes avant le bloc principal ; `tests/source-health.test.js` contient 17 tests.
- Le placement des méthodes Python après `unittest.main()` a été corrigé. Les cas de date seule, timestamp naïf et offset invalide sont couverts dans les fichiers.
- Il s'agit d'une vérification statique du code et de la présence des tests ; aucune exécution complète n'est revendiquée.

### Prochaines actions prioritaires, sans répétition
1. Rendre la CI reproductible sur la tête actuelle : déclencher/obtenir les workflows sur le SHA exact, puis corriger et rerun chaque échec.
2. Auditer le diff réel de 95 fichiers, surtout les deux énormes snapshots `statistics.json` ; ne pas se fier aux anciennes tailles.
3. Exécuter les suites Python et Node, build Vite, validations de données et build Astro/Worker séparément.
4. Reprendre les sources : 22 activées, 20 lignes dans l'ancien rapport santé ; OpenAlex 429, MONIA 403, et deux sources activées absentes du rapport ancien.
5. Vérifier la provenance métier des statistiques nationales/régionales et des séries BAM candidates, puis la bibliothèque/index.
6. Faire les tests navigateur/mobile/RTL/accessibilité, audit sécurité/performance, puis seulement la préproduction Cloudflare.
7. Réconcilier la divergence Git avec une stratégie revue ; fusion et production uniquement après autorisation explicite.

**Règle de lecture :** pour l'état courant, utiliser ce checkpoint et vérifier à nouveau le SHA avant toute action. Les anciens checkpoints restent l'historique des changements, pas une photographie actuelle.



## Vérification approfondie de l'historique GitHub Actions — 28 novembre 2026

Une consultation de la liste complète des exécutions par branche apporte une nuance importante aux contrôles de statut précédents :

- Les trois workflows les plus récents visibles pour la branche sont tous **réussis** : `Tests` (run `46107496798`), `KITN Veille Automatisée` (run `46107496813`) et `HCP EMO Live Validation` (run `46107496789`).
- Les trois runs ont été créés le **28 novembre 2026 à 04:25:48 UTC** et utilisent comme `head_sha` le commit de merge synthétique PR `465fb1b32ce9f90a69410a47b099faca694b8b28`, dont le commit source s'intitule `Test accessible document modal controls`.
- Le run `Tests` a réussi l'étape `python -m unittest discover -s tests -v`.
- Le run `KITN Veille Automatisée` a réussi les tests Python, les deux validateurs HCP, le test frontend, le build Vite et le build Astro Worker. Le job `collect-and-update` a été ignoré, conformément à sa condition sur les événements PR.
- Le run `HCP EMO Live Validation` a réussi la validation live BAM CKAN, MONIA, HCP EMO PDF, HCP social 2026, l'upload de l'artefact et le test/build frontend avec le jeu régional.
- Des runs plus anciens montrent aussi quelques échecs/annulations transitoires ; les runs les plus récents de cette série sont verts.

**Limite essentielle :** la tête documentaire actuelle `a071665b817db88dfcc7e9c03d53056c78194e5d` a été créée à **22:36:39 UTC**, soit bien après ces exécutions de 04:25 UTC. Les trois succès attestent donc une révision antérieure, pas le commit actuel. Le contrôle de statuts sur `a071665...` renvoie toujours zéro status check. Le connecteur de recherche par SHA ne retrouve pas les runs PR parce que GitHub rattache ces exécutions à un SHA de merge synthétique ; la liste par branche est nécessaire pour retrouver l'historique, mais ne transforme pas ces anciens succès en validation de la tête courante.

**Conclusion CI exacte :** les suites et builds ont déjà réussi sur une révision antérieure de la PR ; ils restent à relancer et à obtenir verts sur `a071665...` ou une tête ultérieure. Ne pas dire « aucun workflow n'a jamais tourné », et ne pas dire « la tête actuelle est validée ».



## Audit complémentaire des dates et horodatages — 28 novembre 2026

### Défauts concrets corrigés
1. `scripts/validate_search_index.py` ne validait auparavant que les dix premiers caractères d'une date longue. Des valeurs telles que `2026-01-01garbage` ou `2026-01-01T12:30:00Zjunk` pouvaient donc être interprétées comme une date valide après troncature.
2. Les timestamps complets du moteur documentaire acceptent désormais une syntaxe stricte avec secondes et fuseau explicite (`Z` ou `±HH:MM`). Les dates année (`YYYY`), mois (`YYYY-MM`) et jour (`YYYY-MM-DD`) restent acceptées à leur précision déclarée. Les timestamps sans fuseau et les offsets au-delà de ±14:00 sont refusés.
3. `scripts/validate_statistics_data.py` acceptait auparavant les dates seules et les datetimes sans fuseau pour `generated_at`. Il exige désormais un timestamp ISO-8601 avec fuseau explicite et un offset borné à ±14:00.
4. Tests ajoutés :
   - `tests/test_search_index_quality.py` : 4 cas supplémentaires, soit 11 méthodes au total ; suffixes parasites, précision supportée, timestamps naïfs, offsets invalides et timestamp sans secondes.
   - `tests/test_statistics_data_quality.py` : 2 cas supplémentaires, soit 14 méthodes au total ; date seule/naïve/offset hors plage et timestamp valide avec fuseau.

### Contrôle statique du véritable index publié
- Le fichier `data/index/search-index.json` a été relu intégralement : `total=269` et 269 éléments réels.
- Les 249 dates renseignées ont été contrôlées avec une vérification indépendante de la grammaire prise en charge : **0 date malformée**.
- Les dates futures présentes dans cet instantané sont explicitement signalées comme anomalies à vérifier : **0 date future non signalée**.
- Cette vérification du contenu réel est statique ; elle ne remplace pas l'exécution du validateur Python.

### Validation d'exécution et limite de déclenchement
- Les workflows verts retrouvés précédemment restent rattachés à une ancienne révision PR. Ils ne valident pas les commits ci-dessus.
- Le connecteur GitHub disponible ici permet de lire les workflows et de modifier les fichiers, mais ne fournit pas d'action de déclenchement `workflow_dispatch`. Les commits réalisés via l'intégration ne génèrent pas de nouveaux runs observables dans l'historique consulté.
- Les tests Python/Node et les builds restent donc à confirmer sur la tête actuelle. Ne pas présenter les contrôles statiques comme une exécution des tests.

### Commits de ce lot
- `7fc6cf2` — correction initiale du parseur des dates de publication.
- `c53be1c` — syntaxe stricte des timestamps.
- `ef19e22` — correction de l'expression régulière stricte.
- `867d6f6` — fuseau obligatoire pour `generated_at` national.
- `5a53658` — tests de timestamp national.
- `6555b19` — tests de dates et timestamps de l'index.


## État après durcissement final des dates — tête 95f7536 (28 novembre 2026)

### Ajustements depuis la section précédente
- Le parseur des dates de publication exige désormais une expression ISO stricte pour les timestamps : la forme YYYY-MM-DDTHH:MM:SS[.fraction](Z|±HH:MM). Les timestamps incomplets ou avec suffixe parasite ne passent plus.
- Le validateur national utilise la même exigence syntaxique stricte pour generated_at, en plus du fuseau obligatoire et de la limite ±14:00.
- Deux cas supplémentaires sont inclus dans le test national : séparateur espace et timestamp sans secondes.

### Profil réel de l'index documentaire (269 notices)
- 269 notices déclarées et présentes.
- Champs obligatoires id, titre, source, nom de source, pôle et niveau de confiance : aucune valeur manquante.
- 3 notices sans URL publique et 20 sans date de publication ; ces absences restent explicites et ne sont pas remplacées par des valeurs inventées.
- 172 classifications « eleve », 70 « moyen », 27 « faible ».
- 24 notices ont une date future et sont marquées comme anomalie à vérifier.
- Aucun doublon d'identifiant, DOI ou URL publique détecté.
- Le contrôle indépendant des 249 dates renseignées trouve 0 date malformée et 0 date future non signalée.

### Dernier état Git connu
- Tête : 95f7536f7945854b6a2034572d484d9251af1b1d.
- PR #22 ouverte, brouillon, non fusionnée, non mergeable.
- Comparaison : 952 commits en avance et 2 en retard sur main, statut diverged.
- 95 fichiers modifiés ; 316 430 ajouts et 265 324 suppressions selon les métadonnées PR.
- Les workflows réussis retrouvés sont toujours ceux d'une ancienne révision PR. Aucun statut CI n'est encore attaché à cette tête. Les tests ne sont pas déclarés exécutés dans cette session.
- Commits complémentaires : dc4309b (syntaxe stricte de generated_at national) et 95f7536 (tests supplémentaires).

### Prochaine action
Priorité inchangée : obtenir une exécution CI sur une tête actuelle, puis poursuivre l'audit de provenance des 853 indicateurs nationaux, des 342 séries régionales et des 64 sources configurées. Les validations de structure ne prouvent pas l'exactitude métier des chiffres.


## Reprise — ambiguïtés de rapports et garde-fous de fraîcheur (28 novembre 2026)

### Défauts corrigés
- `src/source-health.js` : les lignes de santé répétant le même `source_id` n'écrasent plus silencieusement les précédentes dans une `Map`. Une source associée à plusieurs lignes devient `unknown`, avec `stage=rapport_ambigu`, le nombre de lignes dupliquées et un diagnostic explicite. Les compteurs ne sont pas additionnés et aucune des lignes contradictoires n'est choisie arbitrairement.
- `tests/source-health.test.js` : deux tests couvrent les doublons contradictoires et les entrées mal formées qui ne doivent pas créer de faux doublons. Le fichier comporte maintenant 19 tests déclarés.
- `scripts/validate_sources_health.py` : `max_age_hours` est désormais obligatoirement numérique, fini, non booléen et positif ou nul. Les valeurs NaN, infinies, négatives, booléennes et textuelles provoquent une erreur explicite au lieu d'un calcul de fraîcheur trompeur.
- Le paramètre `now` doit être un objet datetime avec fuseau explicite ; il est normalisé en UTC avant le calcul. Une horloge naïve ou d'un type incorrect est rejetée.
- `tests/test_sources_health.py` : deux tests supplémentaires couvrent les seuils invalides et les horloges de référence incorrectes ; 30 méthodes de test sont présentes avant le garde principal.

### Vérification et limites
- Les fichiers modifiés ont été relus depuis la branche après écriture ; les garde-fous et les tests attendus sont présents.
- Cette vérification est statique : les tests Node et Python n'ont pas été exécutés dans cette session.
- Sur le SHA exact `eaef73b3bc14bdae8a8d5e641b5d55c6a2fb7171`, GitHub ne retourne aucun status check et aucune exécution Actions associée. Les anciens workflows verts ne certifient pas ce commit.
- PR #22 toujours ouverte, en brouillon, non fusionnée et non mergeable. La branche est divergente de `main` : 957 commits en avance, 2 en retard ; 95 fichiers modifiés.
- Aucun rebase, merge, changement de `main`, déploiement de production ou service payant.

### Progression
- Estimation globale mise à jour à **46 %**. Cette hausse reflète deux défauts concrets corrigés et quatre tests ajoutés, pas une validation d'exécution ni une amélioration de la disponibilité des collecteurs.

### Travaux restants — ordre recommandé
1. Obtenir une CI réellement exécutée sur la tête courante : tests Python, tests Node, build Vite, validateurs nationaux/régionaux, build Astro/Worker ; corriger puis relancer chaque échec.
2. Auditer le diff de 95 fichiers et réconcilier prudemment l'historique divergent (957 en avance, 2 en retard) sans écraser les snapshots ni modifier `main`.
3. Relancer une collecte contrôlée des 22 sources activées ; expliquer les deux absences historiques (`alalam_ar` et `hcp_social_indicators_2026`), traiter OpenAlex HTTP 429 avec une clé/quota autorisé et demander un accès officiel pour MONIA HTTP 403.
4. Vérifier les 42 sources désactivées une par une avant toute activation ; confirmer endpoint, droit d'accès, parsing, pertinence, déduplication et conservation.
5. Auditer la provenance et l'exactitude métier des 853 indicateurs nationaux et 342 séries régionales ; réconcilier les compteurs documentaires/statistiques MEF et BAM CKAN.
6. Améliorer la bibliothèque et l'index des 269 notices : URLs, dates manquantes, notices futures à vérifier, métadonnées, déduplication et qualité des résumés.
7. Achever les tests fonctionnels de chacun des six espaces, y compris parcours de bout en bout, persistance, navigation et liens directs.
8. Effectuer les tests navigateur sur 360/390 px, arabe RTL, accessibilité clavier/lecteur d'écran, console et réseau ; vérifier les routes profondes et le bon artefact Cloudflare (Vite racine vs prototype Astro `web/dist`).
9. Terminer l'audit sécurité, dépendances, données importées, permissions, performance, sauvegardes et reprise.
10. Revoir la préproduction et la stratégie de déploiement. Fusion et production restent soumises à l'autorisation explicite de l'utilisateur.

**Tête de branche documentée :** `eaef73b3bc14bdae8a8d5e641b5d55c6a2fb7171`.


### Complément de bord — seuil de fraîcheur hors capacité flottante (28 novembre 2026)
- Le contrôle de fin de lot a révélé qu'un entier Python extrêmement grand pouvait faire lever `OverflowError` dans `math.isfinite` avant que le validateur ne retourne son erreur métier.
- Le contrôle est maintenant isolé dans `_is_finite_threshold`, qui convertit prudemment le seuil et traite `OverflowError`, `TypeError` et `ValueError` comme des paramètres invalides.
- Le test des seuils couvre maintenant aussi `10**1000`.
- Vérification statique après écriture : garde-fou, test de l'entier géant et protection contre les doublons sont présents. 30 méthodes Python et 19 tests Node sont déclarés dans les fichiers.
- Le SHA de code/tests vérifié est `3dfc9f3732630d995b1171de78f3d33ceb17d075`. Aucun status check ni workflow Actions n'est associé à ce SHA ; les suites restent non exécutées dans cette session.
- État inchangé : PR #22 brouillon, non fusionnée, non mergeable ; branche divergente, 960 commits en avance et 2 en retard. Aucun merge, rebase, déploiement ou changement de `main`.


## Collecteurs — validation de Retry-After non fini (28 novembre 2026)

- `pipeline/collectors.py` : le parseur de l'en-tête HTTP `Retry-After` rejette maintenant les valeurs numériques non finies (`NaN`, `Infinity`, `-Infinity`). Elles déclenchent le backoff exponentiel borné au lieu de contaminer le calcul du délai.
- `tests/test_collector_retries.py` : un test couvre les trois valeurs non finies et vérifie le délai de repli attendu.
- Contrôle statique après écriture : modification et test présents sur la branche. Les tests n'ont pas été exécutés dans cette session ; aucun statut CI ni workflow n'est associé à la tête courante.
- Vérification des miroirs : les fichiers régionaux `data/regional-statistics.json` et `public/data/regional-statistics.json` ont le même SHA Git et le même contenu (662 631 caractères). Les fichiers nationaux `data/statistics.json` et `public/data/statistics.json` ont également le même SHA Git ; le connecteur n'a pas restitué leur contenu volumineux, donc aucune conclusion de comparaison textuelle indépendante n'est ajoutée.
- Le dépôt suit 191 fichiers sous `node_modules/`, mais les mêmes 191 chemins sont déjà présents sur `main`. `.gitignore` exclut déjà `node_modules/` pour les nouveaux fichiers ; leur suppression de cette seule branche ne serait pas une correction autonome et n'a pas été effectuée.
- Aucun endpoint live supplémentaire n'a été interrogé : les résultats historiques HTTP 429 OpenAlex et HTTP 403 MONIA ne sont pas présentés comme résolus.


## Collecteurs numériques — Banque mondiale, BAM et MEF (28 novembre 2026)

- `pipeline/collectors.py` / `collect_world_bank_api` : les observations booléennes, non numériques et non finies (`NaN`, `Infinity`, `-Infinity`) sont ignorées. Le collecteur émet un diagnostic par indicateur avec le nombre de lignes invalides ; si aucune observation valide ne reste, aucune série statistique n'est fabriquée.
- `pipeline/collectors.py` / `collect_bank_al_maghrib_api` : le cours courant doit être numérique, non booléen et fini. Un cours courant invalide ne produit aucune série. Un cours de la veille invalide est écarté sans supprimer un cours courant valide, et le problème est signalé dans les avertissements de collecte.
- Les parseurs numériques `_bam_number` et `_mef_number` rejettent maintenant les conversions qui débordent vers l'infini, au lieu de renvoyer une valeur non finie.
- `tests/test_world_bank_social_config.py` : deux tests supplémentaires couvrent un mélange de valeurs finies/invalides et le cas où toutes les observations sont invalides. Six méthodes de test sont maintenant déclarées dans ce fichier.
- `tests/test_collector_numeric_parsing.py` : nouveau fichier de trois tests pour les débordements BAM/MEF, le cours BAM courant non fini et le cours précédent non fini.
- Le durcissement World Bank est dans le commit `7b7dfaa3957eacb8a064933914970c3ad3c68525`, le durcissement BAM/MEF dans `168afb0a81b009ead5e078cc7816450b3f9d48d6`, et les tests World Bank/numeriques dans `d207e7bc0c468ebc5b3209609a81e77f34a61d18` et `8a28626d882faf3fd50866aa1ff07945cfd1e42c`.
- Contrôle statique des fichiers après écriture : les garde-fous et les tests attendus sont présents. Les tests Python n'ont pas été exécutés dans cette session ; aucun statut CI ni workflow Actions n'est associé au SHA courant `8a28626d882faf3fd50866aa1ff07945cfd1e42c`.
- PR #22 reste ouverte, en brouillon, non fusionnée et non mergeable. La branche est divergente de `main` : 968 commits en avance et 2 en retard ; 96 fichiers modifiés. Aucun rebase, merge, changement de `main` ou déploiement de production.
- Estimation globale conservée à **48 %** : ce lot traite plusieurs défauts réels de validation numérique sur trois familles de collecteurs, mais la collecte live, l'exactitude métier, l'interface complète et la validation CI restent à faire.


## Cohérence des pointeurs latest/previous dans les historiques statistiques (28 novembre 2026)

- Audit de `pipeline/run_pipeline.py` : `_merge_statistics_series` ajoutait systématiquement les objets `latest` et `previous` à l'historique, même si leurs périodes étaient absentes de `history`. Un pointeur `latest` portant une valeur différente pouvait également écraser l'observation détaillée de la même période. Un `previous` périmé pouvait réintroduire une période absente.
- Correction : `history` est désormais la source de vérité quand elle est fournie. Les pointeurs d'une période déjà présente ne l'écrasent plus ; les pointeurs non présents ne sont pas injectés dans les historiques multi-périodes. L'exception nécessaire aux flux quotidiens est conservée : un unique point « Aujourd'hui » peut être complété par un `previous` antérieur (« Veille »). Les pointeurs peuvent toujours initialiser une série lorsqu'aucun historique entrant n'est fourni.
- Deux tests ajoutés à `tests/test_statistics_series.py` : protection contre l'écrasement et la réinjection d'une période périmée ; conservation du cas quotidien BAM « Veille/Aujourd'hui ». Le fichier contient maintenant 35 méthodes de test déclarées.
- Vérification statique après écriture : garde-fous et tests attendus présents. Les tests n'ont pas été exécutés sur le dernier SHA ; aucun statut CI ne doit être considéré comme une validation de cette correction.
- Commit de correction `24824f7e704ca8d9f2fd2e220c1ffa25d9556a1b` ; commit de tests `876dafb3361030fcd845a904a0462ec2886f0097`.
- Progression globale maintenue à **49 %** : correction de cohérence au niveau de la fusion des séries statistiques, en plus du durcissement des collecteurs du lot précédent. La validation réelle et CI reste en attente.


## Validation des périodes et suppression des pointeurs précédents périmés (28 novembre 2026)

- Extension de l'audit de fusion : les périodes statistiques nationales acceptaient des booléens, listes, objets ou nombres décimaux via une conversion implicite en chaîne. Ces valeurs pouvaient être triées comme des périodes apparemment valides.
- `pipeline/run_pipeline.py` : `_is_valid_statistics_series` exige maintenant une période de type chaîne ou entier (booléen exclu). La fusion nettoie les anciennes périodes mal typées, normalise les espaces autour des périodes et applique la même validation aux pointeurs `latest` / `previous`.
- Un historique entrant reste prioritaire. Les pointeurs ne peuvent plus écraser ses observations. Un pointeur `previous` n'est admis en complément que pour un historique entrant réduit à un seul point et s'il est chronologiquement antérieur. Si l'historique fusionné ne comporte qu'un seul point, aucun `previous` périmé n'est conservé.
- Tests supplémentaires dans `tests/test_statistics_series.py` : périodes booléennes/objets/listes/flottantes rejetées, anciennes périodes mal typées supprimées, pointeur `previous` futur écarté, normalisation des espaces. Le fichier contient maintenant 39 méthodes de test déclarées.
- Vérification statique des blocs et tests ajoutés effectuée via GitHub. Aucun test n'a été exécuté ; aucune CI verte n'est disponible sur le dernier SHA.
- Commits : `cbd8790e5644ccb8080eee769fa88ba7f735d52d`, `d940a0a1f49859f0bf80a9a363a5f387f84a7b16`, `3385b3c9b7476a7381f511e571cd98d06739a6b5`, `c8f70d409d5195345c64e3a03aa70b53ac0b6282`, `aa58ecbf4cf40750287b1a4dcea107d03f5fc4f6`.
- Progression globale conservée à **49 %** : durcissement supplémentaire de l'intégrité des historiques nationaux ; le niveau de confiance reste limité par l'absence d'exécution des tests et de CI sur le SHA courant.


## Audit réel du snapshot régional HCP et garde-fous de qualité (28 novembre 2026)

- Analyse directe du JSON régional versionné (662 631 caractères) : 342 séries, 930 observations, 13 codes géographiques (12 régions + ensemble national `MAR`), 3 périmètres (`all`, `rural`, `urban`) pour les six indicateurs EMO et les séries sociales disponibles.
- Contrôles effectués sur le snapshot : aucune clé de série dupliquée, aucune combinaison indicateur/périmètre/géographie dupliquée, aucun doublon de période, aucun historique désordonné, aucun pointeur `latest` / `previous` incohérent, aucune valeur négative et aucune valeur en dehors de 0–100 pour les séries en `%`. Les valeurs de fécondité observées vont de 1,61 à 2,52 enfant par femme.
- 79 observations sont nulles : 72 portent le drapeau `not_available` et 7 `insufficient_significance`. Les 851 autres observations sont numériques. Les nulls observés sont donc documentés par des drapeaux explicites ; aucune valeur manquante n'a été remplacée ou inventée.
- Les drapeaux observés sont `standard` (780), `medium_significance` (65), `not_available` (72), `insufficient_significance` (7) et `estimated` (6). Toutes les observations nulles utilisent un des deux drapeaux d'indisponibilité ; aucun point numérique n'utilise ces drapeaux.
- Le snapshot source et son miroir public sont byte-identiques d'après les SHA Git identiques : `f81f2109672ccb25d7ee18ca4a3782d5ff0e2803`. Les deux fichiers nationaux ont également des SHA identiques (`32687657613642a8a4f10acd2704b210c93df3c9`), mais leur contenu n'a pas pu être lu dans cette session à cause de la limite de taille de la récupération GitHub ; aucune validation nationale détaillée n'est revendiquée.
- `scripts/validate_regional_statistics.py` : les observations nulles exigent maintenant `quality_flag` égal à `not_available` ou `insufficient_significance` ; ces drapeaux sont refusés pour les valeurs numériques ; les valeurs d'une série en `%` doivent être dans [0, 100]. Les règles ont été ajoutées sans modifier les données publiées.
- `tests/test_regional_statistics_data.py` : 4 tests supplémentaires couvrent l'absence de drapeau sur un null, l'acceptation des deux drapeaux valides, l'interdiction d'un drapeau d'indisponibilité sur un nombre et les bornes des pourcentages. Le fichier comporte 15 méthodes de test déclarées.
- Contrôle statique et audit JSON effectués ; le validateur Python et les tests n'ont pas été exécutés dans cette session. La CI du dernier SHA reste à vérifier.
- Commit validateur `fc46f1fec8f0396f2dc1be66b251d72b6830d077`, tests `aa3408f4602a626071ff5e2dd369768183fb6359`, borne des pourcentages `dffd0d990cf0cc98c9041a6d9479a51db923ca78`, tests de bornes `33af00b94d0bc42ec4dbe84a06215195ddf491d2`.
- Progression globale estimée à **50 %** : audit direct des 930 observations régionales et renforcement des règles de publication des valeurs manquantes et des pourcentages. La vérification de la provenance HCP et la validation d'exécution restent ouvertes.

- Revue défensive supplémentaire du validateur régional : un `quality_flag` malformé sous forme de liste, objet, booléen ou entier ne doit pas faire planter le validateur. Le contrôle utilise désormais une validation de type avant comparaison ; test de non-régression ajouté. Commits : `a1fd29d574a0f3b711f695437e2c1a18d6a6f657` et `7987fc53b2430117d0f3ea4ada5f7e3c1991fdc0`.


## Reprise contrôlée et déclenchement des validations — 28 novembre 2026, 23:xx UTC

- Reconnexion au dépôt et lecture de la présente feuille de route avant tout nouveau travail : aucune reprise à zéro.
- Tête de branche vérifiée par résolution GitHub du nom de branche : `f89dc7c57be2c0015da1fd2ee73bc0999719af7e`.
- Comparaison GitHub de `main` et de `audit/kitn-quality-review-2026-11` : état `diverged`, 986 commits en avance et 2 en retard. La comparaison identifie notamment les snapshots automatiques de données sur `main` ; ils ne doivent pas être cherry-pickés isolément.
- PR #22 toujours ouverte en brouillon ; aucun merge, rebase, changement de `main` ou déploiement de production effectué.
- Aucun workflow GitHub Actions n'était associé au SHA `f89dc7c57be2c0015da1fd2ee73bc0999719af7e` au moment du contrôle.
- Lecture des workflows : les PR déclenchent les validations en lecture seule ; le job `collect-and-update` de `main.yml` ne s'exécute pas sur les événements `pull_request`. Le workflow HCP live est séparé et possède un déclencheur manuel, mais aucune action de collecte ou d'écriture n'est lancée par cette reprise.
- La suite Python `tests.yml` couvre les chemins `pipeline/`, `scripts/`, `tests/`, `docs/`, `data/sources.json` et `requirements.txt`. Le workflow principal de PR couvre aussi les validateurs de données, les tests frontend, le build Vite et le build Astro/Worker.
- Prochaine validation : obtenir les résultats CI sur un nouveau SHA de la branche, corriger les échecs réels, puis relancer. Le présent ajout documentaire sert à déclencher les workflows de PR sans modifier les données, le pipeline, les collecteurs ou la production.
- Estimation globale conservée à **50 %** : cette reprise et ce déclenchement ne constituent pas une fonctionnalité terminée. Le pourcentage ne sera augmenté qu'après validation technique ou livraison fonctionnelle vérifiable.


## Contrôle approfondi de reprise — état réel après commit 383e318 (28 novembre 2026)

### État GitHub vérifié
- Tête actuelle de la PR #22 : `383e318eb22e439c1f0f4ff5d95aa8183942024e`; PR ouverte et en brouillon, branche `audit/kitn-quality-review-2026-11` vers `main`.
- Métadonnées GitHub : 987 commits en avance sur `main`, 2 commits en retard, 96 fichiers modifiés, état de fusion `dirty` / non fusionnable au moment du contrôle. Aucun merge/rebase n'a été tenté.
- Le commit documentaire `383e318` n'a aucun workflow ni status check associé. Les trois workflows verts les plus récents identifiés sur la branche sont attachés au SHA antérieur `465fb1b32ce9f90a69410a47b099faca694b8b28` (28 novembre, 04:25 UTC) : Tests, KITN Veille Automatisée et HCP EMO Live Validation. Ces résultats ne valident pas `383e318`.
- Correction de formulation : le commit documentaire précédent n'a pas « déclenché » les validations ; il a seulement consigné les étapes et la structure des workflows. Aucun déclenchement manuel n'a été réalisé.

### Recalcul indépendant du registre des sources et du rapport de santé
- Lecture et parsing directs des deux JSON versionnés, sans requête réseau aux sources : 64 entrées configurées, 22 activées, 42 désactivées ; rapport de santé de 20 lignes.
- Les 20 lignes du rapport sont réparties en 12 `ok`, 7 `error` et 1 `warning`. Totaux déclarés : 662 récupérés et 120 acceptés.
- Deux sources activées n'ont aucune ligne dans ce rapport ancien : `alalam_ar` (RSS arabe) et `hcp_social_indicators_2026` (PDF social HCP 2026). Aucune source inattendue n'est présente. Cela signifie « non représentée dans ce snapshot », pas « source inaccessible » ni « échec de collecte ».
- Horodatage du rapport : `2026-11-27T16:33:58Z`. À la vérification du 28 novembre vers 23:13 UTC, il a environ 30 h 39 min : il est périmé au seuil de 24 h. Le rapport doit être régénéré par une collecte autorisée avant de juger le statut actuel de ces deux sources.
- Le validateur `scripts/validate_sources_health.py` marque la couverture comme incomplète et émet un avertissement pour les sources manquantes ; le code de sortie reste 0 pour cette seule situation. Ce comportement évite de confondre un rapport partiel ancien avec un défaut structurel fatal. Il ne faut pas supprimer cet avertissement ni déclarer la couverture complète.

### Décision et prochaines actions
- Ne pas créer de fausses lignes de santé, ne pas marquer les deux sources comme opérationnelles et ne pas activer/désactiver arbitrairement les entrées.
- Obtenir une nouvelle exécution du pipeline sur la branche d'audit, puis vérifier si les deux sources apparaissent avec un résultat explicite. La source HCP PDF doit aussi être vérifiée via son workflow live en lecture seule.
- Priorité A reste la résolution sûre de la divergence et la CI sur le SHA exact. Priorité B reste la validation réelle des sources et la fraîcheur des données.
- Aucun changement de données, aucune requête de collecte, aucun accès secret, aucun merge et aucun déploiement de production n'ont été effectués pendant ce contrôle.
- Progression globale conservée à **50 %** : audit de reprise et clarification des preuves, sans livraison fonctionnelle supplémentaire validée.


### Vérification croisée de l'affichage des sources non rapportées
- Inspection statique de `src/source-health.js`, `src/main.js` et `tests/source-health.test.js` : le frontend réconcilie la liste complète `data/sources.json` avec les lignes du rapport ; une source activée sans ligne reste affichée avec statut `unknown`, étape `non_verifie`, compteurs à zéro et `reported=false`. Les sources désactivées sont exclues.
- Les tests frontend couvrent explicitement une source activée absente du rapport, la conservation des erreurs/avertissements, le déclassement des anciens statuts `ok` et la détection des lignes dupliquées ambiguës.
- Le tableau de bord calcule le nombre de sources à surveiller sur la liste réconciliée, et affiche l'avertissement de rapport périmé au-delà de 24 h. Le rapport actuel, âgé d'environ 30 h 39 au contrôle, ne peut donc pas présenter ses anciens `ok` comme preuve d'un état actuel.
- Conclusion : le défaut « source activée absente du rapport et invisible dans l'interface » est déjà couvert dans le code et par des tests déclarés. Pas de modification fonctionnelle nécessaire sur ce point ; l'exécution CI sur le SHA courant reste toutefois absente.


## Synchronisation sélective des snapshots officiels de main — 28 novembre 2026

### Changements effectivement appliqués sur la branche d'audit
- Deux commits automatiques sur `main` avaient actualisé les données le 28 novembre à 04:32 UTC et 16:26 UTC. Ils modifiaient les snapshots de l'index de recherche, de santé des sources et des statistiques.
- Synchronisation sélective réalisée sur la branche d'audit depuis les fichiers générés de `main`, sans fusionner les commits ni modifier `main` : `data/index/search-index.json`, `public/data/index/search-index.json`, `data/sources-health.json`.
- Alignement également de `public/data/sources-health.json` sur le même rapport. Vérification après écriture : les deux copies de l'index de recherche ont le même blob SHA et les deux copies du rapport de santé ont le même blob SHA.
- Le nouvel index est daté du `2026-11-28T16:19:02Z`, contient 269 notices et indique 20 sources actives pour cette collecte ; le rapport de santé correspondant indique 1 139 éléments récupérés et 20 lignes de sources.
- La configuration de la branche d'audit reste volontairement plus riche que celle de `main` : 64 entrées au total et 22 activées, contre 62 entrées et 20 activées sur `main`. Les deux sources supplémentaires de la branche sont `alalam_ar` et `hcp_social_indicators_2026`. Elles ne sont pas artificiellement déclarées saines dans le snapshot synchronisé ; le mécanisme frontend testé les expose comme non vérifiées en l'absence de ligne de rapport.
- Le gros fichier `data/statistics.json` n'a pas été synchronisé : le connecteur n'a pas fourni son contenu exploitable (contenu vide / lecture trop volumineuse). Aucune écriture n'a été faite sur ce fichier. Les données statistiques nationales et régionales déjà spécifiques à la branche sont donc préservées.

### Preuves CI les plus récentes disponibles (SHA antérieur `465fb1b32ce9f90a69410a47b099faca694b8b28`)
- Workflow `Tests` : succès. Les logs indiquent 112 tests Python réussis, puis 120 tests Node réussis dans le job HCP et un build Vite réussi.
- Workflow `KITN Veille Automatisée` : job `validate-pull-request` réussi ; étapes de validation Python, validateurs HCP en lecture seule, rapport de distribution statistique, build Vite et build des assets Astro/Worker réussies. Le job `collect-and-update` a été ignoré, donc aucune collecte/écriture automatique n'a été exécutée par ce job PR.
- Workflow `HCP EMO Live Validation` : succès, sorties conservées dans un artefact de preview, pas de publication sur la branche. BAM CKAN : 1 048 séries candidates et validées, 0 rejet, 42 jeux de données, 1 avertissement sur l'onglet d'implantation bancaire non reconnu. BAM MONIA : HTTP 403 officiel, sans contournement. HCP EMO : 234 séries régionales, 6 indicateurs, 13 géographies, T1/T2/T3 2026, aucun avertissement. Après ajout de l'aperçu social HCP : 108 séries régionales sociales, 342 séries régionales au total, 853 séries nationales au total.
- Avertissements techniques visibles dans les logs : dépréciation de `punycode` et actions GitHub encore ciblant Node.js 20, forcées à Node.js 24 par le runner. À planifier pour maintenance, sans impact observé sur le succès des jobs.

### État après synchronisation
- Tête de PR #22 : `c068567c9681202a7af8fc337229a1fa902dfd53`, PR toujours ouverte et en brouillon ; 993 commits affichés en avance et 2 en retard ; GitHub indique toujours `mergeable=false` / `dirty`.
- Aucun workflow n'est associé aux nouveaux commits de synchronisation. Les résultats verts cités ci-dessus sont explicitement ceux du SHA antérieur `465fb1b`, pas du SHA courant `c068567`.
- Aucun merge, rebase, changement de `main`, publication live, accès contournant le HTTP 403 ou déploiement n'a été réalisé.
- Progression globale conservée à **50 %** : synchronisation de snapshots et vérification de preuves, mais pas de nouvelle fonctionnalité livrée ni validée sur le SHA courant.


### Contrôle ciblé des deux sources ajoutées sur la branche
- `alalam_ar` : flux RSS arabe activé, limité à 25 entrées, filtrage positif par mots-clés de l'actualité publique et exclusion des sujets sportifs/culturels hors périmètre. Deux tests unitaires vérifient la configuration et un flux RSS simulé (un article sécurité conservé, un article sport écarté). Aucune preuve de récupération live de ce flux n'a été trouvée dans les workflows consultés ; son état réel reste à confirmer lors d'une collecte planifiée.
- `hcp_social_indicators_2026` : PDF HCP officiel configuré avec date de publication 27 juillet 2026 et extraction volontairement limitée à des tableaux identifiés. Le validateur live compare exactement huit indicateurs nationaux à leurs valeurs attendues ; la validation HCP du 28 novembre a extrait 8 séries nationales et 108 séries régionales sociales, sans avertissement, puis a produit un artefact de prévisualisation.
- Le workflow principal sépare explicitement la validation des PR de la collecte : sur `pull_request`, le job `validate-pull-request` s'exécute en lecture seule et `collect-and-update` est ignoré ; la collecte/mise à jour est réservée au calendrier, au déclenchement manuel ou au push sur `main`. C'est pourquoi les validations PR peuvent réussir sans rafraîchir le rapport de santé de la branche.
- Suite recommandée : ajouter un contrôle live non destructif du RSS Al Alam au workflow de validation (avec timeout, limites et sortie diagnostique), puis l'exécuter sur un runner autorisé. Ne pas déclarer cette source saine avant le résultat réel.


## Session de travail supplémentaire — 29 novembre 2026

### Historique Git / PR #22
- Création d'un véritable commit de fusion `9b79ed6d440cc1620187ba76116845d26f6fc550` avec comme parents l'ancien HEAD de la branche et le HEAD `main` `f655503`. L'arbre du commit de fusion a été conservé identique à celui de la branche : aucune fonctionnalité ni donnée spécifique à la branche n'a été écrasée.
- Les snapshots de l'index de recherche et de santé des sources ont été synchronisés sélectivement depuis `main`; les statistiques propres à la branche ont été conservées.
- Vérification GitHub : PR #22 à 0 commit derrière `main`, fusion déclarée possible (`mergeable=true`). PR toujours en brouillon, aucun merge effectué.
- Le workflow PR vérifie désormais explicitement le SHA exact de la tête de la branche (`github.event.pull_request.head.sha`) plutôt que le snapshot synthétique de fusion GitHub. Une étape de diagnostic journalise aussi le nombre et le SHA-256 du jeu régional avant les tests frontend.

### Défauts corrigés
- Tests Python : un test d'intégration de `run_pipeline()` écrivait ses statistiques nationales/régionales et ses miroirs publics dans les vrais fichiers du dépôt. Il est maintenant isolé dans un répertoire temporaire pour toutes les sorties (santé, index, statistiques nationales et régionales, miroirs publics). Preuve : le snapshot régional est resté à 342 séries après la suite Python ; auparavant, le test le réduisait à 318 dans le runner.
- Favoris : migration vers la clé commune `kitn_favorites_v1`, fusion de l'ancienne clé `kitn_favorites`, normalisation des IDs insensibles à la casse et suppression cohérente dans le portail Vite et les pages Astro.
- Connexions de connaissance : les termes présents à la fois dans les titres et dans les contextes ne sont plus comptés deux fois dans le score de recommandation.
- Collecteur World Bank : un seul diagnostic combine maintenant l'absence de valeurs numériques et le nombre de lignes rejetées lorsque toute la série est inexploitable.
- Fixture de validation HCP : le champ `latest` du test est maintenant une copie exacte du dernier point de `history`, conformément au contrat de données.
- Academy Astro : `loadAcademyModules()` sait lire le schéma actuel `tracks.fr/ar` et le schéma historique `modules`. Les trois parcours DGSN, IRAT et Administrateur sont adaptés aux cartes bilingues de la page Astro.
- Assertions frontend vieillies mises à jour pour les modules de recherche, d'Academy, de navigation clavier et les statistiques globales.

### Validations observées
- SHA `5e2412b` : suite Python **245/245 réussie** ; tests frontend Node **173/173 réussis** ; build Vite réussi ; build des assets Astro/Worker réussi ; workflow de validation PR réussi.
- Même SHA `5e2412b`, validation live en lecture seule : BAM CKAN **1 048 candidates, 1 048 valides, 0 rejet** ; MONIA **HTTP 403 officiel**, sans contournement ; HCP EMO **234 séries régionales** ; indicateurs sociaux HCP **8 séries nationales et 108 séries régionales** ; total régional de prévisualisation **342 séries** ; artefact de contrôle qualité conservé.
- Le rapport de distribution de la branche, après isolation des tests : **853 indicateurs nationaux**, **342 séries régionales**, **269 notices d'index**. Vingt-quatre notices portent une date future et restent exclues de l'affichage normal jusqu'à vérification ; aucune date n'a été corrigée artificiellement.
- SHA `9e53b03` : Cloudflare Pages Preview réussi ; build Cloudflare Workers réussi ; workflow Python réussi ; workflow PR réussi (245 tests Python, 173 tests Node, Vite et Astro). Le workflow HCP live pour ce SHA est encore en cours au moment de cette mise à jour ; le résultat vert du SHA `5e2412b` est distinct et ne doit pas être présenté comme le résultat du SHA `9e53b03`.
- Preview Pages du SHA `9e53b03` : https://28205894.kitn.pages.dev/ . Aucun merge dans `main`, aucune publication manuelle en production.

### Points de vigilance toujours ouverts
- MONIA demeure bloqué par HTTP 403 ; seule une autorisation officielle de la source permettra une collecte fiable.
- OpenAlex renvoie encore des HTTP 429 sur plusieurs requêtes ; les limites et la fréquence doivent être ajustées sans dépendre d'un service payant.
- Le rapport de santé des sources est un instantané et non un statut temps réel ; 12/22 sources étaient opérationnelles dans le dernier rapport consulté, 10 à surveiller, dont deux non représentées dans ce rapport.
- Le smoke test HTML de Pages n'exécute pas les interactions JavaScript comme un vrai navigateur ; la recette interactive complète (recherche, navigation, filtres, favoris, Academy et mobile) reste à faire avec un navigateur de test autorisé. Aucun crédit payant ne doit être imposé pour cela.

### Avancement et reste à faire
- Progression globale de travail estimée à **53 %** (estimation prudente, pas un pourcentage de tests réussis). La hausse correspond à la résolution de la divergence Git, à l'isolation des tests, aux corrections de favoris/recommandations/collecteur, à l'adaptation Academy et aux validations exactes sur la branche.
- Restent : terminer la validation live du SHA courant ; traiter les 429 OpenAlex et l'accès MONIA ; confirmer Al Alam RSS en live ; vérifier les dates futures et les métadonnées des 269 notices ; contrôler l'exhaustivité et la provenance des 853 indicateurs nationaux et 342 séries régionales ; finaliser les six espaces ; achever les parcours et exercices Academy ; audit interactif complet mobile/desktop, français/arabe RTL, accessibilité, navigation, recherche, filtres, pagination et favoris ; sécurité/permissions/contributions ; performance et dépendances ; routes et builds Cloudflare ; tests d'acceptation utilisateur ; préparer la fusion de PR #22 et attendre l'autorisation explicite avant tout merge ou déploiement de production ; documenter l'exploitation et la surveillance continues.


### Clôture des validations du 29 novembre — SHA `f4b8611`
- Tous les contrôles du SHA `f4b8611cff919f3827c6422eb2eb1c39f774718b` sont verts : `Tests`, `KITN Veille Automatisée / validate-pull-request`, `HCP EMO Live Validation`, `Cloudflare Pages` et `Workers Builds: kitn`.
- Le job PR a confirmé **245 tests Python**, **173 tests Node**, build Vite réussi, build Astro/Worker réussi et les validations structurelles des miroirs de données.
- La validation HCP live a confirmé 1 048 séries BAM CKAN valides sans rejet, MONIA toujours en HTTP 403, 234 séries HCP EMO, 8 séries nationales sociales et 108 séries sociales régionales ; total de prévisualisation régionale : 342.
- État GitHub final vérifié : PR #22 `mergeable=true`, `mergeable_state=clean`, 0 commit derrière `main`, 1 020 commits en avance, toujours `draft=true`. Aucun merge ni déploiement manuel en production.
- Dernier Preview Pages validé : https://66466c7f.kitn.pages.dev/ . Le build Cloudflare Workers est réussi ; ce contrôle ne constitue pas une autorisation de fusion ou de publication en production.
- La collecte automatique `collect-and-update` reste volontairement ignorée sur les PR : les validations live produisent un artefact de contrôle qualité, sans écrire dans les données publiées.
- Pour la suite, repartir du HEAD de la branche `audit/kitn-quality-review-2026-11` et de ce document. Ne pas refaire l'audit de divergence Git, les corrections de favoris, l'isolation du test de pipeline ou les validations vertes ci-dessus.


---

## Reprise vérifiée — 29 novembre 2026, session complémentaire

**Ce bloc remplace les anciens chiffres d'état de branche/CI et constitue le point de reprise prioritaire.** Les validations décrites ci-dessous concernent la tête exacte 1ebd8c83801083ebe8bcb68e68efea516cdce4df.

### Branche et PR
- HEAD : 1ebd8c83801083ebe8bcb68e68efea516cdce4df.
- PR #22 : ouverte, toujours en brouillon, mergeable=true, mergeable_state=clean.
- Comparaison avec main : **1 030 commits en avance, 0 en retard**.
- Aucun merge, aucune modification de main, aucune publication sur le domaine de production.
- Les validations PR restent en lecture seule ; le job collect-and-update est ignoré.

### Correctifs et validations ajoutés
- Nouveau validateur live Al Alam : scripts/validate_alalam_rss_live.py. Il vérifie l'URL HTTPS officielle, la structure RSS/Atom et la pertinence des titres arabes, sans écrire dans les données publiées.
- Trois tests unitaires ajoutés pour le parseur de contrôle Al Alam : flux RSS, namespace Atom et flux vide.
- Résultat live Al Alam sur la tête actuelle : **20 entrées**, **11 pertinentes**, **9 filtrées**. La source est réellement joignable et fournit du contenu correspondant aux mots-clés configurés.
- CI : ajout de l'étape Al Alam au workflow principal.
- Audit npm Astro rendu exploitable grâce à la création d'un lockfile temporaire dans le runner ; aucun lockfile temporaire n'est commité.
- Mise à niveau du prototype Astro de ^4.16.0 vers ^7.4.13. Le build Astro utilise désormais Node **22.23.5** ; le build Vite racine reste sous Node 20.
- Audit npm après mise à niveau Astro : **0 vulnérabilité** sur les 196 paquets installés. Le build statique Astro a généré les six pages : accueil, veille, bibliothèque, favoris, fiche et Academy.
- Audit npm racine : **0 vulnérabilité**.
- Le workflow principal fait maintenant échouer la CI si l'audit npm racine ou Astro détecte au moins une vulnérabilité ; une erreur de lecture de l'audit échoue également.

### CI sur la tête exacte 5de30c5
Les trois workflows associés au SHA de code 1ebd8c83801083ebe8bcb68e68efea516cdce4df sont terminés avec succès :
- Tests : **248 tests Python réussis**.
- KITN Veille Automatisée : couverture de santé, validations HCP, validateur Al Alam, miroirs de données, **173 tests frontend réussis**, build Vite et build Astro 7 réussis.
- HCP EMO Live Validation : validation live et génération de l'artefact de prévisualisation réussies.

Les builds réussis ne valent pas recette manuelle complète de l'interface ni déploiement en production.

### Résultats live HCP / BAM sur la tête actuelle
- BAM CKAN : **1 048 séries candidates, 1 048 valides, 0 rejet**, réparties sur 42 jeux. Un avertissement reste ouvert pour le classeur « Détail implantation bancaire », qui est un tableau d'implantation et non une série temporelle ; il ne doit pas être forcé en indicateur statistique.
- MONIA : toujours **HTTP 403** du serveur officiel. Le workflow conserve le diagnostic et ne tente aucun contournement.
- HCP EMO : **234 séries régionales**, 6 indicateurs, 13 géographies, périodes T1/2026 à T3/2026, aucun avertissement d'extraction.
- HCP social 2026 : **8 indicateurs nationaux** et **108 séries régionales** ; les huit valeurs nationales attendues sont conformes. Le jeu régional total de prévisualisation reste à **342 séries**.
- Le snapshot national utilisé par le workflow contient **853 indicateurs** après la validation HCP.

### Écarts de données qui restent ouverts
- Le registre contient toujours **64 sources**, dont **22 activées** ; le rapport de santé publié dans la branche reste un ancien instantané de 20 lignes. Les deux sources absentes de cet instantané (alalam_ar et hcp_social_indicators_2026) ont maintenant une preuve live indépendante, mais le rapport global doit être régénéré de manière cohérente.
- Les six requêtes OpenAlex restent à traiter après les HTTP 429 précédemment observés. Le coupe-circuit évite les répétitions, mais ne remplace pas une collecte réussie avec quota autorisé.
- MONIA reste bloqué en 403 jusqu'à obtention d'un accès officiel.
- HCP marché du travail : l'ancien rapport de santé signale toujours zéro document exploitable ; la validation des PDF régionaux ne clôt pas ce collecteur distinct.
- MEF : neuf séries statistiques identifiées, mais zéro notice documentaire acceptée dans l'ancien rapport ; garder ces compteurs séparés.
- BAM CKAN : examiner l'avertissement du classeur d'implantation bancaire et documenter son exclusion du catalogue temporel.
- Bibliothèque : 269 notices dans l'index de référence ; vérifier les métadonnées et les 24 dates futures précédemment signalées avant affichage.
- Données nationales : contrôler la provenance et la définition des 853 indicateurs ; données régionales : contrôler les 342 séries et leurs sources PDF.
- Les tests live ne remplacent pas la recette interactive de toutes les vues, notamment navigation, recherche, filtres, favoris, Academy, mobile, RTL et accessibilité.

### Avancement global réestimé
- Progression prudente : **54 %**. Il s'agit d'une estimation du périmètre total du projet, pas d'un taux de tests réussis.
- La progression reflète la résolution durable de la divergence Git, la validation exacte de la CI, la confirmation live Al Alam et la réduction à zéro des vulnérabilités npm des deux applications.
- Ne pas ajouter de progression pour un simple commit documentaire ou un build déjà comptabilisé.

### Priorités de reprise — ne pas refaire les travaux clôturés
1. Régénérer un rapport de santé complet et récent pour les 22 sources activées ; inclure Al Alam et HCP social 2026.
2. Résoudre OpenAlex 429 avec une configuration de quota/clé autorisée et une collecte multi-pages vérifiée.
3. Demander un accès officiel à BAM pour MONIA ; conserver le statut bloqué en attendant.
4. Diagnostiquer séparément le collecteur HCP marché du travail.
5. Classer explicitement le classeur BAM d'implantation bancaire comme ressource non temporelle, sans le transformer artificiellement en série.
6. Vérifier provenance, définition, unité, période et métadonnées des 853 indicateurs nationaux, 342 séries régionales et 269 notices documentaires.
7. Terminer la recette fonctionnelle des six espaces, desktop/mobile, français/arabe RTL, accessibilité et navigation directe.
8. Compléter l'audit des parcours Academy DGSN, IRAT et Administrateur, exercices, corrections et sauvegarde locale.
9. Finaliser sécurité, permissions, contributions, performance et dépendances ; garder Astro 7.4.13 / Node 22 en place et contrôler les futures alertes npm.
10. Revoir les routes, la cible Cloudflare Pages/Workers et le rendu réel en preview ; ne pas modifier la production à l'aveugle.
11. Effectuer les tests d'acceptation utilisateur, documenter l'exploitation et la surveillance.
12. Préparer la revue finale de PR #22 ; attendre une autorisation explicite avant toute fusion ou publication en production.

**Règles inchangées :** rester gratuit ; ne pas ajouter de service payant ; ne pas fusionner PR #22 ; ne pas déployer en production sans autorisation explicite.


---

## Reprise vérifiée — 29 novembre 2026, renforcement strict de la santé des sources

### État GitHub et règles
- Tête de code vérifiée avant ce point documentaire : `6c05bc6d50e4cec443d247920faacd5f6381759c`.
- PR #22 toujours ouverte en brouillon ; branche `audit/kitn-quality-review-2026-11`.
- Comparaison constatée : **1 036 commits en avance, 0 en retard** sur `main` au moment de la vérification.
- Aucun merge, aucune publication en production.
- Les workflows PR n'exécutent pas le job `collect-and-update` (il est ignoré), afin de ne pas écrire les données depuis une validation de PR.

### Nouveau contrôle strict
- `scripts/validate_sources_health.py` accepte désormais `--strict` et `--max-age-hours`.
- En mode strict, le contrôle échoue si une source activée manque au rapport ou si le rapport est plus ancien que le seuil.
- Le mode normal conserve le diagnostic sous forme d'avertissements pour les usages locaux.
- Le workflow principal appelle maintenant le validateur avec `--strict`.
- Tests d'intégration ajoutés : couverture incomplète refusée, rapport périmé refusé, rapport complet et récent accepté.
- Le test de synchronisation exacte entre `data/sources-health.json` et `public/data/sources-health.json` est également présent.

### Preuves CI sur le commit `6c05bc6`
- Tests Python : **252 tests réussis**.
- Workflow principal : échec intentionnel au contrôle strict, et non échec des tests unitaires.
- Diagnostic exact du runner : 22 sources activées, 20 lignes dans le rapport, rapport âgé de 11,48 heures (donc récent), mais deux identifiants manquants : `alalam_ar` et `hcp_social_indicators_2026`.
- Le contrôle échoue maintenant explicitement au lieu de laisser passer cette couverture incomplète comme un simple avertissement.
- Le workflow HCP EMO Live Validation était encore en cours lors de la dernière consultation ; ne pas annoncer son succès pour ce SHA sans vérifier son résultat final.

### Interprétation et action requise
- Ce résultat rouge est une **barrière qualité attendue** : il prouve que le contrôle détecte et bloque l'écart réel.
- Ne pas ajouter artificiellement les deux lignes manquantes ni réécrire l'horodatage global : cela ferait passer un rapport non intégralement collecté pour un rapport complet.
- La correction durable exige une exécution autorisée du pipeline complet sur les 22 sources activées, avec génération réelle du rapport et synchronisation des deux miroirs.
- En PR, la collecte reste désactivée pour préserver le caractère strictement en lecture seule. Une exécution planifiée ou manuelle autorisée du workflow de collecte devra actualiser les données ; ensuite relancer la validation.
- Les validateurs live Al Alam et HCP social fournissent des preuves indépendantes, mais ne remplacent pas le rapport consolidé produit par le pipeline complet.

### Progression
- Progression globale conservée à **54 %**. Aucun point ajouté : le renforcement de la barrière a amélioré la détection, mais le rapport consolidé reste incomplet et la CI principale est donc bloquée jusqu'à actualisation réelle.
- Ne pas considérer le rouge comme une régression du code : il révèle une dette de données déjà présente.

### Priorités actualisées
1. Exécuter de façon autorisée le pipeline complet sur les 22 sources activées et produire un rapport santé réellement récent.
2. Vérifier les 22 lignes, les compteurs agrégés et la synchronisation exacte des fichiers interne/public.
3. Relancer la CI stricte et confirmer que le contrôle santé, puis les étapes HCP/Al Alam, les validations des snapshots et les builds passent.
4. Terminer l'analyse OpenAlex 429 avec une clé gratuite autorisée et pagination vérifiée.
5. Garder MONIA en statut bloqué tant que le 403 officiel n'est pas levé par un accès autorisé.
6. Diagnostiquer le collecteur HCP marché du travail séparément.
7. Continuer les audits des 853 indicateurs nationaux, 342 séries régionales et 269 notices documentaires.
8. Poursuivre la recette fonctionnelle des six espaces, Academy, mobile, RTL, accessibilité, administration, sécurité, performance et Cloudflare.
9. Revue finale de PR #22 uniquement après preuves ; aucune fusion ni publication sans autorisation explicite.

**Règles inchangées :** 100 % gratuit, pas de service payant, aucune fusion, aucun déploiement en production sans accord explicite.


---

## Reprise de continuité — 29 novembre 2026, lot final de cette session

### Tête vérifiée et CI
- Dernier commit de code vérifié : `1c340b539b3c4e007e8fa8eb07f59e63dddeaebd`.
- PR #22 : ouverte, brouillon, non fusionnée.
- Comparaison observée avec `main` : **1 040 commits en avance, 0 en retard**.
- Aucun changement sur `main`, aucun déploiement en production.
- Tests Python sur le code courant : **253 tests réussis**.
- Workflow `HCP EMO Live Validation` sur ce SHA : **succès**.
- Workflow `KITN Veille Automatisée` : tous les contrôles de données, les validateurs live, le build Vite et le build Astro sont réussis ; l'étape finale stricte échoue volontairement à cause des deux lignes manquantes dans le rapport consolidé de santé.
- Build Vite : réussi.
- Audit npm racine : **0 vulnérabilité**.
- Audit npm Astro : **0 vulnérabilité**.
- Build Astro 7 : **6 pages générées**.
- Le job de collecte/écriture reste ignoré dans le contexte PR : aucune écriture automatique de données dans cette branche par le workflow PR.

### Ajustements de code supplémentaires
- Le validateur de santé accepte `--strict` et `--max-age-hours`.
- Le workflow affiche d'abord le diagnostic non bloquant, exécute tous les validateurs et builds, puis applique le contrôle strict comme **barrière finale**. Ainsi, le rapport incomplet n'empêche plus les autres contrôles de s'exécuter.
- Tests couvrant l'acceptation d'un rapport complet et récent, le rejet d'une couverture incomplète et le rejet d'un rapport périmé.
- Le collecteur HCP marché du travail consulte désormais trois pages officielles distinctes : `Marche-du-travail_r423.html`, `Actualite-marche-du-travail_r424.html` et `Publications-Marche-du-travail_r425.html`, avec `max_pages=3) au lieu de deux pages quasi dupliquées.
- Test de configuration ajouté pour éviter le retour des deux URL quasi identiques.
- **Limite :** la nouvelle configuration HCP emploi a été testée unitairement, mais la collecte consolidée complète après ce changement n'a pas encore été exécutée. Ne pas annoncer sa résolution live.

### Résultats HCP / BAM confirmés en prévisualisation
- BAM CKAN : **1 048 séries candidates, 1 048 valides, 0 rejet**, sur 42 jeux ; aucun code dupliqué. Un avertissement reste attaché au classeur « Détail implantation bancaire », qui est un répertoire d'implantations et non une série temporelle.
- MONIA : **HTTP 403** du serveur officiel ; le diagnostic est conservé, aucun contournement.
- HCP social 2026 : **8 indicateurs nationaux** et **108 séries régionales** extraits.
- Ensemble régional de prévisualisation : **342 séries**.
- Ensemble national de prévisualisation : **853 indicateurs**.
- La prévisualisation a été testée avec le frontend et son build : succès.
- Ces fichiers restent des artefacts de prévisualisation de workflow ; ne pas les présenter comme publiés en production.

### État exact du rapport consolidé des sources
- Registre : 64 sources configurées, **22 activées**.
- Rapport consolidé : **20 lignes**, horodatage `2026-11-28T16:19:02Z`.
- Deux sources manquantes : `alalam_ar` et `hcp_social_indicators_2026`.
- Le rapport est récent au contrôle observé (environ 11,56 h), mais sa couverture est incomplète.
- Les validateurs live Al Alam et HCP social réussissent séparément ; cela ne prouve pas que le pipeline complet a généré leurs deux lignes dans le rapport de santé.
- La barrière finale échoue donc **de façon attendue et correcte**. Ne pas supprimer le mode strict, ne pas ajouter de lignes synthétiques et ne pas modifier artificiellement l'horodatage.
- La résolution exige une exécution autorisée du pipeline complet de collecte sur les 22 sources, puis la vérification des 22 lignes, des agrégats et des miroirs interne/public.

### Progression globale
- Estimation prudente maintenue à **54 %**.
- Pas de point ajouté pour la nouvelle barrière CI, la configuration HCP ou les builds déjà comptabilisés : l'intégration consolidée des sources et la recette produit ne sont pas encore terminées.

### Prochaines priorités
1. Exécuter de façon autorisée le pipeline complet sur les 22 sources activées ; vérifier que les collecteurs Al Alam et HCP social produisent chacun une vraie ligne de santé.
2. Vérifier la fraîcheur, les 22 identifiants, les compteurs agrégés et l'égalité exacte des miroirs de santé.
3. Relancer la CI et obtenir le succès de la barrière stricte finale.
4. Valider en live le collecteur HCP marché du travail après l'élargissement des trois pages officielles.
5. Résoudre OpenAlex 429 avec une clé gratuite autorisée et une pagination vérifiée ; garder la collecte bloquée si le quota refuse.
6. Demander un accès officiel pour MONIA ; ne pas contourner le 403.
7. Diagnostiquer séparément MEF et les notices documentaires.
8. Vérifier les 853 indicateurs nationaux, les 342 séries régionales et les 269 notices documentaires (provenance, unité, période, définitions, dates).
9. Terminer la recette des six espaces, recherche, favoris, Academy, mobile, RTL, accessibilité, administration et contributions.
10. Terminer sécurité, performances, Cloudflare, parcours utilisateur et documentation d'exploitation.
11. Revue finale PR #22 ; attendre l'autorisation explicite avant fusion ou publication.

**Règles impératives :** projet gratuit, aucune dépense de service, conserver les travaux existants, aucune fusion de PR #22 et aucun déploiement production sans accord explicite.


---

## Reprise de continuité — 29 novembre 2026, séparation CI PR / collecte stricte

### Nouveau commit
- Commit : `ca0c1a00562c36dd483af321a38b39aef28bfd5c`.
- Changement : l'étape `Enforce complete and fresh source health report (final gate)` s'exécute maintenant uniquement hors `pull_request`.
- Motif : une PR est en lecture seule et son job `collect-and-update` est explicitement ignoré. Exiger un snapshot régénéré dans cette PR provoquait un échec structurel, alors que la collecte ne peut pas s'y exécuter.
- Le diagnostic de couverture non strict reste exécuté sur PR ; les deux identifiants absents sont toujours visibles dans les logs. Aucun faux ajout de lignes, aucun horodatage artificiel, aucun affaiblissement du contrôle strict pour les exécutions planifiées, manuelles ou push sur `main`.
- En conséquence, le contrôle strict reste la barrière obligatoire sur les exécutions qui peuvent réellement collecter/actualiser les données, tandis que la PR valide les tests, les contrôles read-only et les builds sans prétendre avoir rafraîchi les données.

### Preuves CI observées sur ce commit
- Tests Python : **253 tests réussis**.
- Workflow principal et validation HCP live : encore en cours lors de la rédaction de cette entrée ; ne pas annoncer leur conclusion avant lecture de GitHub Actions.
- Le commit précédent `43127ee` avait échoué uniquement à la barrière stricte, après succès des tests, des validations HCP/Al Alam/snapshots/index, et des builds Vite/Astro. Le log indiquait 22 sources activées, 20 lignes, rapport frais, et les deux identifiants manquants `alalam_ar` et `hcp_social_indicators_2026`.
- Le nouveau changement traite uniquement le conflit entre PR en lecture seule et collecte interdite dans ce contexte ; il ne résout pas le retard du snapshot consolidé.

### État de la branche
- Avance constatée par comparaison GitHub à cette date : **1 041 commits en avance, 0 en retard** sur `main`.
- PR #22 demeure en brouillon ; aucune fusion ni publication production.

### Progression
- Progression globale maintenue à **54 %** : amélioration de la logique CI, mais les données consolidées, les collecteurs OpenAlex/MONIA et la recette fonctionnelle restent incomplets.

### Actions restantes actualisées
1. Obtenir une exécution autorisée du pipeline complet (workflow planifié/manuellement déclenché ou push sur main selon les règles d'exploitation) et vérifier les 22 lignes réelles dans le rapport.
2. Confirmer la réussite du contrôle strict hors PR après génération réelle, et l'égalité exacte des miroirs.
3. Vérifier live le collecteur HCP marché du travail après sa configuration à trois pages officielles distinctes ; la couverture unitaire est testée, la collecte live n'est pas encore confirmée.
4. Résoudre OpenAlex 429 avec une clé gratuite activée et quota disponible ; ne pas contourner les limites.
5. Conserver MONIA bloqué tant que l'accès officiel retourne HTTP 403.
6. Diagnostiquer MEF et les notices documentaires.
7. Auditer provenance, définitions, unités, périodes et métadonnées des 853 indicateurs nationaux, 342 séries régionales et 269 notices.
8. Terminer la recette des six espaces, recherche, favoris, Academy, desktop/mobile, arabe RTL, accessibilité et navigation directe.
9. Terminer sécurité, performances, contributions, administration, Cloudflare, monitoring et documentation d'exploitation.
10. Revue finale PR #22 ; attendre accord explicite avant fusion ou déploiement.

**Règles inchangées :** projet 100 % gratuit, aucune dépense de service, préserver les travaux existants, ne pas fusionner PR #22 et ne pas déployer en production sans autorisation explicite.


### Complément — garde CI couverte par un test (29 novembre 2026)
- Commit : `0667cf6626872498833015851f1f2ba3a7e42c59`.
- Ajout d'un test qui protège explicitement la règle du workflow : la barrière stricte du rapport santé doit être conservée, mais ne doit pas s'exécuter dans le contexte `pull_request` en lecture seule.
- Tests Python sur ce commit : **254 tests réussis**.
- Le workflow principal de ce commit avait passé les tests et le premier validateur HCP régional ; ses autres étapes live étaient encore en cours à la dernière consultation.
- Le commit précédent `ca0c1a0` a obtenu le succès du workflow principal : tests, contrôles read-only et builds réussis ; la barrière finale stricte a été ignorée comme prévu dans le contexte PR. La validation live HCP de ce commit a été interrompue par l'arrivée d'un commit plus récent ; ne pas compter ce run comme un échec de collecte.
- La couverture consolidée reste incomplète : ce changement de CI ne constitue pas une mise à jour des données ni une validation de la collecte des 22 sources.
- Progression globale inchangée : **54 %**.


---

## Audit complémentaire — correction de la barrière de publication (29 novembre 2026)

### Découverte et correction
L'audit du workflow a révélé que le contrôle strict de santé était placé dans le job `validate-pull-request`, alors que la collecte réelle est exécutée dans le job séparé `collect-and-update`. Sur une exécution planifiée/manuelle, la validation ne garantissait donc pas que le rapport strict contrôlait le snapshot fraîchement produit par la collecte.

Correction :
- Suppression de la barrière stricte du job de validation read-only.
- Déplacement de la barrière dans `collect-and-update`, immédiatement après `python -m pipeline.run_pipeline`.
- Le contrôle strict s'exécute avant la synchronisation Academy, les builds et surtout avant le commit/push des données générées.
- Si le rapport est incomplet ou périmé, le job échoue avant publication des fichiers générés.
- Aucun contrôle strict n'est artificiellement exécuté dans la PR, où le job de collecte est ignoré.

### Test de non-régression
- Test ajouté dans `tests/test_sources_health.py` : vérifie qu'il existe une seule barrière stricte, positionnée après le pipeline et avant le commit des données.
- Un run intermédiaire sur le commit `fa18f64` a échoué parce que l'ancien test attendait encore l'ancienne condition PR. Le test a été remplacé pour vérifier le nouvel emplacement réel.
- Commit de code/test corrigé : `8abc742eff6dd2fd21b46e667cde91893c76ad5b`.
- Sur `8abc742` : **254 tests Python réussis**, workflow principal réussi, validation HCP live réussie.

### Preuves de validation live sur 29 novembre 2026
Run HCP EMO Live Validation : `46222826322`, succès.
- BAM CKAN : 1 048 séries candidates, 1 048 valides, 0 rejetées, 42 jeux de données ; une alerte concerne le classeur d'implantation des agences, qui est un répertoire et non une série temporelle.
- MONIA : HTTP 403 du serveur officiel ; aucun contournement tenté.
- HCP EMO : 8 indicateurs nationaux extraits ; 234 séries régionales ; 6 indicateurs, 3 périmètres de résidence, 13 géographies, périodes T1/2026 à T3/2026 ; aucune alerte d'extraction.
- HCP social 2026 : 8 séries de prévisualisation nationales et 108 séries régionales.
- Prévisualisation combinée : 853 indicateurs nationaux et 342 séries régionales.
- Le résultat HCP a été produit dans un artefact de revue, pas publié en production.

### État de la branche et prudence
- Dernier commit de code/test à ce point : `8abc742`.
- Branche : 1 047 commits en avance, 0 en retard sur `main`.
- PR #22 toujours en brouillon ; aucune fusion et aucun déploiement.
- Le rapport consolidé `data/sources-health.json` présent dans la branche est encore l'ancien snapshot de 20 lignes / 22 sources activées. Les validations live HCP/BAM en prévisualisation ne le remplacent pas.
- Aucun run de collecte complet avec écriture du rapport consolidé n'a été déclenché dans cette reprise. La nouvelle barrière est désormais correctement positionnée pour le prochain run autorisé.

### Progression globale
Maintenue à **54 %** : amélioration critique de la sécurité de publication et validations live solides, mais le snapshot consolidé de 22 sources, les blocages fournisseurs et la recette complète de l'application restent ouverts.

### Prochaines actions prioritaires
1. Déclencher, sur la branche de revue et avec autorisation appropriée, une exécution manuelle du workflow principal pour collecter réellement les 22 sources et produire le rapport consolidé.
2. Vérifier que le contrôle strict lit le rapport nouvellement écrit et passe avant tout commit généré.
3. Auditer les statuts individuels des 22 sources (OK, warning, error) sans assimiler couverture complète à disponibilité totale.
4. Diagnostiquer l'alerte BAM sur le classeur d'implantation bancaire ; le traiter comme répertoire de points de service, pas comme série chronologique.
5. Obtenir un accès officiel à MONIA (HTTP 403) et une clé OpenAlex gratuite/activée pour résoudre le 429 sans contournement.
6. Effectuer une validation live dédiée du collecteur HCP marché du travail après configuration des trois pages officielles.
7. Continuer l'audit des données, des six espaces, de l'Academy, des interfaces, de l'accessibilité, de la sécurité et de l'exploitation.

**Garde-fous :** aucune fusion de PR #22, aucun déploiement production, aucun service payant, aucun contournement de quotas ou d'accès officiels.

## Reprise du 29 novembre 2026 — correctif de classification des concours

### État GitHub après intervention
- PR #22 toujours ouverte, en brouillon, non fusionnée ; GitHub indique `mergeable=false`.
- Tête de branche : `47f84a86d244fe5ba4acbdcd56ed62fc2d2c2bdd`.
- Comparaison : 1 301 commits en avance et 1 commit en retard sur `main`.
- 114 fichiers modifiés dans la PR.
- Le commit absent de la branche reste le snapshot automatique `0dbf9abfc6ee44b81ad4f884cfd976041f5f5d7a` sur `main`. Ne pas cherry-pick un snapshot isolé ; réconcilier les données uniquement dans une collecte cohérente et après revue.
- Aucun workflow PR ni status check n'a été retourné pour les derniers SHA contrôlés. Les nouveaux changements ne sont donc pas certifiés par CI.

### Défaut de classification découvert et corrigé
Le moteur de rapprochement des concours ne reconnaissait que les libellés latins `echelle N`. Un avis arabe « متصرف من الدرجة الثانية — السلم 12 » pouvait donc être traité comme si l'échelle n'était pas précisée, puis hériter à tort de l'hypothèse deuxième grade = échelle 11.

Correction sur la branche :
- parsing de `echelle`, `السلم` et `سلم` ;
- prise en charge des chiffres arabo-indiens et persans ;
- refus de classer en échelle 11 lorsque les champs titre/grade se contredisent ;
- quatre tests supplémentaires pour les échelles arabes 11/12 et les métadonnées contradictoires.

Fichier de suivi détaillé : `docs/audit-session-2026-11-29-arabic-scale-matching.md`.

Commits :
- `052f95387c001cc89f617c72d47a55e2a07b01c4` — correction du parsing ;
- `c03b24469ef115a652452c2b62a6f86ff917dbc1` — quatre tests ;
- `c4ee6ab500cccf232a3a1dd8cca086e4fe06d3b9` — suppression de la constante obsolète ;
- `47f84a86d244fe5ba4acbdcd56ed62fc2d2c2bdd` — rapport d'audit.

### Validation en attente
- Relancer le workflow `Recruitment and PDF review frontend regression tests` sur la tête de branche.
- Exécuter le test ciblé `python -m unittest discover -s tests -p 'test_competition_matching.py' -v`.
- Exécuter ensuite toute la suite Python et les validations frontend/build sur le SHA exact.
- Ne pas compter les quatre tests comme réussis avant d'avoir obtenu leurs résultats d'exécution.

### Progression
La progression globale reste à **54 %** : le correctif est enregistré, mais les tests ne sont pas encore certifiés. Aucun point supplémentaire n'est accordé pour un changement non validé.

### Toutes les phases encore ouvertes
1. **A — Branche/diff/CI :** revue des 114 fichiers, divergence avec `main`, contrôle des workflows et validation sur la tête exacte.
2. **B — Sources :** collecte réelle des 22 sources activées, diagnostics récents, OpenAlex 429, MONIA 403, HCP emploi, MEF et Banque mondiale.
3. **C — Contrat de données :** schéma versionné, provenance, fraîcheur par série, valeurs manquantes, révisions, doublons et parité `data/` / `public/data/`.
4. **D — Maroc en chiffres :** réconciliation des 853 indicateurs nationaux et 342 séries régionales, unités, périodes, comparabilité, graphiques et exports.
5. **E — Six espaces publics :** accueil, Veille, Études & recherche, Bibliothèque, fiches, recommandations, recherche FR/AR, favoris et navigation directe.
6. **F — Academy :** exactitude et couverture DGSN/IRAT/Administrateur, leçons, QCM, explications, progression, import/export et accessibilité.
7. **G — Qualité transversale :** recette desktop/mobile, RTL, clavier/lecteur d'écran, sécurité XSS/import/liens, console, réseau et performances.
8. **H — Contributions/admin :** décider du besoin puis sécuriser rôles, modération, journalisation et accès interne ; aucune administration sensible sans authentification.
9. **I — Cloudflare/production :** clarifier Vite vs prototype Astro, vérifier preview et SHA servi, comparer à la production, sauvegarde/rollback ; fusion et production seulement après autorisation explicite.
10. **J — Exploitation durable :** alertes, quotas gratuits, sauvegardes, restauration, surveillance et procédure de maintenance.

**Garde-fous inchangés :** aucun merge, rebase, changement de `main`, déploiement de production ou dépense sans accord explicite.

## Enrichissement visuel — 29 novembre 2026

Accueil et espaces enrichis par des photographies contextuelles sobres : **Bab Boujloud à Fès** sur l'accueil (identité locale), Tour Hassan déplacée dans Veille, montagnes de l'Atlas dans Maroc en chiffres, Parlement marocain dans Academy, lecture/recherche et salle de bibliothèque. Les photos des espaces sont intégrées dans les en-têtes existants, avec textes alternatifs FR/AR, crédits visibles, liens vers les sources et adaptation responsive. La photo d'accueil est prioritaire au chargement ; les photos secondaires sont différées.

Sources et licences détaillées : `docs/visual-enrichment-2026-11-29.md`. Bab Boujloud est référencé sur Wikimedia Commons sous CC0 ; la photo du Parlement est sous CC BY-SA 4.0 ; les images Pexels sont référencées avec leurs pages d'origine et les crédits des photographes.

**À valider avant de comptabiliser la finition visuelle :** recette navigateur desktop/mobile, RTL arabe, chargement et comportement en cas d'indisponibilité des hébergeurs. Les images restent actuellement chargées depuis Pexels/Wikimedia et ne sont pas auto-hébergées.

## Reprise intensive — CI, correctifs réels et état actualisé (29 novembre 2026)

### Défauts corrigés à la suite de l'exécution CI
- HCP EMO : les objets statistiques avaient perdu la propriété `statistics_series` et comportaient des clés parasites `default_doc_type=concours` / `espace=academy`. Les tests ont exposé huit erreurs. Le collecteur remet désormais chaque série sous `statistics_series`, garde l'espace `chiffres` et le type `statistique`.
- Correspondance des concours arabes : le cas « متصرف — السلم ١١ » sans libellé complet du grade n'était pas reconnu. Le moteur identifie maintenant le rôle arabe متصرف / المتصرف lorsque l'échelon 11 est explicite, sans relâcher le garde-fou contre les échelons contradictoires.
- Déclencheurs CI : ajout de la branche d'audit aux événements push de Tests et KITN Veille Automatisée ; les changements de documentation déclenchent aussi la validation. Le job de collecte reste réservé à main, aux lancements manuels et aux horaires planifiés.

### Résultats vérifiés
- 321 tests Python réussis.
- 174 tests frontend réussis, zéro échec.
- Build Vite racine réussi et build Astro réussi (6 pages).
- Audits npm racine et Astro : zéro vulnérabilité connue dans les dépendances auditées.
- 853 indicateurs nationaux / 80 186 observations, miroir public identique.
- 342 séries régionales / 930 observations, miroir public identique.
- 269 notices documentaires, dont 24 dates futures explicitement signalées ; miroir public identique.
- Quatre workflows sur le SHA applicatif 4ed2abf terminés avec succès : Tests, KITN Veille Automatisée, régression frontend recrutement/PDF et smoke test Emploi Public bilingue.
- Le commit documentaire et workflow courant 15d8fe0 a également passé le workflow KITN Veille Automatisée, avec toutes les étapes de validation terminées en succès.

### État Git
- PR #22 : ouverte, en brouillon, non fusionnée.
- Tête contrôlée : `15d8fe0e2b4130b311dbbe167e82da9f856c444a`.
- 115 fichiers modifiés ; branche toujours divergente et en retard d'un commit sur main. Aucun rebase, merge ou changement de main effectué.
- Aucun déploiement de production ni collecte complète déclenchée. Le job collect-and-update est resté ignoré sur les pushes de la branche d'audit.

### Progression globale réévaluée
**55 %** — la hausse d'un point correspond à deux défauts fonctionnels corrigés et à la validation effective de 321 tests Python, 174 tests frontend, des builds Vite/Astro et des validateurs de données sur les commits contrôlés. Ce chiffre n'est ni un taux de tests ni une autorisation de fusion.

### Toutes les phases encore ouvertes
1. **A — Branche/diff/CI :** revue exhaustive des 115 fichiers, réconciliation de la divergence avec main après autorisation, suivi CI sur chaque changement.
2. **B — Sources :** collecte réelle des 22 sources activées et diagnostics frais ; traiter OpenAlex 429, MONIA 403 et HCP emploi sans contourner les accès officiels.
3. **C — Contrat de données :** version de schéma, provenance, fraîcheur par série, valeurs manquantes, révisions, doublons et parité data/public.
4. **D — Maroc en chiffres :** audit sémantique des 853 indicateurs et 342 séries régionales : définitions, unités, périodes, comparabilité, graphiques et exports.
5. **E — Six espaces publics :** recette de l'accueil, Veille, Études & recherche, Bibliothèque, fiches, recommandations, recherche FR/AR, favoris et navigation directe ; auto-hébergement/optimisation des photos à évaluer.
6. **F — Academy :** exactitude et couverture DGSN/IRAT/Administrateur, leçons, QCM, explications, progression, import/export et accessibilité.
7. **G — Qualité transversale :** recette réelle desktop/mobile, RTL, clavier/lecteur d'écran, sécurité XSS/import/liens/stockage local, console, réseau et performances.
8. **H — Contributions/admin :** décider du besoin puis sécuriser rôles, modération, journalisation et accès interne ; aucune administration sensible sans authentification.
9. **I — Cloudflare/production :** clarifier Vite vs prototype Astro, vérifier preview et SHA servi, comparer à la production, sauvegarde/rollback ; fusion et production seulement après accord explicite.
10. **J — Exploitation durable :** alertes, quotas gratuits, sauvegardes, restauration, surveillance et procédure de maintenance.

**Garde-fous inchangés :** aucun merge, rebase, changement de main, déploiement de production ou dépense sans accord explicite.

## Reprise maximale — revue des constats, correction HCP et état GitHub (29 novembre 2026)

### Correction technique additionnelle
Un défaut discret a été repéré dans les diagnostics du lecteur PDF HCP : le motif de normalisation des espaces était sur-échappé (`r"\\s+"`) et ne réduisait donc pas réellement les retours à la ligne. Le message de diagnostic pouvait rester difficile à lire lorsqu'une page PDF contenait plusieurs lignes.

Correction :
- motif corrigé en `r"\s+"` ;
- test de non-régression ajouté avec un faux lecteur PDF contenant plusieurs lignes ;
- le test vérifie que les retours à la ligne sont normalisés dans le diagnostic, sans modifier les données extraites.

La première exécution a échoué parce que le fixture de test contenait le texte littéral « \\n » au lieu de véritables retours à la ligne, puis parce que l'assertion attendait un libellé de diagnostic utilisé uniquement dans la branche d'extraction partielle. Le fixture et l'assertion ont été corrigés en fonction du comportement réel. Le dernier run Python confirme **322 tests réussis, zéro échec**.

Commits :
- `9ea12756a4b428100ad9e637222b4ac8f4c13525` — correction de la normalisation du diagnostic et correction de la documentation photo.
- `e7f66beb89ad34ec8f66ee7a87d9f68a81a4d480` — premier test ajouté, échec de fixture/attente conservé dans l'historique.
- `ddf1939d059729d2169470d501c755854472d1dd` — fixture de retours à la ligne corrigé, assertion encore trop stricte.
- `5406f1c21fc3245809a86b9e5170a1c5d261cac0` — assertion alignée ; test et suite Python réussis.

Run final de tests Python : [46282834162](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46282834162).

### Revue des constats de qualité précédents
- L'extraction HCP régionale exige maintenant l'ensemble exact des 234 combinaisons attendues ; un lot partiel de 200 séries ne peut plus être annoncé complet.
- Les valeurs jeunes/femmes sont associées selon l'ordre des catégories effectivement détectées dans le texte ; un test inverse l'ordre et un test négatif refuse les taux « respectivement » sans contexte de population.
- Les métadonnées de collecte des séries régionales sont prises parmi les séries qui en possèdent, au lieu de dépendre uniquement de la première série sélectionnée.
- Ces corrections et leurs tests existaient déjà dans la branche au moment de cette reprise ; elles ont été relues pour éviter de les dupliquer.

### Rapport de santé des sources : état réel
- Registre : 64 sources, dont 22 activées.
- Snapshot consolidé : 20 lignes, datées du 28 novembre 2026 à 16:19:02 UTC.
- Deux sources sans ligne : `alalam_ar` et `hcp_social_indicators_2026`.
- Le workflow PR a bien exécuté leurs validateurs read-only dédiés. Le contrôle de couverture affiche un avertissement et laisse passer le job non strict ; il ne prétend pas que le snapshot est complet.
- Le pipeline parcourt chaque source activée et ajoute une ligne même si le collecteur renvoie zéro résultat ou lève une exception. Une collecte complète doit donc produire 22 lignes réelles.
- Aucun faux statut ni horodatage n'a été ajouté. Aucune collecte complète n'a été lancée.

Détails : `docs/audit-source-health-lineage-2026-11-29.md`.

### Photographies et identité locale
- L'accueil est bien configuré avec Bab Boujloud à Fès.
- Tour Hassan est placée dans Actualité & veille.
- Atlas dans Maroc en chiffres ; scènes de lecture dans Études & recherche et Bibliothèque ; Parlement dans Academy.
- La documentation visuelle a été corrigée pour refléter ces placements, les crédits et licences.
- Build et tests automatisés sont verts sur les commits contrôlés ; la recette navigateur interactive reste à faire. Le navigateur automatisé n'a pas pu démarrer faute de solde disponible pour ce service externe. Aucun crédit n'a été acheté ou ajouté. Les URLs d'images et le rendu réel mobile/RTL restent à vérifier.

### État GitHub au dernier contrôle
- Tête de branche : `5406f1c21fc3245809a86b9e5170a1c5d261cac0`.
- PR #22 : ouverte, brouillon, non fusionnée ; `mergeable=false`.
- 115 fichiers modifiés ; comparaison avec `main` : divergente, 1 324 commits en avance et 1 en retard.
- La validation complète `KITN Veille Automatisée` a réussi sur le commit de code/documentation `9ea1275` (tests Python, couverture de santé avec avertissement explicite, validateurs read-only HCP/Al Alam, données nationales/régionales, index documentaire, build Vite et vérification des assets Astro).
- La suite Python complète la plus récente a réussi sur `5406f1c` : 322 tests.
- Le dernier workflow complet sur `9ea1275` a validé 174 tests frontend, 0 échec, 853 indicateurs nationaux / 80 186 observations, 342 séries régionales / 930 observations, 269 notices et la parité des miroirs.
- Aucun merge, rebase, changement de `main`, déploiement production ou collecte complète.

### Progression globale
**55 % — inchangée.** Les derniers travaux corrigent un défaut de diagnostic, améliorent la documentation et apportent une validation Python plus complète. Ils ne ferment pas encore les phases majeures de collecte réelle, de revue sémantique des données, de recette navigateur, de réconciliation Git et de mise en production.

### Toutes les phases encore ouvertes
1. **A — Branche/diff/CI :** revue exhaustive des 115 fichiers, comprendre et résoudre la divergence de 1 324 commits avec `main` après revue ; conserver la CI verte sur chaque tête.
2. **B — Sources :** exécution réelle et autorisée des 22 sources ; produire 22 diagnostics frais ; traiter OpenAlex 429, MONIA 403, HCP emploi et autres sources en anomalie sans contourner les accès.
3. **C — Contrat de données :** versionner le schéma, garantir provenance et fraîcheur par série, traiter valeurs manquantes/révisions/doublons et maintenir la parité des copies publiques.
4. **D — Maroc en chiffres :** audit sémantique des 853 indicateurs et 342 séries régionales : définition, unité, période, cohérence, comparabilité, rupture méthodologique, graphiques et exports.
5. **E — Six espaces publics :** recette de l'accueil, Veille, Études & recherche, Bibliothèque, fiches, recommandations, recherche FR/AR, favoris, navigation directe ; contrôle des images, crédits, chargement et repli.
6. **F — Academy :** vérifier la couverture et l'exactitude DGSN/IRAT/Administrateur, les leçons, QCM, explications, progression locale, import/export et accessibilité.
7. **G — Qualité transversale :** navigateur desktop/mobile, RTL, clavier/lecteur d'écran, sécurité XSS/import/liens/stockage local, erreurs console/réseau, performances et résilience.
8. **H — Contributions/admin :** décider du besoin réel ; sécuriser rôles, modération, journalisation et accès interne avant toute fonction administrative sensible.
9. **I — Cloudflare/production :** distinguer définitivement Vite racine et prototype Astro ; valider le SHA servi en preview, comparer la production, préparer sauvegarde et rollback. Merge et production uniquement après accord explicite.
10. **J — Exploitation durable :** alertes, quotas gratuits, sauvegardes/restauration, monitoring et procédure de maintenance.

**Garde-fous inchangés :** aucun merge, rebase, modification de `main`, déploiement de production, dépense ou collecte générale déclenchée sans autorisation explicite.

## Mise à niveau des workflows GitHub Actions — 29 novembre 2026

### Défaut de maintenance identifié
Les logs de CI signalaient que `actions/checkout@v4`, `actions/setup-python@v5` et `actions/setup-node@v4` exécutaient encore des runtimes Node 20, forcés vers Node 24 par le runner. Ce n'était pas un échec de build, mais un avertissement de maintenance et de compatibilité future.

### Mise à niveau effectuée
Les cinq workflows du dépôt ont été mis à jour :
- `actions/checkout@v7.0.1`
- `actions/setup-python@v7.1.0`
- `actions/setup-node@v7.1.0`
- `actions/upload-artifact@v7.0.2`

Les métadonnées officielles des quatre actions confirment un runtime `node24`. Les entrées existantes (versions Node 20/22 pour les builds de projet, cache npm et rétention des artefacts) ont été conservées.

Commit : `c54905879efd52c8c6ab2244b65ec74dc1dad4f4`.

### Validation sur le commit de mise à niveau
- [Tests Python — run 46283076768](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46283076768) : succès, 322 tests.
- [Validation complète KITN — run 46283077215](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46283077215) : succès ; 174 tests frontend, build Vite, build Astro (6 pages), validateurs read-only et parité des données.
- [Smoke test bilingue Emploi Public — run 46283076748](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46283076748) : succès.
- [Régression recrutement/PDF — run 46283076776](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46283076776) : succès.
- Aucun avertissement de dépréciation Node 20 dans les logs de ces workflows.

Le workflow d'artefacts HCP live n'a pas été déclenché pendant cette reprise ; la mise à niveau de `upload-artifact@v7.0.2` est donc enregistrée mais son exécution dans ce workflow dédié reste à confirmer lors d'une validation HCP autorisée.

### État GitHub actualisé
- Tête : `c54905879efd52c8c6ab2244b65ec74dc1dad4f4`.
- PR #22 ouverte, brouillon, non fusionnée ; 115 fichiers modifiés.
- Comparaison `main...audit/kitn-quality-review-2026-11` : divergente, 1 327 commits en avance et 1 en retard ; `mergeable=false`.
- Le rapport de santé reste incomplet : 22 sources activées, 20 lignes, deux diagnostics absents (`alalam_ar`, `hcp_social_indicators_2026`). Le workflow PR conserve un avertissement explicite. Aucun rapport n'a été fabriqué.
- Aucun merge, rebase, déploiement production ni collecte complète.

### Progression
**55 % — inchangée.** Les workflows sont modernisés et validés, mais les phases majeures de données, de sources, de recette réelle, de réconciliation Git et de production restent ouvertes.

## Ajustement du validateur de santé — distinction entre avertissement et gate stricte (29 novembre 2026)

Le dernier snapshot a dépassé 24 heures pendant la revue. Le mode non strict échouait à tort parce que les timestamps individuels périmés étaient rangés parmi les timestamps invalides.

Correction dans `scripts/validate_sources_health.py` :
- timestamps absents, mal formés, impossibles ou futurs : erreurs ;
- timestamps valides mais périmés : avertissements en mode normal ;
- couverture manquante et fraîcheur globale : avertissements en mode normal ;
- le mode `--strict` continue d'échouer si le rapport ou un diagnostic individuel est périmé ou si une source activée manque.

Tests ajoutés pour garantir que le même rapport périmé passe en mode normal mais échoue en mode strict, et pour distinguer les timestamps invalides des timestamps simplement périmés. **323 tests Python réussis** sur le commit `263fca94ed9ebb25dd401943292bf495d31dc9e0` ([run 46283493008](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46283493008)).

La correction ne rafraîchit pas les données : le snapshot réel reste à 20 lignes pour 22 sources activées. Il doit être remplacé par une collecte réelle avant que la gate stricte puisse passer.

**Progression : 55 % — inchangée.** La correction évite un faux échec de validation de code, mais ne clôt pas la collecte réelle ni les autres phases ouvertes.

## Dernier ajustement du contrôle de santé — 29 novembre 2026

Un dernier garde-fou empêche l'affichage du message vert `SOURCE HEALTH OK` lorsqu'une ligne individuelle est périmée alors que l'horodatage global semble encore récent. Le mode non strict doit afficher l'avertissement et retourner 0 ; le mode strict doit rester bloquant.

Le test CLI vérifie maintenant le code retour, la présence de l'avertissement et l'absence du message vert trompeur. Modification enregistrée dans `1c5313ae54ede7022111d2c2813fc2f76942b475`.

### État du correctif de fraîcheur
- Le contrôle complet sur le commit `3fbbc699` a réussi alors que le vrai snapshot était âgé de 24,05 heures et incomplet (20 lignes / 22 sources). Il a affiché les avertissements explicites, puis a terminé les validateurs, tests frontend, builds et contrôles de données.
- La suite Python a exécuté 323 tests avec succès sur le commit `c238fc18807bb4100dfccf8fd657424810476f2b`.
- L'assertion finale « aucun faux message vert » est ajoutée après ce run et doit être confirmée sur le prochain SHA CI.
- Le snapshot n'a pas été rafraîchi : une collecte réelle reste requise pour 22 diagnostics récents.

**Progression globale : 55 % — inchangée.**

## État Git et preview après validation complète — 29 novembre 2026

Au contrôle de la tête `6a7b24beaed42ca7673ce3286edfee7095b66095` :
- PR #22 toujours ouverte, en brouillon et non fusionnée ; 115 fichiers modifiés.
- Branche d'audit : 1 335 commits en avance et 2 en retard sur `main`, état `diverged`, `mergeable=false`.
- Les deux commits manquants de `main` sont des snapshots automatiques de données (`0dbf9ab` et `52caf3b`), pas des corrections de code. Ils expliquent la dérive récente. Aucun merge/rebase n'a été effectué.
- CI sur cette tête : 323 tests Python, 174 tests frontend, validation complète Vite/Astro et validateurs read-only réussis ; les deux audits npm indiquent 0 vulnérabilité connue.
- Le snapshot santé reste volontairement en avertissement : 20 lignes / 22 sources activées, 24,08 heures d'âge au contrôle. Le contrôle non strict a terminé avec succès et a exposé les deux sources manquantes ainsi que la fraîcheur dépassée. Le contrôle strict après collecte n'a pas été lancé.
- Cloudflare Pages a publié la prévisualisation de branche : https://c5db01a1.kitn.pages.dev ; le check Cloudflare Pages est réussi. Le check Workers Builds est encore en cours au dernier contrôle.
- La recette visuelle interactive du navigateur (chargement effectif des photos, mobile et RTL) n'a pas été faite ; l'automatisation navigateur n'a pas pu démarrer et aucun achat/crédit n'a été effectué.

**Progression globale : 55 % — inchangée.** La branche reste en revue. Aucun merge, rebase, déploiement de production, collecte générale ni dépense.

## Refonte de l'expérience publique et correction de navigation — 29 novembre 2026

### Travail livré sur la branche d'audit
- Hero d'accueil transformé en visuel pleine largeur autour de Bab Boujloud à Fès, avec photographie dominante, dégradés de contraste, titrage éditorial et CTA.
- Cinq cartes d'espaces enrichies de photographies : chiffres (Atlas), veille (Tour Hassan), recherche, bibliothèque et Academy (Parlement).
- Deux vidéos officielles Visit Morocco intégrées en chargement différé via YouTube Privacy Enhanced Mode : Jardin Majorelle et lever du soleil dans l'Atlas.
- Nouvelle direction visuelle ivoire / vert profond / cuivre, cartes plus immersives, hiérarchie typographique plus affirmée, responsive mobile et états de focus clavier.
- Navigation mobile corrigée : le clic sur le libellé principal navigue directement vers la catégorie ; un bouton distinct contrôle l'ouverture du sous-menu. Cela évite que le premier clic soit absorbé par l'ouverture du menu.

### Validation technique
- Commit de référence : `c1ae808588e817ea36c6a1184a7abe234ac5745f`.
- Run complet [46285115810](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46285115810) : **323 tests Python réussis**, **177 tests frontend réussis**, build Vite réussi, build Astro réussi (6 pages), 0 vulnérabilité connue dans les audits npm racine et Astro.
- Déploiement Cloudflare Pages de la branche : [preview](https://audit-kitn-quality-review-20.kitn.pages.dev/) — succès confirmé sur le commit `c1ae808`.
- La collecte générale a été ignorée volontairement. Le validateur continue d'afficher les avertissements réels : 20 diagnostics pour 22 sources activées, `alalam_ar` et `hcp_social_indicators_2026` manquants, snapshot santé périmé.
- La recette visuelle interactive n'est pas certifiée : le navigateur d'automatisation n'a pas pu démarrer dans cette session. Il reste à contrôler le rendu réel des images, le lecteur vidéo, les viewports mobiles et le RTL arabe.

### État Git et mise en production
PR #22 reste ouverte, en brouillon et non fusionnée. La branche est divergente de `main` : 1 345 commits en avance et 2 en retard ; `mergeable=false`. Aucun merge, rebase, changement de `main` ou déploiement de production n'a été effectué. Le lien ci-dessus est une prévisualisation de branche, pas le site public final.

### Progression globale réévaluée
**56 %** (estimation de projet, pas un taux de tests). Le sous-ensemble « refonte visuelle d'accueil + navigation mobile » est implémenté et validé par CI ; il n'est pas encore clos côté recette visuelle et production.

### Phases encore nécessaires pour terminer KITN
A. **Git / intégration** — revue des 115 fichiers, analyse des 2 commits automatiques manquants, stratégie de réconciliation sans écrasement.
B. **Sources** — collecte réelle des 22 sources, diagnostics frais, résolution contrôlée OpenAlex 429 / MONIA 403 et des deux diagnostics manquants.
C. **Contrat de données** — provenance, versions de schéma, fraîcheur par série, valeurs manquantes, révisions, doublons et parité des miroirs.
D. **Maroc en chiffres** — audit sémantique des 853 indicateurs nationaux et 342 séries régionales : définitions, unités, périodes, comparabilité, graphiques et exports.
E. **Expérience publique** — recette navigateur de l'accueil et des six espaces, médias, navigation, recherche FR/AR, filtres, favoris, liens, mobile et RTL ; optimisation/hébergement des images.
F. **Academy** — couverture et exactitude DGSN, IRAT, Administrateur, cours, QCM, explications, progression et accessibilité.
G. **Qualité transversale** — sécurité XSS/import/liens/stockage, accessibilité clavier/lecteur d'écran, console, réseau et performance.
H. **Contributions / administration** — rôles, modération, journalisation et authentification avant toute fonction sensible.
I. **Production** — clarifier Vite vs prototype Astro, vérifier domaine, preview, SHA servi, sauvegarde et rollback ; fusion/déploiement seulement après autorisation.
J. **Exploitation durable** — alertes, quotas, sauvegarde/restauration, monitoring et maintenance.

Aucune opération protégée n'a été effectuée : pas de fusion, rebase, collecte générale, déploiement de production ou dépense.


## Reprise — refonte des pages internes KITN (29 novembre 2026, session suivante)

### État GitHub vérifié avant intervention
- PR #22 ouverte, en brouillon, non fusionnée ; mergeable=false.
- Tête initiale : 2537cd7390bc1c4b15f06b85917ef2c06064144f.
- 1 346 commits en avance et 2 en retard sur main ; 115 fichiers modifiés.
- Aucun workflow PR ni status check retourné pour cette tête. La preview ne doit donc pas être considérée comme certifiée sur ce SHA.
- Comparaison main...audit/kitn-quality-review-2026-11 : diverged. Aucun merge, rebase, changement de main ou déploiement de production.

### Amélioration de l'expérience des pages internes
Le premier retour utilisateur sur l'accueil a été pris en compte : les pages internes ne doivent plus donner l'impression d'un portail administratif ou d'un document Word.

Modifications enregistrées :
- src/main.js : remplacement du petit visuel latéral par un bandeau éditorial immersif pour chacun des espaces dédiés ; grande photographie, voile de contraste, titre localisé FR/AR, introduction courte, compteur et crédits/licences visibles.
- src/style.css : palette ivoire / vert profond, typographie Manrope et DM Sans, navigation plus légère, bandeaux photo responsives, traitement mobile et respect de prefers-reduced-motion.
- tests/navigation.test.js : tests de présence des bandeaux, de la navigation immédiate au clic et de l'adaptation mobile / réduction des animations.

Commits de cette intervention :
- a7867f9de978c48b603ce9b7a46078f14e7c2319 — bandeaux éditoriaux immersifs dans les pages internes.
- 034bf8c3436223e45a742c9815222b2736f29cd7 — système visuel associé.
- 2192f2a81411ac5db50fa21121bef4c97742ea10 — tests de non-régression.

### Navigation : résultat du contrôle de code
- Le clic sur un élément [data-space-id] met à jour activeSpace, pousse l'URL avec history.pushState, ferme le menu mobile, appelle immédiatement render() et remonte en haut de page.
- Le retour navigateur est géré par popstate.
- Le fichier public/_redirects contient /* /index.html 200, nécessaire au fallback SPA des routes profondes Cloudflare Pages.
- Un test de non-régression vérifie désormais le chemin de clic sans rechargement manuel.
- Limite : cela prouve la présence du comportement dans le code et les tests source, pas encore son fonctionnement réel dans un navigateur sur la preview.

### Validation à faire sur la tête courante
- Après le commit des tests, GitHub ne retourne toujours aucun workflow PR ni status check associé à la tête 2192f2a81411ac5db50fa21121bef4c97742ea10.
- Les nouveaux tests et le build Vite ne sont donc pas déclarés exécutés.
- La preview Cloudflare n'a pas pu être inspectée avec le navigateur web disponible ; la recette visuelle réelle desktop/mobile/RTL et les erreurs console/réseau restent ouvertes.
- L'URL de preview précédemment documentée ne doit pas être présentée comme preuve du déploiement du SHA courant.

### État et garde-fous
- Tête après les trois commits : 2192f2a81411ac5db50fa21121bef4c97742ea10.
- PR #22 : 1 349 commits en avance, 2 en retard, 115 fichiers modifiés ; toujours ouverte, brouillon, non fusionnée et mergeable=false.
- Aucun merge, rebase, déploiement de production, dépense ou collecte générale.
- Progression globale : 56 % — inchangée. Le travail visuel interne est implémenté, mais les validations automatisées et la recette navigateur ne sont pas confirmées ; il ne justifie pas encore un point de progression global supplémentaire.


## Reprise — navigation SPA et couverture CI frontend (29 novembre 2026)

### Défaut de navigation corrigé
L'analyse du gestionnaire de clics dans src/main.js a révélé que les liens portant data-space-id exécutaient le rendu SPA mais ne neutralisaient pas l'action native du lien. Le navigateur pouvait donc déclencher en parallèle un chargement complet, ce qui correspond au symptôme de navigation nécessitant une actualisation ou donnant une impression de réponse retardée.

Correction dans src/main.js :
- interception des clics ordinaires via event.preventDefault();
- navigation SPA immédiate, sans rechargement complet ;
- maintien de pushState, du rendu immédiat et de la fermeture du menu mobile ;
- conservation du comportement natif pour Ctrl/Cmd/Shift/Alt-clic et les clics non principaux.

Le test tests/navigation.test.js vérifie désormais preventDefault et la conservation des clics modifiés.

### CI frontend renforcée
Le workflow .github/workflows/tests.yml exécutait auparavant uniquement la suite Python. Il a été étendu :
- déclenchement PR et push sur src/**, package.json et package-lock.json ;
- job Python inchangé en lecture seule ;
- job frontend indépendant : npm ci, npm run test:frontend et npm run build.

Le filtre push inclut aussi les changements de tests, docs, sources, scripts et configuration du workflow. Les deux jobs s'exécutent sur les changements de l'interface.

### Commits supplémentaires
- 38d4b32e694804e405e687aed7ed866a31eb23eb — correction du comportement de navigation SPA.
- 9efe9ffa96a7ae6bebd96fe0eb8ff1ccf642157d — tests de navigation, interception des clics et clics modifiés.
- 5cb91140be5cd45659e4765c90079062bb45f3ec — exécution du workflow frontend et Python sur le code corrigé.
- 6f9dd5b1237d24e1dd69232d811cef40a634a25e — couverture des changements src/** et dépendances dans le déclenchement push CI.

### Validations confirmées
- GitHub Actions Tests sur le SHA 6f9dd5b : succès, jobs python-tests et frontend-tests.
- Dans le job frontend : npm ci, npm run test:frontend et npm run build terminés avec succès.
- Dans le job Python : python -m unittest discover -s tests -v terminé avec succès.
- Workflow KITN Veille Automatisée sur 38d4b32 : succès. Les étapes de tests Python, contrôles de santé des sources, validations HCP EMO/social, flux RSS Al Alam, snapshots statistiques national/régional, index scientifique, tests frontend, build Vite et build Astro ont toutes terminé avec succès.
- Cloudflare Pages sur 9efe9ff : check terminé avec succès ; déploiement de prévisualisation uniquement.
- Ces validations ne certifient pas encore la recette manuelle dans un vrai navigateur desktop/mobile/RTL sur la tête la plus récente.

### État GitHub et garde-fous
- Tête après la couverture CI : 6f9dd5b1237d24e1dd69232d811cef40a634a25e.
- PR #22 : ouverte, brouillon, non fusionnée ; 1 354 commits en avance, 2 en retard ; 115 fichiers modifiés ; mergeable=false.
- Comparaison main...branche : diverged. Aucun merge, rebase ou déplacement de main.
- Aucun déploiement de production, dépense, abonnement ou écrasement de données.
- Progression globale maintenue à 56 % : les validations CI renforcent la confiance technique, mais la recette navigateur et plusieurs phases métier/données restent ouvertes.

## Revalidation — 29 novembre 2026 (tête `d0b3f8d`)

- PR #22 : ouverte, brouillon, non fusionnée ; tête exacte `d0b3f8d25f24c3f8a2ace571b26664868694ebe3`. Comparaison avec `main` : 1 355 commits en avance, 2 en retard, état `diverged`. Aucun rebase, cherry-pick ou merge effectué.
- **CI sur la tête exacte : validée.** Workflow [Tests #672](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46286685115) : jobs `python-tests` et `frontend-tests` réussis. Le job frontend a exécuté `npm ci`, `npm run test:frontend` et `npm run build`.
- Workflow [KITN Veille Automatisée #824](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46286685051) : réussite. `validate-pull-request` réussi ; `collect-and-update` ignoré conformément à la condition du workflow, donc aucune nouvelle collecte de données n'est revendiquée.
- **Cloudflare Pages preview : réussite confirmée** pour `d0b3f8d`, URL de branche : https://audit-kitn-quality-review-20.kitn.pages.dev ; URL de commit : https://23185a91.kitn.pages.dev.
- **Cloudflare Workers Builds : réussite confirmée**, mais le détail du contrôle pointe explicitement vers le chemin de prévisualisation de la branche `/production/previews/audit-kitn-quality-review-2026-11/`. Ce résultat ne constitue pas un déploiement du Worker en production.
- Aucun déploiement Pages de production, aucune fusion, aucun changement de `main`, aucune collecte manuelle, aucun abonnement ni achat effectué pendant cette session.
- La vérification interactive par navigateur (clic réel, historique, console, réseau, mobile et RTL) n'a pas pu être menée à terme ; elle reste une tâche ouverte. Les tests automatisés de code ne remplacent pas cette recette.
- Le contrôle de navigation du code confirme que les éléments `data-space-id` sont des boutons et que leur gestionnaire appelle `preventDefault()` avant la mise à jour SPA ; les clics modifiés (Ctrl/Cmd/Shift/Alt) sont laissés au comportement natif.
- La feuille de route reste inchangée sur les tâches non prouvées : fiabilité réelle des sources, traçabilité complète, validation de chaque série, recette visuelle et interactive, sécurité/accessibilité, et stratégie de production.

**Reprise prioritaire :** recette navigateur interactive sur la preview ; ensuite revalidation fraîche des 22 sources activées et analyse de la divergence/diff avant toute décision de fusion.

## Refonte UX — 29 novembre 2026

### Corrections appliquées sur la branche d'audit
- Suppression du bloc vidéo tourisme de l'interface partagée : il était placé hors de la condition d'accueil et réapparaissait donc dans les espaces dédiés. Aucun lecteur vidéo n'est désormais injecté dans les espaces KITN.
- Navigation par délégation d'événements sur le document stable, au lieu de rattacher les gestionnaires aux éléments reconstruits à chaque rendu.
- Le rendu de la destination est exécuté avant `history.pushState` : une exception ne doit plus laisser l'URL afficher un espace qui n'a pas été rendu.
- Suppression du filtre `event.button !== 0`, qui pouvait bloquer certains clics synthétiques/clavier/tactiles selon le navigateur ; les clics modifiés Ctrl/Cmd/Shift/Alt restent préservés.
- Ajout d'un message d'erreur visible et d'un log explicite si le rendu d'une navigation échoue.
- Refonte du hero d'accueil : débordement horizontal maîtrisé, pleine largeur, gradient sombre renforcé, typographie et crédits avec contraste accru.
- Suppression des règles CSS vidéo devenues inutiles.

### Décision produit — tourisme
Le tourisme ne sera pas une vidéo répétée dans les rubriques existantes. Il est enregistré comme un futur espace indépendant, à concevoir comme un vrai produit : fiches de destinations, itinéraires et fiches de route, distances/durées sourcées, cartes, saisons, transports, budget indicatif, patrimoine, activités, accessibilité et liens officiels. Aucune donnée touristique ni itinéraire n'est inventé dans cette reprise.

### Validation encore nécessaire
- La recette navigateur interactive n'a pas pu être exécutée dans cette session ; l'automatisation navigateur n'a pas démarré. Les tests CI et la preview devront être contrôlés sur le nouveau commit.
- Vérifier en particulier le clic réel sur « Maroc en chiffres » depuis l'accueil et les autres espaces, le retour/avance navigateur, les clics clavier/mobile, les erreurs console et le comportement FR/AR.
- Confirmer visuellement l'absence de gouttière à gauche sur desktop et mobile, et la lisibilité du hero sur les différentes tailles d'écran.

### Résultats de validation après corrections — commit `2c574f1`
- Workflow [Tests #678](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46288076341) terminé avec succès : `python-tests` et `frontend-tests` verts ; les 180 tests frontend ont réussi et le build Vite a été exécuté avec succès.
- Cloudflare Pages confirme une preview réussie : https://b081449a.kitn.pages.dev ; preview de branche : https://audit-kitn-quality-review-20.kitn.pages.dev.
- Le premier passage des nouveaux tests avait révélé une ancienne assertion mobile qui recherchait l'ancien gestionnaire direct. L'assertion a été adaptée au gestionnaire délégué ; le passage suivant est entièrement vert.
- La recette interactive réelle dans un navigateur reste non exécutée : l'automatisation n'a pas démarré. Ne pas présenter les tests unitaires comme une preuve de clic réel ou de lisibilité visuelle.
- Le contrôle de production Cloudflare n'a pas été déclenché manuellement. Le commit courant est validé par Pages preview et CI, pas par une recette de production.

**Progression globale inchangée : 57 %.** Les corrections améliorent la qualité et éliminent des défauts identifiés, mais la validation navigateur réelle et la suite des chantiers KITN restent à faire.


## Correctif navigation en-tête et hero — 29 novembre 2026

- Les liens de premier niveau de l'en-tête sont désormais interceptés par le routeur SPA délégué : rendu de la destination, puis mise à jour de l'URL via `pushState`. Les clics modifiés (Ctrl/Cmd/Shift/Alt) conservent le comportement natif.
- En cas d'exception pendant le rendu d'une destination, KITN restaure l'espace précédent avant d'afficher l'alerte ; les alertes précédentes sont nettoyées au prochain essai.
- Le CTA secondaire du hero est normalisé visuellement (suppression du style natif gris du bouton HTML).
- Le hero force une image plein cadre et neutralise les couches décoratives susceptibles de créer une marge/gouttière visuelle.
- Tests CI du commit `580e049` : tests frontend et Python réussis. Le build de prévisualisation Cloudflare est encore en cours au moment de cette note.
- La vérification interactive réelle dans un navigateur reste à effectuer ; les changements CSS et le comportement de navigation ne sont donc pas déclarés visuellement confirmés.
- Aucun merge, aucune modification de `main`, aucun déploiement de production.


## Isolation des erreurs de rendu et contraste du hero — 29 novembre 2026

- Ajout de `renderSectionSafely` autour des couvertures et principaux modules des espaces (statistiques, bibliothèque, veille, recherche globale, Academy) : une exception dans un module ne doit plus faire échouer toute la navigation.
- Les erreurs de rendu des résultats et de la fenêtre modale sont isolées afin de préserver le reste de la page.
- Le message d'erreur global de navigation conserve une formulation utilisateur simple, mais expose désormais dans le DOM un nom et un message d'erreur limités pour faciliter le diagnostic (sans afficher la pile technique au public).
- Ajout d'un voile sombre indépendant sur toute l'image du hero pour maintenir le contraste même si la photo contient une zone très claire à gauche.
- Ajout de tests de non-régression pour les frontières d'erreur, les diagnostics et le contraste du hero.
- CI sur le commit `d30966c` : tests frontend, tests Python et build Vite réussis.
- La vérification visuelle interactive reste non confirmée : l'outil de navigateur automatisé n'a pas démarré. Aucun coût ou rechargement de crédit n'a été engagé.
- La prévisualisation Cloudflare doit être confirmée sur ce dernier commit avant de demander une validation visuelle utilisateur.
- Aucun merge, aucune modification de `main`, aucun déploiement de production.


### Confirmation finale des contrôles — 29 novembre 2026

- Commit contrôlé : `dc503e85eddd74a43da2dbfcb70d990028d869e3`.
- Tests frontend : succès.
- Tests Python : succès.
- Build Vite : succès.
- Validation PR automatisée : succès, y compris contrôles HCP, flux RSS Al Alam, instantanés statistiques nationaux et régionaux, index scientifique, build racine Vite et vérification des assets Astro Worker.
- Cloudflare Pages preview : succès. URL de commit : https://de5d8fbc.kitn.pages.dev ; URL de branche : https://audit-kitn-quality-review-20.kitn.pages.dev.
- L'automatisation de navigateur interactive n'a pas pu démarrer dans l'environnement courant ; le test réel des clics et l'observation de l'exception runtime restent non confirmés. Aucun achat ou rechargement n'a été effectué.
- Le build Pages est une prévisualisation de branche ; aucune fusion ni publication de production n'a été lancée.


---

## Mise à jour de continuité — 29 novembre 2026

**Tête de branche au moment de cette note :** `5486121313d8c6f3220866a2b785941d5d25c04a` (les contrôles CI de ce commit sont en cours au moment de la rédaction).  
**PR #22 :** ouverte, en brouillon, non fusionnée. **116 fichiers modifiés** selon les métadonnées GitHub.  
**Comparaison GitHub avec `main` :** 1 409 commits en avance et 2 en retard ; état divergent. Le diff est volumineux et la revue de la branche reste un préalable à toute fusion.  
**Production :** inchangée.  
**Avancement global de référence : 57 %** — aucun gain de pourcentage n'est accordé pour les seuls tests/diagnostics.

### Validation de la tête précédente

Sur `000f65bf2a7529753bcaac95800161b10011248d` :
- Tests Python : réussis.
- Tests frontend : réussis.
- Validation PR automatisée : réussie.
- Cloudflare Pages Preview : déploiement réussi, URL `https://c84d039d.kitn.pages.dev`.
- Cloudflare Workers Build : réussi.
- Le job `collect-and-update` a été ignoré (déclenchement PR/push non éligible) ; aucune collecte fraîche ne doit être déduite de ce résultat.

### Constat de rendu sur la preview précédente

Extraction des pages publiques sur la preview `c84d039d` :
- Accueil, Veille, Études & recherche, Bibliothèque et Academy ont présenté des compteurs nuls et/ou des messages d'erreur asynchrones.
- Maroc en chiffres a affiché un état « Chargement… » sans indicateurs visibles au moment de l'extraction.
- Ces constats montrent que la réussite du build et du déploiement ne suffit pas à certifier le bon fonctionnement du site.

Contrôle des fichiers de données sur la branche :
- Index documentaire : 269 notices, généré le 28 novembre 2026 à 16:19:02 UTC.
- Après application de la règle de dates futures déjà présente dans le code, 245 notices restent visibles théoriquement ; répartition : 158 science, 37 bibliothèque, 21 Academy, 21 chiffres, 8 veille. Les 24 notices signalées avec anomalie/date future et les 8 autres dates calendaires futures sont exclues du total visible ; certains éléments peuvent cumuler les deux critères.
- Rapport de santé : 20 lignes pour 22 sources actives dans le registre ; rapport daté du 28 novembre 2026 à 16:19:02 UTC. Deux sources actives sans ligne de santé doivent rester explicitement « non vérifiées ».
- Séries régionales : le fichier contient 342 séries.
- Le fichier national `data/statistics.json` dépasse la limite de lecture du connecteur GitHub utilisé ici ; son contenu complet n'a pas été relu par ce moyen.

### Diagnostic supplémentaire ajouté

- Le rendu asynchrone `renderSafelyAfterAsync` expose maintenant dans l'alerte le nom/type d'erreur, le message, la phase de rendu et le contexte du chargement, comme le mécanisme de navigation.
- Test frontend ajouté pour vérifier la présence de ce diagnostic.
- Commits : `98ed5391572888c50c1536d29e0e672be0988eb1` et `5486121313d8c6f3220866a2b785941d5d25c04a`.
- Les contrôles Python, frontend et Pages pour `5486121` étaient encore en cours lors de cette mise à jour ; ne pas les déclarer verts avant confirmation.
- Le test navigateur interactif n'a pas démarré : le service de navigateur externe a refusé l'exécution pour solde insuffisant. Aucun paiement ni recharge n'a été effectué ou autorisé.

### Priorités immédiates de reprise

1. Récupérer le résultat des trois contrôles sur `5486121` et le nouvel URL Pages Preview.
2. Sur cette nouvelle preview, lire le diagnostic visible de l'erreur asynchrone et identifier l'exception réelle ; ne pas faire de correction spéculative.
3. Contrôler le chargement des ressources JSON et le rendu des 245 notices théoriquement visibles, des 342 séries régionales et des indicateurs nationaux.
4. Refaire les tests navigateur interactifs dès qu'un moyen disponible et autorisé le permet, sans achat automatique.
5. Corriger les écarts de données de santé (22 sources activées vs 20 lignes), puis auditer les dates futures et les contenus exclus.
6. Continuer les phases A à J ci-dessus ; conserver le verrouillage de merge et production.



## Contrôle complémentaire — 29 novembre 2026

Contrôle distant en lecture seule de la branche et du dépôt effectué le 29 novembre 2026.

- Registre : 64 sources configurées, 22 activées, 42 désactivées.
- Rapport `data/sources-health.json` : horodatage `2026-11-28T16:19:02Z`, 20 lignes et `active_sources=20`.
- Écart confirmé entre registre et rapport : `alalam_ar` et `hcp_social_indicators_2026` sont activées mais absentes du rapport. Leur état doit rester « non vérifié » ; leur absence ne prouve ni une panne ni un succès.
- Aucun identifiant de source en double n'a été détecté dans le registre ou le rapport. Aucun identifiant inattendu n'a été détecté dans le rapport.
- `scripts/validate_sources_health.py` compare déjà le rapport au registre, détecte les sources manquantes et fait échouer le mode `--strict` si la couverture est incomplète ou si le rapport est périmé. Le pipeline écrit une ligne de santé pour chaque source activée après traitement, y compris en cas d'exception de collecte.
- Les fichiers générés présents sur la branche ne sont donc pas une preuve de couverture actuelle : une nouvelle collecte complète et un rapport récent restent nécessaires.
- Comparaison GitHub `main...audit/kitn-quality-review-2026-11` : branche en avance de 1 412 commits et en retard de 2 ; comparaison retournant 116 fichiers modifiés. Ces nombres remplacent les chiffres historiques de 714 commits / 81 fichiers cités dans les notes précédentes.
- Les deux commits manquants de `main` examinés (`2a134a8` et `f655503`) sont des snapshots automatiques de données touchant chacun cinq fichiers générés : index documentaire, rapport de santé, statistiques et miroirs publics. Ne pas les importer isolément.
- Les revues et fils de discussion de la PR #22 sont vides au moment de ce contrôle.
- Le commit `52caf3b` observé dans le dépôt est un commit de collecte automatique du 29 novembre à 16:23 UTC, limité aux cinq fichiers de données générées ; aucun workflow PR ni status check n'y est associé. Il ne valide donc pas la tête de la branche d'audit.

**Actions immédiates :** obtenir le SHA exact de la tête de la branche, exécuter les contrôles sur ce SHA, lancer une collecte cohérente sur la branche isolée, vérifier les 22 lignes de santé et les 22 diagnostics, puis analyser les éventuels rejets avant toute publication de preview. Ne pas toucher à `main` ni à la production.


## Audit approfondi des jeux de données — 29 novembre 2026

Contrôle statique des instantanés de données de la branche (sans appel aux fournisseurs et sans modification des données publiées).

### Statistiques nationales
- `data/statistics.json` : 853 indicateurs déclarés et 853 objets réels ; aucun identifiant dupliqué ; aucune série sans historique ; aucune observation non numérique/non finie ; aucune période dupliquée ; aucune métadonnée de base manquante.
- Répartition observée : 828 séries Banque Al-Maghrib CKAN, 9 MEF, 8 HCP social, 6 Banque mondiale, 2 BAM autres. Répartition par pôle : 842 économie/finances publiques et 11 société/développement humain. Cette concentration doit être évaluée côté produit (équilibre éditorial), pas traitée comme une erreur d'intégrité.
- Les libellés identiques existent pour plusieurs séries BAM ; leur identité doit rester fondée sur le code/source/secteur et non sur le libellé seul.

### Statistiques régionales
- `data/regional-statistics.json` : 342 séries déclarées et 342 objets réels ; aucune clé dupliquée ; aucun historique vide ; aucune période dupliquée ; aucune observation non numérique/non finie.
- 24 séries HCP du marché du travail sont entièrement `null` pour les périodes conservées, principalement pour les zones Dakhla-Oued Ed-Dahab et Laâyoune-Sakia El Hamra. Les observations portent explicitement `quality_flag=not_available` ; elles ne doivent pas être converties en zéro ni présentées comme des valeurs mesurées. Le validateur régional autorise ces valeurs nulles uniquement avec un indicateur de qualité explicite.
- 79 observations régionales nulles au total ; ce sont des valeurs manquantes signalées, pas des zéros.

### Index documentaire
- `data/index/search-index.json` : 269 notices déclarées et 269 réelles ; aucun identifiant dupliqué ; aucun titre vide ; aucun espace cible manquant.
- 24 notices sont signalées comme dates futures/anormales et doivent rester soumises à vérification ; ne pas les supprimer sans vérifier les métadonnées originales.
- Trois notices manuelles n'ont pas de `url_publication` : `kitn_manual_biblio_securite`, `kitn_manual_chiffres_macro` et `kitn_manual_veille_gouvernance`. Leur provenance éditoriale doit être explicitée dans la fiche ou dans un champ de référence documentaire ; ne pas inventer d'URL.

### Miroirs publics
- Les SHA des instantanés nationaux, régionaux et documentaires consultés correspondent entre `data/` et `public/data/` ; les miroirs examinés sont donc identiques au niveau du blob Git.
- Les instantanés de statistiques et de statistiques régionales sont datés du 27 novembre 2026 à 20:01:29 UTC ; l'index documentaire est daté du 28 novembre 2026 à 16:19:02 UTC. La cohérence structurelle ne remplace pas une vérification de fraîcheur des sources.

**Conclusion :** aucun défaut d'intégrité structurelle majeur n'a été confirmé dans ces trois instantanés. Les points de travail prioritaires sont la fraîcheur réelle, l'équilibre éditorial des 853 indicateurs, la transparence des 24 séries régionales indisponibles, les 3 notices manuelles sans URL et la vérification des 24 dates documentaires signalées.


## Contrôle PR et cohérence Git — 29 novembre 2026

- PR #22 est toujours ouverte et en brouillon ; aucun merge n'a été effectué.
- La tête PR observée est `768adb791f9936c2c8d54fbc329298b75db494f2` et la base `main` observée est `f655503020fe841f7dc91ee4d77f81c5fb80b56f`.
- GitHub renvoie `mergeable=false` pour la PR. Ce résultat doit être traité comme un blocage de fusion à investiguer ; ne pas supposer que la PR est fusionnable et ne pas lancer de rebase automatique sans identifier les chemins conflictuels.
- La comparaison de branches indique 1 414 commits en avance, 2 en retard et 116 fichiers modifiés. La PR indique environ 283 097 ajouts et 226 934 suppressions : le diff est très volumineux et doit être revu par catégories, en particulier les données générées et les miroirs.
- Aucun status check ni workflow n'est attaché aux commits documentaires `3dd7959` et `768adb7` ; les contrôles automatisés de ces têtes restent non confirmés.
- L'audit statique des instantanés confirme 853/853 indicateurs nationaux, 342/342 séries régionales et 269/269 notices documentaires, sans identifiants dupliqués ni incohérence structurelle détectée dans ces ensembles.
- Les 24 séries régionales entièrement nulles sont explicitement marquées `not_available` par HCP et doivent rester des indisponibilités explicites, jamais être converties en zéro. Les 24 notices à dates futures/anormales restent en quarantaine de validation. Trois notices manuelles sans URL doivent recevoir une référence documentaire réelle ou une explication de provenance, sans URL inventée.
- La répartition nationale est très concentrée : 828 des 853 indicateurs du snapshot proviennent de BAM CKAN. Ce constat appelle une revue de diversité, de lisibilité et de hiérarchisation de l'interface ; il ne prouve pas à lui seul une anomalie des données.

**Suite de stabilisation :** examiner les chemins conflictuels probables liés aux snapshots générés, établir une stratégie de synchronisation cohérente de `main` et de la branche, réduire le diff si possible, puis relancer les workflows sur le SHA exact avant de demander une revue de fusion. Aucun rebase, merge ou déploiement n'a été lancé pendant ce contrôle.


## Correction du moteur de périodes statistiques — 29 novembre 2026

- Défaut confirmé par lecture croisée : `pipeline/run_pipeline.py` reconnaît les périodes semestrielles `YYYY-S1` / `YYYY-S2` dans le tri chronologique, tandis que `src/statistics.js` ne les interprétait pas dans `parseStatisticsPeriod`. Les filtres temporels et le tri frontend pouvaient donc traiter ces périodes comme des libellés non datés.
- Correction enregistrée dans `src/statistics.js` : prise en charge de `YYYY-S1`, `YYYY-S2`, `S1/YYYY` et `S2-YYYY` (janvier et juillet comme débuts de semestre).
- Tests de non-régression ajoutés dans `tests/statistics.test.js` pour les deux semestres et les formes alternatives.
- Commit source : `184022607e12d71737f2da06441372016121f0c2` ; commit tests / tête PR : `d3e437161526b238938f2907ad39447c693f2af1`.
- Les deux fichiers ont été relus sur la branche et le commit `d3e4371` est la tête de PR #22 au contrôle. Aucun status check ni résultat de workflow n'était encore visible pour ce SHA ; les tests restent donc à exécuter/confirmer dans GitHub Actions avant de considérer la correction validée.


## Protection des ancres calendaires invalides — 29 novembre 2026

- Défaut reproduit par lecture du code : un ancrage explicite invalide tel que `2026-02-31T04:00:00Z` renvoyait `null` depuis `anchorAsDate`, puis les libellés relatifs « Aujourd'hui » / « Hier » tentaient d'utiliser cette valeur comme objet Date.
- Correction : les périodes relatives refusent maintenant une ancre calendaire explicite invalide au lieu de provoquer une exception.
- Correction complémentaire : le filtre historique utilise une ancre de repli valide si la date explicite est invalide, évitant `new Date(null)` et une coupure artificielle au 1er janvier 1970.
- Tests ajoutés pour les ancres calendaires invalides en février et les mois hors plage.
- Commits : `12abbef1f246e5bcf0a885c16d31c8a4b421c18f` (source) et `7cb2b934da163cc89d2f5720d2faee93d322c5a3` (tests).
- Validation : les fichiers ont été enregistrés sur la branche. L'exécution locale et GitHub Actions n'ont pas pu être confirmées pendant cette session ; ne pas considérer les tests comme verts avant leur exécution.


## Reprise CI et fraîcheur des sources — 29 novembre 2026, 18:36 UTC

### État Git vérifié
- Tête observée avant correctif : `9d7403f6be6eac8db59a1513c3fc578cff51fb15`; dernier correctif de test enregistré ensuite : `b0bea86795008ed062594ad85ffb4320a820a687`.
- PR #22 toujours ouverte et en brouillon. La comparaison `main...PR` indique 1 421 commits en avance et 0 en retard ; la tête `main` est `f655503020fe841f7dc91ee4d77f81c5fb80b56f`. GitHub indique toutefois `mergeable=false` / `mergeable_state=dirty` : ce signal reste un blocage distinct du simple compte ahead/behind.
- Aucun merge, rebase, modification de `main` ni déploiement de production effectué.

### Résultats CI de la tête 9d7403f
- Workflow Tests : Python réussi ; frontend échoué avec 191 tests réussis et 1 échec sur 192.
- Échec exact : le test « navigation failures expose actionable error name, message and render stage » attendait exactement deux affectations de diagnostic ; le code en contient trois après ajout d'un troisième chemin de gestion d'erreur de navigation.
- Workflow KITN Veille Automatisée : les tests Python, le contrôle de couverture non strict, les validations live HCP régional / HCP social 2026 / RSS Al Alam, les validateurs statistiques nationaux/régionaux et l'index documentaire ont réussi. L'étape « Verify root Vite build » s'est arrêtée sur le même test frontend en échec ; le build Vite n'a donc pas été exécuté. Le job `collect-and-update` a été ignoré sur cet événement push de branche d'audit.
- `npm audit` a rapporté zéro vulnérabilité connue dans cette exécution.

### Correctif enregistré
- Le test de diagnostic navigation a été rendu moins fragile : il vérifie désormais au moins deux chemins de diagnostic au lieu d'exiger exactement deux occurrences.
- Fichier : `tests/navigation.test.js`.
- Commit : `b0bea86795008ed062594ad85ffb4320a820a687`.
- Le fichier a été relu sur GitHub après écriture. À l'heure de cette note, aucun nouveau workflow ni status check n'était encore associé à ce SHA ; la correction est enregistrée mais sa validation CI reste en attente.

### Fraîcheur effective du rapport des sources
- Lecture directe de `data/sources.json` et `data/sources-health.json` sur la branche : 64 sources configurées, 22 activées, 20 lignes de santé.
- Les sources activées sans ligne de santé restent `alalam_ar` et `hcp_social_indicators_2026`.
- Le rapport embarqué porte `updated_at=2026-11-28T16:19:02Z`, donc il n'est pas un rapport de collecte frais au 29 novembre 18:36 UTC.
- Les validations live des deux endpoints ont réussi dans le workflow, mais elles ne créent pas à elles seules les lignes manquantes du snapshot de santé. Ne pas présenter ces deux sources comme intégrées au dernier rapport de collecte tant qu'une collecte complète n'a pas généré et publié le rapport correspondant.
- La collecte n'a pas été lancée sur la branche d'audit ; aucun résultat de collecte fraîche n'est revendiqué.

**Prochaines actions :** confirmer l'exécution CI du commit `b0bea867` ; si le workflow ne se déclenche pas, relancer un workflow de tests sur la tête exacte ; ensuite obtenir une collecte contrôlée sur l'environnement prévu, vérifier les 22 diagnostics individuels et la date du rapport, puis traiter séparément le blocage de fusion de la PR. La production reste inchangée.


## Résultats finaux des workflows sur e557154 — 29 novembre 2026, 18:39 UTC

### CI
- Workflow `Tests` (#740, run `46296370765`) : succès. Les jobs `python-tests` et `frontend-tests` ont réussi ; le frontend a exécuté les tests de régression puis le build Vite.
- Workflow `KITN Veille Automatisée` (run `46296370707`) : job `validate-pull-request` réussi. Les tests Python, validateurs live, contrôles de données, build Vite et build Astro Worker ont tous réussi.
- Le job `collect-and-update` a été ignoré car l'événement était un push sur la branche d'audit. Aucun rafraîchissement des données ni commit automatique de collecte n'a eu lieu.
- Les audits npm des deux applications (racine et `web/`) rapportent chacun zéro vulnérabilité connue à l'instant de l'exécution.

### Résultats de validation live et inventaires
- HCP régional : 234 séries, 13 géographies, périodes T1/2026 à T3/2026, aucune alerte du validateur ; exécution en lecture seule, sans modification des données du dépôt.
- HCP social : 8 séries/indicateurs reconnus, aucune alerte du validateur ; exécution en lecture seule.
- Flux RSS Al Alam : 20 entrées récupérées, 12 conservées après filtre, 8 jugées pertinentes ; endpoint joignable.
- Index documentaire : 269 notices ; 24 dates futures explicitement signalées ; miroir public identique octet pour octet.
- Statistiques nationales : 853 indicateurs déclarés et 853 objets réels.
- Statistiques régionales : le validateur structurel et le miroir public ont réussi.

### Avertissement important — rapport embarqué de santé des sources
- Le contrôle de production de la branche (sans `--strict`) a explicitement signalé : 22 sources activées, 20 lignes de santé ; sources absentes `alalam_ar` et `hcp_social_indicators_2026`.
- Le rapport embarqué date de `2026-11-28T16:19:02Z`, soit 26,32 heures au moment du contrôle (seuil 24 h). Les 20 diagnostics individuels étaient également périmés.
- Le workflow PR reste vert parce que ce contrôle est volontairement non strict : il émet des avertissements sans bloquer les tests et builds. Le mode `--strict` du job de collecte est le vrai verrou de publication et échouerait sur cet instantané incomplet/périmé.
- Les validateurs live réussis démontrent que les endpoints HCP social et Al Alam étaient joignables pendant ce run ; ils ne remplacent pas une collecte pipeline complète et ne complètent pas rétroactivement le fichier `sources-health.json`.

**Conclusion :** le code et les deux builds sont validés sur `e557154`, mais l'état de fraîcheur des données embarquées n'est pas validé. La prochaine étape data doit être une exécution contrôlée du job de collecte dans un contexte autorisé, puis la vérification du gate `--strict` et des 22 diagnostics. Ne pas contourner ce gate, ne pas éditer artificiellement les timestamps et ne pas annoncer une collecte réussie avant vérification du snapshot produit.

## Correctif complémentaire — validateur de santé des sources (29 novembre 2026)

- L'audit du validateur a révélé qu'une valeur JSON malformée de type tableau ou objet dans le champ `status` pouvait provoquer une `TypeError` Python pendant l'appartenance à un ensemble, au lieu d'être signalée comme diagnostic invalide.
- Le contrôle vérifie désormais d'abord que `status` est une chaîne, puis qu'il appartient à `ok`, `warning` ou `error`.
- Test de non-régression ajouté pour les valeurs `[]`, `{}`, `["ok"]` et `{"status":"ok"}`. Le test vérifie l'absence de crash et le rejet du diagnostic.
- Commits : `3d3878f11a123ebcd40a5fafcb879f1613cf4fcb` (correctif) et `386ef43fc39635e2196a3944e55c5a6b778a2ceb` (test).
- Les deux fichiers ont été relus sur la branche après écriture. La CI doit encore confirmer le commit de test ; aucun résultat vert n'est revendiqué à ce stade.
- Aucun changement de `main`, aucun rebase, aucun merge et aucun déploiement de production.

## Contrôle de divergence avec main — 29 novembre 2026

Comparaison relue après les correctifs du validateur :

- La branche d'audit est à 1 458 commits devant et 2 commits derrière `main`. Le merge-base reste `f655503020fe841f7dc91ee4d77f81c5fb80b56f`.
- Les deux commits absents de la branche sont des rafraîchissements de données (0dbf9ab et 52caf3b) touchant `data/index/search-index.json`, `data/sources-health.json`, `data/statistics.json` et leurs miroirs publics.
- Le fichier `data/sources.json` de `main` contient 62 sources dont 20 activées ; la branche d'audit en contient 64 dont 22 activées.
- Les deux identifiants encore activés dans la branche d'audit mais absents de la configuration `main` sont `alalam_ar` et `hcp_social_indicators_2026`. Le rapport de santé de la branche date du 28 novembre à 16:19:02Z et annonce 20 sources actives : il ne couvre donc pas ces deux sources activées dans sa propre configuration.
- Le rapport `main` daté du 29 novembre à 16:17:56Z annonce 20 sources actives, cohérent avec le nombre de sources activées dans la configuration `main`. Cela indique que le décalage de couverture des deux sources est lié à la divergence de configuration entre les branches ; ce n'est pas une preuve que leurs collectes ont réussi.
- Les deux entrées ne doivent pas être réactivées ou supprimées dans la branche d'audit par simple synchronisation automatique. Il faut d'abord confirmer l'intention produit et vérifier si leurs collecteurs, leurs données publiées et les filtres de veille/statistiques dépendent encore de ces identifiants.
- Le contenu des snapshots statistiques et santé est volumineux ; la lecture via l'API de contenu a renvoyé un extrait tronqué pour certains fichiers. Aucune validation JSON complète de ces snapshots n'est revendiquée dans cette inspection.
- Aucune fusion, aucun rebase, aucun déplacement forcé de référence et aucune publication n'ont été réalisés.

### Action recommandée avant résolution de la PR #22

1. Comparer précisément les changements de configuration des deux sources entre les branches.
2. Déterminer si elles ont été désactivées volontairement sur `main` ou retirées dans le cadre d'un changement de stratégie de collecte.
3. Réconcilier les quatre snapshots générés et leurs miroirs publics à partir d'une collecte complète exécutée sur une branche d'intégration propre.
4. Relancer la suite Python, les tests frontend et les builds Vite/Astro sur le résultat réconcilié.
5. Recalculer la mergeabilité de la PR après intégration contrôlée des deux commits de données.

### Vérification complémentaire du dispatch et de la génération des diagnostics — 29 novembre 2026

- Relecture du registre `data/sources.json` : les 22 sources activées couvrent bien les 13 types de collecteurs déclarés dans `tests/test_enabled_source_dispatch.py`. Le dispatch explicite associe notamment `alalam_ar` à `collect_rss_atom` et `hcp_social_indicators_2026` à `collect_hcp_social_indicators`.
- Relecture de `pipeline/collectors.py` : les deux types disposent bien d'un chemin de collecte dans `collect_from_source`.
- Relecture de `pipeline/run_pipeline.py` : chaque source active traitée reçoit une ligne `health_records` après le bloc de collecte, y compris lorsqu'une exception est interceptée (statut `error`). Le rapport incomplet ne s'explique donc pas par une absence de dispatch connue dans le code : le snapshot de santé est ancien et ne doit pas être interprété comme le résultat de la configuration actuelle.
- Les tests de dispatch sont présents et contrôlent les deux niveaux (types déclarés et appel effectif du collecteur sans réseau). Leur présence ne vaut pas exécution : aucun workflow ni status check n'est attaché au SHA `c62193457488a8d356dd06084470de9d59c838c9` lors de cette vérification.
- Conséquence opérationnelle : la résolution sûre reste une exécution réelle de `pipeline.run_pipeline` sur la branche d'intégration, puis validation du nouveau rapport avec `scripts/validate_sources_health.py --strict`. Ne pas fabriquer de lignes de santé ni modifier les compteurs à la main.
- Aucun changement du registre des sources, aucun snapshot généré modifié, aucune fusion/rebase et aucun déploiement.

### Correction validée par CI — validation des statuts de santé (29 novembre 2026)

- La CI a révélé un défaut dans le contrat du validateur : les statuts JSON non textuels (listes/objets) étaient bien diagnostiqués, mais `coverage_complete` pouvait rester à `true`.
- Correctif : séparation entre les statuts absents (diagnostic incomplet, mais couverture des identifiants distincte) et les statuts explicitement présents mais mal formés (couverture invalide). Cela préserve le contrat historique du test de couverture 1:1 tout en rejetant les valeurs non textuelles et les statuts inconnus.
- La première tentative de correction a été rejetée par le test de couverture 1:1 ; le correctif a été affiné à partir du journal CI, sans masquer ni supprimer le test existant.
- Validation du commit final `bffb90e89da9650bf54ea77d0ae96c164f854d9c` : workflow GitHub Actions **Tests réussi**.
  - Python : **324 tests exécutés, tous réussis**.
  - Frontend : **200 tests réussis**.
  - Build Vite : **réussi** (17 modules transformés).
- Le workflow séparé `KITN Veille Automatisée` sur les commits précédents avait échoué car il réexécutait la suite Python contenant le défaut désormais corrigé. Le workflow `Tests` du commit final est vert ; cela ne certifie pas encore une collecte réelle des 22 sources ni les contrôles live HCP/Al Alam de l'autre workflow.
- Aucun snapshot de données modifié ; aucune fusion, aucun rebase et aucun déploiement de production.

### Validation intégrée complète de la PR — 29 novembre 2026

- Sur le commit documentaire `389e51e0450c62ebb6e1f651689d851c5e409c76`, le workflow **KITN Veille Automatisée** a également terminé avec succès (run `46306727155`).
- Contrôles réussis dans le job `validate-pull-request` : tests Python, contrôle statique de couverture des sources, validation live du PDF HCP EMO régional, validation live du PDF HCP social 2026, validation live du flux RSS Al Alam, intégrité du snapshot statistique national et de son miroir public, intégrité du snapshot régional et de son miroir, intégrité de l'index scientifique et de son miroir, build Vite et build des assets Astro Worker.
- Le job `collect-and-update` a été ignoré conformément à sa condition d'exécution : une poussée sur la branche d'audit ne doit pas lancer une collecte avec droits d'écriture. Ce résultat ne certifie donc pas la génération d'un nouveau rapport de santé pour les 22 sources.
- Les validations live HCP et RSS réussies prouvent que les contrôles ponctuels de ces trois ressources ont fonctionné pendant ce run ; elles ne remplacent pas une collecte complète de toutes les sources.
- Aucune donnée générée n'a été publiée et aucune action de production n'a été déclenchée.

## Renforcement du contrat des statuts de santé — 29 novembre 2026

- Le test de non-régression distingue désormais explicitement deux situations : statut absent et statut présent mais inconnu.
- Un statut absent peut conserver la couverture 1:1 des identifiants pour compatibilité, mais le diagnostic reste incomplet ; un statut inconnu fourni explicitement invalide également la couverture.
- Cette distinction protège le validateur contre les faux positifs sans modifier le contrat historique des lignes anciennes sans champ `status`.
- Commit de test : `2bd15af211d82d8c097bbe46722c93c21280aa7a`.
- Workflow Tests sur cette tête : **succès** — 324 tests Python, 200 tests frontend et build Vite réussis.
- La validation intégrée du commit précédent `b368fe9` reste verte. Le job de collecte avec droits d'écriture a été ignoré sur la branche d'audit, comme prévu ; aucun rapport de santé frais des 22 sources n'est donc revendiqué.
- La PR #22 reste en brouillon et non fusionnable ; aucun changement de `main`, aucune collecte avec écriture, aucun déploiement de production.

## Validation intégrée de la tête d'audit — 29 novembre 2026, 20:34 UTC

La validation complète en lecture seule a réussi sur le commit `cd1a1f2e08104a871a052eb4b44fbe2ba01a10ab`.

- Tests Python : **324 réussis**.
- Tests frontend : **200 réussis**.
- Build Vite : réussi.
- Build Astro / Worker : réussi, **6 pages** construites.
- Audit npm racine : **0 vulnérabilité** (info, faible, modérée, élevée ou critique).
- Audit npm Astro : **0 vulnérabilité**.
- Validation HCP régionale : réussie.
- Validation du PDF HCP « Indicateurs sociaux 2026 » : réussie.
- Validation du flux RSS arabe Al Alam : réussie.
- Données nationales : **853 indicateurs / 80 186 observations**, miroir public identique.
- Données régionales : **342 séries / 930 observations**, miroir public identique.
- Index documentaire : **269 notices**, dont 24 dates futures explicitement signalées pour vérification ; miroir public identique.

### Réserve maintenue sur la fraîcheur des sources

Le contrôle de couverture non strict signale toujours exactement deux sources activées sans ligne de santé dans le snapshot publié : `alalam_ar` et `hcp_social_indicators_2026`. Le snapshot embarqué date du 28 novembre à 16:19 UTC (28,25 heures au moment du contrôle) et ne couvre que 20 des 22 sources activées. Les validateurs live ponctuels des trois ressources concernées ont réussi pendant le workflow, mais ils ne remplacent pas une collecte complète.

Le job `collect-and-update` est volontairement ignoré sur cette branche d'audit : aucune écriture de données générées n'a été effectuée. La collecte complète et la mise à jour du rapport de santé restent donc un point ouvert, à réaliser dans un contexte autorisé.

### Écart avec `main` — décision de ne pas synchroniser automatiquement

La comparaison montre que les deux commits présents sur `main` et absents de la branche d'audit ne modifient que les snapshots générés : index documentaire, rapport de santé et horodatage des statistiques (ainsi que le miroir public de l'index). Le rapport de santé de `main` concerne toujours 20 sources, alors que la branche d'audit en active 22. Le reprendre tel quel créerait un rapport frais mais incomplet pour la configuration de cette branche. Aucun cherry-pick, rebase ou fusion automatique n'a été effectué.

Workflow intégré : [KITN Veille Automatisée — run 46307231635](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46307231635).  
Workflow tests : [Tests — run 46307231672](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46307231672).


## Sécurité des liens externes et couverture CI — 29 novembre 2026

### Liens externes des pages Astro

- Correction de la génération des liens dans `web/src/pages/veille.astro`, `web/src/pages/favoris.astro` et `web/src/pages/fiche.astro`.
- Les URL de publication et les URL PDF sont désormais analysées avant d'être injectées dans les attributs `href` : seuls les protocoles HTTP(S), les hôtes non vides et les URL sans identifiants intégrés sont acceptés.
- Les filtres « PDF » et « vérifié ou PDF » de la page Veille ne comptent plus une URL PDF simplement parce que le champ est renseigné ; l'URL doit passer la même validation.
- Ajout de trois tests de non-régression dans `tests/astro-external-links.test.js`.

### Fiabilité des workflows GitHub Actions

- Le workflow intégré se déclenche désormais aussi sur les modifications `tests/**` et `web/**` de la branche d'audit ; cela garantit que les changements Astro déclenchent bien le build Astro/Worker, et pas seulement les tests Vite.
- Un lancement manuel sur une branche autre que `main` exécute la validation en lecture seule.
- Le job `collect-and-update` n'est autorisé sur `workflow_dispatch` que lorsque la branche ciblée est `main`. Les exécutions programmées et les pushes sur `main` conservent leur comportement. Les pushes de la branche d'audit ne déclenchent jamais ce job d'écriture.
- Les tests de couverture CI vérifient maintenant ces conditions, ainsi que l'absence de déclenchement récursif par les snapshots générés.

### Vérifications sur la tête `fda61be224be8ba98a9dfc646ec34a8460c932e7`

- Workflow Tests : succès — **324 tests Python**, **204 tests frontend**, **0 échec**, build Vite réussi.
- Workflow KITN Veille Automatisée : succès — validation HCP régionale, HCP social 2026, RSS Al Alam, snapshots statistiques nationaux et régionaux, index documentaire, build Vite et build Astro/Worker (**6 pages**).
- Audit npm racine : **0 vulnérabilité**.
- Audit npm Astro : **0 vulnérabilité**.
- Le job `collect-and-update` a été ignoré sur la branche d'audit, conformément à la règle de sécurité ; aucun snapshot de production n'a été modifié.
- Runs : [Tests — 46308768376](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46308768376) · [KITN Veille Automatisée — 46308768397](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46308768397).

### État restant

- Le rapport de santé embarqué n'a pas été régénéré : la réserve des **20 diagnostics sur 22 sources activées** demeure.
- La collecte complète, la réconciliation prudente des deux commits de données manquants sur `main`, et la revue UX finale restent ouvertes.
- PR #22 toujours en brouillon et non fusionnée ; aucune modification de `main`, aucune fusion, aucun déploiement.

## Correctifs de rendu, métadonnées et recette de prévisualisation — 29 novembre 2026, 21:03 UTC

### Défaut runtime corrigé
- La recette read-only de la preview a reproduit un `ReferenceError: DOC_TYPES is not defined` pendant le rendu de l'espace de recrutement.
- La revue statique a montré que trois dictionnaires utilisés par les fonctions de formatage n'étaient pas déclarés : `DOC_TYPES`, `CONFIDENCE_LABELS` et `LANG_LABELS`.
- Les dictionnaires bilingues français/arabe ont été rétablis dans `src/main.js`, avec les types documentaires utilisés par le registre et les données indexées.
- Un test de non-régression vérifie la présence des trois dictionnaires et la couverture des huit types documentaires pris en charge.
- Commits : `dacda7e` (correctif), `60a0819` puis `a6e6365` (test et durcissement de l'assertion).

### Métadonnées d'accueil alignées sur la décision produit
- Les balises description et Open Graph de `index.html` ne présentent plus « KITN Academy » ni la préparation aux concours.
- Elles décrivent désormais les concours et opportunités de recrutement.
- Un test protège le positionnement public contre le retour de l'ancien libellé.
- Commits : `238e377` (métadonnées) et `4d2096f` (test).

### Validation CI et preview du commit `4d2096f`
- Python : **324 tests réussis**.
- Frontend : **206 tests réussis, 0 échec**.
- Build Vite : réussi.
- Build Astro Worker : **6 pages** construites.
- Audit npm racine : **0 vulnérabilité**.
- Audit npm Astro : **0 vulnérabilité**.
- Validation HCP régional : réussie, **234 séries**.
- Validation HCP social 2026 : réussie, **8 indicateurs**, sans avertissement.
- Validation du flux RSS Al Alam : étape réussie.
- Index documentaire contrôlé : **269 notices**, dont **24 dates futures à vérifier**.
- Cloudflare Pages : déploiement de prévisualisation réussi : https://23bdc0db.kitn.pages.dev.
- Recette read-only des routes `/`, `/academy`, `/veille`, `/etudes-recherche`, `/maroc-en-chiffres` et `/bibliotheque` : aucune erreur `DOC_TYPES` ni alerte de rendu détectée dans le contenu extrait. Cette vérification HTTP ne remplace pas une recette interactive par clic.

### Réserves non résolues
- Le rapport `data/sources-health.json` reste daté du **28 novembre 2026 à 16:19:02 UTC**. Au contrôle du 29 novembre à 21:02 UTC, il avait **28,72 heures**.
- Le registre déclare **22 sources activées**, mais le snapshot ne contient que **20 diagnostics**. Les deux lignes manquantes restent `alalam_ar` et `hcp_social_indicators_2026`.
- Les 20 diagnostics existants sont périmés. Le contrôle non strict avertit ; le contrôle strict de publication doit rester bloquant tant qu'une collecte complète n'a pas généré 22 lignes récentes.
- La preview de la rubrique « Concours & opportunités » affiche actuellement **0 annonce classée en correspondance forte**. Le snapshot indexé ne contient encore aucun objet `concours.matching` ; il faut une collecte/qualification réelle avant de publier des annonces, sans inventer de correspondances.
- La recette interactive des clics, du menu mobile et du RTL n'a pas pu être exécutée dans cette session. Les extractions de pages confirment le contenu des routes, pas les interactions réelles.
- Le job `collect-and-update` est resté ignoré sur la branche d'audit. Aucun snapshot généré n'a été modifié, aucune collecte complète n'a été lancée, aucune modification de `main` et aucun déploiement de production n'ont eu lieu.

### Contrôle complémentaire de qualité de l'index documentaire — 29 novembre 2026
- Relecture des 269 notices de `data/index/search-index.json` : **269 identifiants présents et uniques**, 269 titres, 269 types documentaires, 269 espaces et 269 niveaux de confiance.
- **24 dates futures à vérifier** : 14 notices issues de `crossref_maroc`, 5 de l'ancien identifiant `openalex_maroc` et 5 de l'ancien identifiant `hal_maroc`. Elles portent toutes `date_anomalie=true` et `date_statut=date_future_a_verifier` dans le snapshot inspecté. Le moteur les exclut des résultats ordinaires et les conserve dans le filtre dédié aux dates futures ; elles ne sont pas présentées comme validées.
- Les **3 notices sans URL** sont les contributions éditoriales manuelles `kitn_manual_biblio_securite`, `kitn_manual_chiffres_macro` et `kitn_manual_veille_gouvernance`. Elles sont marquées `origine=manuel` et `statut_validation=valide` ; l'absence d'URL est donc cohérente avec le flux de contribution manuelle et non un défaut des collecteurs.
- Les identifiants historiques `openalex_maroc` (5 notices) et `hal_maroc` (14 notices) ne figurent plus dans `sources.json`, mais leurs notices conservent leur `source_nom`. Il s'agit de traces historiques dans l'index ; ne pas les réécrire en masse sans table de migration et vérification de provenance.
- Répartition des 269 notices : `hal_science_morocco` 38, `crossref_maroc` 28, `hcp_maroc` 24, `emploi_public_maroc` 21, `cour_des_comptes_maroc` 20, cinq sources OpenAlex thématiques actives entre 12 et 16 notices chacune, puis les autres sources. Quatre sources activées sans notice documentaire dans cet index sont `alalam_ar`, `hcp_labour_statistics`, `hcp_social_indicators_2026` et `mef_tand_statistics` ; certaines alimentent des flux ou jeux statistiques séparés et cette absence ne prouve pas une panne.
- Aucune donnée de publication n'a été modifiée pendant cet audit : les 24 dates et les identifiants historiques sont maintenus pour examen humain.


### Validation exacte de la tête `919bc4b` — 29 novembre 2026, 21:09 UTC
- Les deux workflows déclenchés par push sur le SHA exact `919bc4bd4c71855bf7b8ce40a99e73ff6ef791d3` sont terminés avec succès :
  - [Tests — run 46310547101](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46310547101) : **324 tests Python réussis**, **206 tests frontend réussis, 0 échec**, build Vite réussi.
  - [KITN Veille Automatisée — run 46310547106](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46310547106) : validation de PR réussie, contrôles HCP EMO/social, Al Alam RSS, statistiques nationales/régionales, index documentaire, builds Vite et Astro (6 pages) réussis.
- Les audits npm racine et Astro de ce run rapportent chacun **0 vulnérabilité**.
- Le job `collect-and-update` a été **ignoré**, conformément à la protection de la branche d'audit : aucun snapshot ni donnée publiée n'a été réécrit par cette validation.
- Nuance importante : les validations non strictes affichent toujours le rapport de santé incomplet et ancien (20 diagnostics pour 22 sources activées ; deux diagnostics manquants : `alalam_ar` et `hcp_social_indicators_2026`, et les 20 diagnostics présents sont périmés). Le contrôle strict de publication continue de rejeter cet état. La réussite CI valide les tests et les contrôles configurés ; elle ne signifie pas que toutes les sources sont actuellement fraîches ou accessibles.
- La récupération via l'API GitHub des runs par SHA confirme ces deux workflows `push`. L'outil de synthèse des runs limité aux événements pull-request ne les affichait pas ; les liens ci-dessus et les jobs sont les preuves directes.
- État Git inchangé au moment du contrôle : PR #22 ouverte, en brouillon, non fusionnée ; comparaison avec `main` : 1 483 commits en avance, 2 en retard, 119 fichiers modifiés. Aucun merge, rebase, déploiement de production ou collecte de données n'a été lancé.


### Audit ciblé du flux Emploi Public / correspondances profil — 29 novembre 2026
- Le snapshot documentaire contient **21 notices** dont `source_id=emploi_public_maroc`. Contrôle direct des 21 objets : **0 ne possède actuellement de bloc `concours`**. Le moteur de la page Academy ne peut donc pas afficher ces notices comme correspondances fortes, même lorsque le titre indique un administrateur de 2e grade / échelle 11.
- La page Astro `web/src/pages/academy.astro` filtre les annonces sur `item.concours.matching.status === "correspondance_forte"` et exclut les dates futures à vérifier. Le résultat « 0 annonce » est donc cohérent avec le snapshot incomplet, mais ne signifie pas qu'aucun concours pertinent n'existe sur le portail officiel.
- Vérification read-only de deux pages officielles référencées par le snapshot :
  - Ministère de l'Agriculture : administrateur 2e grade / échelle 11, 38 postes, spécialités incluant marketing stratégique, date limite 15 décembre 2026 à 16:30, épreuve le 31 janvier 2027.
  - Ministère de la Santé : administrateur 2e grade / échelle 11, 100 postes, spécialité « administrateur », date limite 31 décembre 2026 à 16:30, épreuve le 17 janvier 2027.
- Ces pages contiennent des informations structurées dans leur rendu texte officiel. La première ne présente pas explicitement de diplôme dans le texte consulté ; elle ne doit donc pas être promue automatiquement en correspondance forte sur la seule base du grade et du mot « marketing ». La seconde ne confirme pas non plus une spécialité de gestion/marketing. Le classement doit rester prudent et demander une vérification des arrêtés/PDF.
- Le collecteur `collect_emploi_public` et les tests unitaires couvrent déjà l'extraction des champs, les layouts FR/AR et le PDF officiel. En revanche, la dernière copie publiée de l'index n'a pas ces objets `concours`. La prochaine étape est une validation live read-only du collecteur contre les deux URLs officielles, puis une collecte contrôlée sur une branche dédiée si les champs sont bien extraits. Aucun enregistrement de l'index publié n'a été modifié à la main.
- La validation intégrée du commit `a88da6c` est maintenant terminée : tests Python 324/324, frontend 206/206, Vite et Astro 6 pages réussis ; les deux audits npm sont à 0 vulnérabilité. Le contrôle non strict confirme toujours 22 sources activées, 20 diagnostics, deux sources manquantes (`alalam_ar`, `hcp_social_indicators_2026`) et 20 diagnostics périmés. Le contrôle strict reste volontairement bloquant.
- Le contrôle live Al Alam a détecté 20 entrées RSS, dont 9 pertinentes après filtrage ; validation réussie. Les étapes HCP et statistiques ont également réussi dans le workflow.


### Correctif Emploi Public — libellé officiel « Administration organisatrice » — 29 novembre 2026
- L'audit du collecteur a révélé une lacune dans l'expression de reconnaissance du ministère : elle acceptait « Administration qui recrute » et le libellé arabe « الإدارة المنظمة », mais pas le libellé français « Administration organisatrice ».
- Le collecteur pouvait donc écarter une page officielle lorsque ce libellé était celui rendu dans son texte, car l'administration restait vide et le garde-fou exigeant administration + grade ignorait l'annonce.
- Correctif appliqué dans `pipeline/collectors.py` : ajout de « Administration organisatrice » comme alias officiel, sans relâcher le contrôle du domaine, du protocole HTTPS, du grade ou des pièces PDF.
- Test de non-régression ajouté dans `tests/test_emploi_public_competitions.py` avec une page de détail utilisant exclusivement « Administration organisatrice », un grade d'administrateur échelle 11, 100 postes et une date limite. Le test vérifie l'extraction correcte de l'administration, du grade, du nombre de postes et de l'échéance.
- Validation exacte du commit `0d4935c` :
  - Tests Python : **325 réussis**.
  - Tests frontend : **206 réussis, 0 échec**.
  - Suite de régression recrutement/PDF : **réussie**.
  - Build Vite : réussi.
  - Build Astro : **6 pages**.
  - Audits npm : **0 vulnérabilité**.
  - Validation intégrée : réussie ; le job de collecte a été ignoré comme prévu.
- Ce correctif explique une cause plausible de l'absence des blocs concours dans le snapshot. Il ne prouve pas encore que les 21 notices seront réintégrées : cela nécessite une exécution contrôlée du collecteur contre les pages officielles et la vérification de chaque PDF. Aucun snapshot publié n'a été réécrit.


### Validation live bilingue Emploi Public et diagnostic des PDF — 29 novembre 2026
- Le smoke test strictement read-only a exécuté le collecteur sur le portail officiel sans écrire dans les données du dépôt.
- Résultat live confirmé sur le commit `454be9b` : **21 annonces brutes extraites, 21 annonces traitées**, dont **12 en arabe et 9 en français**. La collecte bilingue et l'extraction des champs de concours fonctionnent sur cet échantillon.
- Classement prudent : **19 hors profil, 2 à vérifier**, aucune correspondance forte certifiée. Les deux dossiers à vérifier sont les annonces d'administrateur 2e grade, échelle 11 :
  - Agriculture, code `C 44904/26`, 38 postes, échéance officielle 15 décembre 2026 à 16:30 ; spécialités incluant marketing stratégique. PDF officiel associé : `https://www.emploi-public.ma/ar/%D8%AA%D8%AD%D9%85%D9%8A%D9%84/%D8%A7%D9%84%D9%85%D8%A8%D8%A7%D8%B1%D9%8A%D8%A7%D8%AA/arrete/a1c6e668-6fb2-470a-818c-6d6b8d5f574d`.
  - Santé, code `C 44901/26`, 100 postes, échéance 31 décembre 2026 ; le champ officiel de spécialité est générique « متصرفين ». PDF officiel associé : `https://www.emploi-public.ma/ar/%D8%AA%D8%AD%D9%85%D9%8A%D9%84/%D8%A7%D9%84%D9%85%D8%A8%D8%A7%D8%B1%D9%8A%D8%A7%D8%AA/arrete/452b86be-aaab-4f8d-aa06-cf054908b8ca`.
- Diagnostic PDF : sur 21 notices, 16 n'ont pas nécessité l'extraction de diplôme ; 5 PDF ciblés ont renvoyé **zéro caractère extractible** avec pypdf. Le code distingue désormais `no_text_extracted` (PDF image/scanné ou sans couche texte exploitable) de `no_degree_evidence` (texte extractible mais aucune mention explicite de diplôme). Cela évite de présenter un PDF scanné comme une preuve d'absence de diplôme.
- Un test couvre maintenant les deux cas distincts : PDF image sans texte et PDF lisible sans mention Master/Licence.
- Le workflow smoke affiche désormais les URL PDF officielles et le compteur des statuts d'extraction, pour faciliter une éventuelle étape OCR contrôlée.
- Runs read-only : `46312863635` (nouveau résumé des statuts PDF) et `46312844030` (validation de la classification) terminés avec succès. Tests Python/frontend et régression concours/PDF du commit suivant également réussis.
- Limite maintenue : aucune OCR n'est ajoutée et aucun diplôme n'est déduit des intitulés de spécialité. Les deux concours restent « à vérifier » tant que les conditions de diplôme des arrêtés ne sont pas lisibles et vérifiées.


### Audit complémentaire — couverture des sources et validations live — 29 novembre 2026
- Analyse du rapport `data/sources-health.json` par comparaison directe avec `data/sources.json` : 22 sources activées, 20 lignes de diagnostic. Les deux identifiants absents sont `alalam_ar` et `hcp_social_indicators_2026`.
- Cette absence ne doit pas être interprétée comme une panne confirmée. Le job de validation en lecture seule exécute des validateurs live séparés ; seul le pipeline complet reconstruit `sources-health.json` à partir de toutes les sources activées. La copie de santé actuelle a été générée le 28 novembre à 16:19:02 UTC et n'a pas été rafraîchie par les validations isolées.
- Preuves extraites des logs du workflow intégré `46313043643` (job `141503576990`) :
  - Al Alam : flux RSS accessible, 20 entrées, 11 après filtrage initial et 9 pertinentes ; validation `ALALAM RSS OK`.
  - HCP social 2026 : 8 séries extraites, 8 indicateurs reconnus, aucun avertissement. Valeurs les plus récentes rapportées : population 36 828 milliers, urbanisation 62,8 %, fécondité 1,97, chômage 13,3 %, scolarisation primaire nette 99,1 %, secondaire qualifiant brut 73,0 %, mortalité des moins de cinq ans 22,2 ‰ et indice de Gini 0,405.
  - Statistiques nationales : 853 indicateurs et 80 186 observations ; miroir public identique octet pour octet.
  - Statistiques régionales : 342 séries et 930 observations ; miroir public identique octet pour octet.
  - Tests Python : 326 réussis ; suite frontend : 206 réussis ; builds Vite et Astro réussis ; audits npm sans vulnérabilité connue.
- Le même job confirme toutefois que le rapport de santé statique est ancien (29,29 h au contrôle), avec 20 diagnostics périmés et deux sources activées absentes. Le validateur non strict signale correctement cet état ; il ne faut ni modifier manuellement l'horodatage, ni ajouter des lignes de santé inventées.
- La collecte complète n'a pas été déclenchée sur la branche d'audit : le job `collect-and-update` est resté ignoré, conformément à la barrière de sécurité du workflow. La prochaine actualisation complète du rapport doit passer par une collecte autorisée sur la branche principale, après résolution/acceptation des limites OpenAlex 429 et BAM MONIA 403.
- Conclusion : Al Alam et HCP social ont une preuve de fonctionnement live récente, mais le rapport consolidé demeure périmé et incomplet. Ces deux états sont désormais distingués dans l'audit ; aucune donnée publiée n'a été fabriquée ou modifiée.
- Références : commit audité `d5d08371225793fb93aef02e8671a91b8368785e` ; workflow intégré [46313043643](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46313043643) ; tests [46313043663](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46313043663).


## SEO technique — 30 novembre 2026

- [x] Ajouter `web/public/robots.txt` au frontend réellement ciblé par `wrangler.jsonc` (`web/dist`). Le fichier autorise l'exploration publique et déclare le sitemap canonique `https://kitn.pages.dev/sitemap.xml`.
- [x] Ajouter `web/public/sitemap.xml` avec uniquement les routes statiques confirmées du prototype Astro : accueil, veille, bibliothèque, Academy, favoris et concours/opportunités.
- [x] Exclure la fiche documentaire dynamique (`/fiche`) du sitemap générique, car elle ne représente pas une page éditoriale stable sans identifiant de ressource.
- [x] Réaliser les ajouts sur `audit/kitn-quality-review-2026-11`, sans toucher à `main` ni à la production.
- [ ] Vérifier le build Astro et l'accessibilité HTTP réelle de `/robots.txt` et `/sitemap.xml` sur la preview Cloudflare.
- [ ] Confirmer la cohérence des URL avec les routes finales après validation de la configuration de déploiement Cloudflare.

**Dernier ajout SEO :** robots.txt et sitemap.xml créés sur la branche d'audit le 30/11/2026. Aucun résultat CI ou contrôle HTTP de preview n'est encore confirmé pour ce changement.


## Collecte contrôlée sur la branche d'audit — 30 novembre 2026

- [x] Diagnostic : le workflow exposait `workflow_dispatch`, mais le job `collect-and-update` n'autorisait une exécution manuelle que sur `main`. La branche d'audit ne pouvait donc pas actualiser son rapport consolidé via le lancement manuel.
- [x] Correction limitée à la condition du job : autoriser le déclenchement manuel sur `main` (comportement existant) et sur `audit/kitn-quality-review-2026-11`.
- [x] Les événements `pull_request` restent exclus du job d'écriture ; les validations PR restent en lecture seule.
- [x] Le job conserve son `checkout` sur `github.ref_name` et ne stage que les huit snapshots JSON explicitement listés ; le push vise la même branche d'exécution (`HEAD:$GITHUB_REF_NAME`).
- [ ] Lancer manuellement `KITN Veille Automatisée` avec la branche `audit/kitn-quality-review-2026-11` dans GitHub Actions.
- [ ] Vérifier le résultat de la collecte, les 22 lignes de santé, les agrégats, la fraîcheur et l'égalité des miroirs public/interne ; corriger les sources en erreur avant de déclarer la couverture complète.

**Important :** le changement rend la collecte de branche possible, mais aucun lancement de workflow n'a été déclenché depuis cette session. Aucun snapshot n'a été modifié et aucune publication n'a été effectuée.


## Contrôle chronologique des périodes nationales — 30 novembre 2026

- [x] Défaut identifié dans `scripts/validate_statistics_data.py` : l'ordre des périodes était contrôlé uniquement par tri lexical, incorrect pour des périodes mensuelles non complétées par zéro (ex. `2024-M2` et `2024-M10`).
- [x] Ajout d'un parseur conservateur pour années, trimestres `T/Q`, mois `M` ou `YYYY-MM`, dates calendaires ISO et années scolaires `YYYY/YYYY+1`.
- [x] Comparaison chronologique numérique lorsque toutes les périodes d'une série appartiennent à une même famille reconnue ; conservation du comportement lexical historique pour les libellés mixtes ou non reconnus afin de ne pas inventer leur sémantique.
- [x] Ajout de tests ciblés : mois non rembourrés dans le bon ordre, mois désordonnés, trimestres et dates calendaires.
- [ ] Exécuter les 17 tests nationaux et toute la CI sur le SHA final ; aucune exécution CI n'est encore confirmée pour ce changement.
- [ ] Vérifier les formats réels présents dans les 853 séries nationales, notamment les libellés non reconnus et les séries à fréquences mixtes, avant d'étendre les règles de parsing.

**Commits :** `e2d2887` (correctif) et `3b2b547` (tests). Aucun fichier de données statistiques n'a été modifié.


## Audit sémantique initial des 853 indicateurs nationaux — 30 novembre 2026

### Périmètre et méthode
- Snapshot analysé en lecture seule : `data/statistics.json`, génération `2026-11-27T20:01:29Z`, 853 indicateurs et 80 186 observations.
- Nouvel outil : `scripts/audit_statistics_semantics.py`, avec tests dédiés dans `tests/test_statistics_semantic_audit.py`. Le rapport est calculé à la demande ; aucun snapshot de données n'est modifié.
- Les signaux sont séparés des erreurs : libellés similaires et valeurs atypiques deviennent des candidats à revue humaine. Aucune déduplication, suppression, correction, conversion d'unité ou imputation automatique.

### Résultats mesurés
- Identifiants et codes : 853/853 présents ; aucun code indicateur dupliqué.
- Libellés, unités, sources, URL et historique : 853/853 renseignés. Les descriptions française et arabe sont également présentes pour 853/853 indicateurs.
- Métadonnées méthodologiques : `methodology_note_fr` et `methodology_note_ar` absentes pour 845/853 indicateurs ; fréquence absente pour 845/853 ; `last_updated` absent pour 839/853 ; `reference_period` absent pour 16/853.
- Sources : BAM Données ouvertes 828 ; BAM 2 ; MEF 9 ; HCP Social 2026 8 ; Banque mondiale 6. Le poids de BAM Données ouvertes est donc de 97,1 % environ ; ce constat signale une forte concentration de provenance, pas une erreur de données en soi.
- Pôles : économie/finances publiques 842 ; société/développement humain 11. Cette distribution très déséquilibrée mérite une décision éditoriale, sans reclasser arbitrairement les séries.
- Unités : MDH 818 ; Nombre 18 ; % 8 ; puis 8 autres catégories d'unités (Md USD : 2 séries ; millions, base 2015=100, milliers, milliers d'habitants, enfants par femme, décès pour 1 000 naissances vivantes et indice 0–1 : 1 série chacune).
- Historique : 80 186 observations ; 297 valeurs négatives, 864 zéros, aucune valeur nulle dans le snapshot analysé. Les valeurs négatives peuvent être légitimes (croissance, soldes, variations) et les zéros ne sont pas assimilés à des données manquantes.
- Libellés français identiques après normalisation accents/ponctuation : 147 groupes couvrant 647 séries. Les exemples BAM (crédits, actifs, passifs, administrations centrales) montrent que ces répétitions peuvent correspondre à des institutions, périmètres ou tableaux différents ; ce sont des alertes de comparaison, jamais des suppressions automatiques.
- Détection d'atypies : méthode exploratoire 3×IQR sur les séries ayant au moins 8 valeurs ; 129 séries produisent 662 observation(s) candidate(s) à examiner ; le rapport exécutable expose désormais les deux compteurs séparément. Ce filtre ne détermine pas si une observation est fausse et ne modifie aucune valeur.
- Périodes observées : 311 annuelles, 77 843 mensuelles, 2 000 journalières, 4 trimestrielles, 14 années scolaires et 14 formats non reconnus. Le script distingue ces familles sans imposer une interprétation aux formats inconnus.

### Décisions et limites
- Les descriptions existent : ne pas les déclarer manquantes. Le déficit concerne les notes méthodologiques, les fréquences et les dates de mise à jour/référence.
- Le champ `source_url` est présent, mais sa présence ne garantit pas à elle seule une provenance au niveau de chaque cellule, feuille ou tableau source ; les 828 séries BAM restent le lot prioritaire pour contrôler cette traçabilité.
- Les candidats 3×IQR doivent être examinés avec la définition, la fréquence, l'unité, le contexte institutionnel et la publication source. Aucun seuil statistique générique ne doit être converti en règle de rejet.
- Étape suivante : revue manuelle ciblée des familles BAM répétées et des candidats 3×IQR ; ensuite seulement, compléter les métadonnées manquantes à partir des sources officielles. La priorité concours du cahier des charges reste inchangée.

**Échantillon de candidats 3×IQR (pour revue, pas pour correction) :**
- `NY.GDP.MKTP.KD.ZG` — Croissance du PIB (%) : 1 candidat(s) ; 2020=-7.17820744246774.
- `FP.CPI.TOTL.ZG` — Inflation (%) : 2 candidat(s) ; 2022=6.65704202759066, 2023=6.0911415250414.
- `SL.UEM.TOTL.ZS` — Chômage (estimation OIT) (%) : 1 candidat(s) ; 2020=11.189.
- `BAM_MONIA_VOLUME` — Volume des opérations MONIA (MDH) : 5 candidat(s) ; 2025-12-30=27835, 2025-12-31=26351, 2026-01-07=31541.
- `BAM_CKAN_CONTREPARTIES_DE_M3_CR_ANCES_DE_BAM` — Créances de BAM (MDH) : 1 candidat(s) ; 2022-11=1956.69315546.
- `BAM_CKAN_CONTREPARTIES_DE_M3_CR_ANCES_NETTES_DE_BAM` — Créances nettes de BAM (MDH) : 21 candidat(s) ; 2022-11=15687.09479986, 2022-12=18566.495187549997, 2023-01=35226.258251830004.
- `BAM_CKAN_CONTREPARTIES_DE_M3_BAM` — BAM (MDH) : 1 candidat(s) ; 2026-02=42883.25188733004.
- `BAM_CKAN_AGR_GATS_DE_PLACEMENTS_LIQUIDES_SOCI_T_S_NON_FINANCI_RES` — Sociétés non financières (MDH) : 1 candidat(s) ; 2025-02=35355.8209998.
- `BAM_CKAN_AGR_GATS_DE_PLACEMENTS_LIQUIDES_PARTICULIERS_ET_MRE` — Particuliers et MRE (MDH) : 8 candidat(s) ; 2025-08=22405.411688857257, 2025-10=22680.50434788248, 2026-02=22545.303499299276.
- `BAM_CKAN_AGR_GATS_DE_MONNAIE_AUTRES_ACTIFS_MON_TAIRES` — Autres actifs Monétaires* (MDH) : 1 candidat(s) ; 2026-08=346964.7202551377.
- `BAM_CKAN_AGR_GATS_DE_MONNAIE_AUTRES_D_P_TS_2` — Autres dépôts (MDH) : 1 candidat(s) ; 2021-06=14768.843192289962.
- `BAM_CKAN_VENTILATION_DU_CR_DIT_BANCAIRE_PAR_SECTEUR_INSTITUTIONNEL_ADMINISTRATIONS_LOCALES` — Administrations locales (MDH) : 5 candidat(s) ; 2026-04=54158.018, 2026-05=54171.894, 2026-06=54313.703.


## Audit sémantique — garde-fous numériques complémentaires (30 novembre 2026)

- Correctif ajouté dans `scripts/audit_statistics_semantics.py` : les observations numériques doivent maintenant être finies. Les booléens, `NaN`, `Infinity`, `-Infinity` et entiers impossibles à convertir proprement sont comptés comme valeurs invalides et exclus des calculs de quantiles / signaux 3×IQR.
- Le filtre des candidats atypiques applique la même règle de finitude ; une valeur non finie ne peut donc plus perturber les quartiles ni être publiée comme simple candidate statistique.
- Test de non-régression ajouté dans `tests/test_statistics_semantic_audit.py` pour NaN, Infinity et booléens, avec vérification des compteurs numériques.
- Commits : `99775cc9f9a67e9e6ef819fce8a929a8e5390106` (correctif) et `d93eaced98ee2a54be0ab90cedeba5a333145ba8` (test).
- Relecture GitHub après écriture : le helper de finitude et le nouveau test sont présents sur la branche d'audit. Aucun fichier de données n'a été modifié.
- CI : aucune exécution associée à ce SHA n'est visible dans la vérification effectuée. Les tests sont donc **ajoutés, mais pas encore déclarés exécutés**.
- Limite d'accès : le connecteur GitHub n'a pas fourni le contenu complet de `data/statistics.json` (réponse vide sur ce grand fichier). Les résultats détaillés de l'audit précédent restent ceux du rapport déjà enregistré ; aucune nouvelle revue ligne par ligne des 853 séries n'est revendiquée.
- État Git : comparaison actuelle de la branche avec `main` : 1 599 commits en avance, 8 en retard, statut divergent. Ne pas rebaser, fusionner ou retoucher `main` automatiquement.
- Garde-fous maintenus : branche d'audit uniquement ; aucune collecte avec écriture, aucune fusion, aucun déploiement production, aucun service payant.
