# KITN — Clarification du rapport de santé des sources

**Date : 29 novembre 2026**  
**Branche :** `audit/kitn-quality-review-2026-11`  
**PR :** #22 — brouillon, non fusionnée

## Constat confirmé

Le registre de cette branche contient 64 sources, dont 22 activées. Le snapshot `data/sources-health.json` contient 20 lignes et porte l'horodatage `2026-11-28T16:19:02Z`. Les deux identifiants sans ligne sont :

- `alalam_ar` — collecteur `rss_atom`.
- `hcp_social_indicators_2026` — collecteur `hcp_social_indicators_pdf`.

L'inventaire des sources déjà présent dans cette branche précise que ces deux entrées sont des ajouts à la configuration de la branche d'audit. Le snapshot de santé hérité couvre les 20 sources activées dans l'ancien registre de référence ; leur absence ne démontre donc pas un échec de collecte. Il faut les inclure dans une nouvelle exécution sur la branche d'audit.

Les copies `data/sources-health.json` et `public/data/sources-health.json` ont été comparées : elles sont identiques à ce contrôle. Le défaut constaté est l'ancienneté et l'incomplétude du snapshot par rapport au registre actuel, pas une divergence entre les deux copies.

## Comportement du pipeline vérifié dans le code

1. `pipeline.run_pipeline.run()` parcourt chaque entrée de `active_sources`.
2. Pour chaque entrée, il appelle `collect_from_source(src)`.
3. Même si le collecteur renvoie une liste vide ou lève une exception, le pipeline ajoute une ligne de santé avec l'identifiant de la source et son statut (`warning` ou `error`).
4. Le rapport est écrit avec `active_sources = len(active_sources)` et les lignes de `health_records`, puis synchronisé vers `public/data/sources-health.json`.

En conséquence, une collecte complète doit produire 22 lignes pour 22 sources activées, même si certaines sources sont en erreur ou en avertissement. Une ligne présente ne signifie pas que la source fonctionne ; elle signifie que son exécution a été observée et diagnostiquée.

## Portée du contrôle strict

Le script `scripts/validate_sources_health.py --strict` vérifie la couverture exacte, les identifiants uniques, la cohérence des compteurs et la fraîcheur du rapport (24 heures par défaut). Il ne transforme pas un statut individuel `error` ou `warning` en échec de couverture.

Cette séparation est volontaire :
- **couverture** : les 22 sources activées ont-elles toutes une ligne récente ?
- **santé opérationnelle** : quelles sources ont `ok`, `warning` ou `error`, et pourquoi ?

Les anomalies OpenAlex HTTP 429 et MONIA HTTP 403 doivent rester visibles comme incidents opérationnels. Le contrôle strict ne les masque pas et ne les contourne pas.

## Renforcement ajouté

Un test de régression a été ajouté à `tests/test_sources_health.py` : un rapport récent, complet et cohérent contenant simultanément les statuts `error`, `warning` et `ok` doit être reconnu comme une couverture complète. Ce test protège la distinction entre présence d'un diagnostic et succès du collecteur.

## Validation et limites

- Le test a été ajouté sur la branche d'audit ; son exécution par GitHub Actions reste à confirmer après le commit.
- Aucun workflow de collecte complet n'a été déclenché pendant cet audit.
- Le contrôle strict n'a donc pas encore été exécuté sur un rapport nouvellement généré avec les 22 sources.
- Aucun statut n'a été inventé, aucun timestamp n'a été avancé artificiellement.
- Aucun merge de PR #22 ni déploiement de production n'a été effectué.

## Prochaine action opérationnelle

Déclencher une exécution autorisée de `KITN Veille Automatisée` sur cette branche, puis vérifier les 22 identifiants, les statuts individuels, les compteurs, l'horodatage et l'identité des deux fichiers de santé. Le gate strict doit passer avant le commit des données générées.


## Vérifications read-only du 29 novembre — commit `4155c576`

Le workflow PR `validate-pull-request` (run GitHub Actions `46223330246`) a terminé avec succès les étapes suivantes :

- `Check configured source health coverage`
- `Validate HCP 2026 social indicators PDF (read-only)`
- `Validate Al Alam Arabic RSS feed (read-only)`

Cela apporte une preuve d'exécution indépendante pour les deux sources récemment ajoutées : leurs validateurs dédiés ont réussi dans le workflow PR. Cela ne remplace toujours pas une exécution de `pipeline.run_pipeline` qui produirait les 22 lignes dans le rapport consolidé. Le job `collect-and-update` est ignoré sur une PR par conception, et le contrôle read-only ne modifie pas les snapshots générés.


## Renforcement du contrôle strict — diagnostics individuels par source

### Défaut identifié
Le contrôle précédent validait l'identifiant de chaque ligne, les compteurs agrégés et la fraîcheur globale du rapport. Il ne vérifiait pas que chaque ligne contenait un statut opérationnel reconnu ni un horodatage individuel récent. Un rapport globalement récent aurait donc pu masquer une ligne de diagnostic sans statut ou issue d'une collecte ancienne.

### Correction apportée
Le validateur vérifie désormais également, pour chaque ligne :
- un statut exactement égal à `ok`, `warning` ou `error` ;
- un champ `checked_at` au format ISO 8601 avec fuseau explicite ;
- l'absence d'horodatage futur ;
- un âge individuel inférieur ou égal au seuil `--max-age-hours` (24 heures par défaut).

Le mode strict échoue si une ligne ne possède pas un statut valide ou un contrôle individuel récent. Les statuts `warning` et `error` restent acceptés : l'objectif est de garantir un diagnostic récent pour chaque source, pas de masquer les incidents ni d'exiger artificiellement que toutes les sources soient opérationnelles.

### Tests ajoutés
- Statut absent ou non reconnu.
- Horodatage individuel absent, mal formé, périmé ou futur.
- Acceptation d'un diagnostic récent avec statut `warning`.
- Le test de succès du CLI strict fournit désormais un statut et un horodatage individuels valides.

### Limites de validation
Les modifications sont poussées sur la branche de revue. Les tests GitHub Actions du commit doivent terminer avant de considérer ce renforcement comme validé. Le rapport actuellement présent dans le dépôt reste ancien (20 lignes pour 22 sources activées) : le nouveau contrôle ne crée aucune donnée et ne remplace pas une collecte complète.

## Contrôle après ajout des sources et validation CI — 29 novembre 2026

### État du snapshot toujours présent
Le registre contient toujours 22 sources activées sur 64, tandis que le snapshot hérité contient 20 lignes datées du 28 novembre 2026 à 16:19:02 UTC. Les lignes absentes restent exactement :
- `alalam_ar`
- `hcp_social_indicators_2026`

Le validateur exécuté dans le workflow PR a confirmé :
- 22 sources actives dans la configuration ;
- 20 lignes de santé dans le snapshot ;
- aucune ligne inattendue, aucun identifiant dupliqué, aucun statut individuel invalide et aucun horodatage individuel invalide ;
- fraîcheur globale calculée à 23,81 heures au moment du contrôle ;
- avertissement explicite pour les deux identifiants manquants.

Le workflow reste vert parce que le contrôle de PR est non strict et signale une couverture incomplète sans prétendre que le snapshot est complet. Le contrôle strict post-collecte est séparé ; il n'a pas été exécuté sur un rapport nouvellement généré pour 22 sources.

### Pourquoi je ne modifie pas le snapshot à la main
La revue de `pipeline/run_pipeline.py` confirme que chaque source activée reçoit une ligne de santé, y compris si son collecteur renvoie une liste vide ou lève une exception. Une exécution complète produira donc un statut `warning` ou `error` pour ces sources si nécessaire. Ajouter aujourd'hui des lignes artificielles ou avancer leur `checked_at` donnerait une fausse preuve d'exécution ; aucune donnée de santé n'a donc été inventée.

### Validations indépendantes
- Le workflow PR a exécuté les validateurs read-only dédiés à Al Alam RSS et au recueil social HCP ; les deux étapes sont réussies sur le commit `9ea12756a4b428100ad9e637222b4ac8f4c13525`.
- La suite Python complète a ensuite réussi avec 322 tests sur le commit `5406f1c21fc3245809a86b9e5170a1c5d261cac0`.
- Ces validations prouvent que les scripts de contrôle fonctionnent sur leurs fixtures/accès read-only ; elles ne constituent pas une collecte générale qui actualise le snapshot consolidé.

### Décision opérationnelle
Aucun workflow de collecte complète n'a été lancé. La prochaine collecte doit être déclenchée uniquement dans une fenêtre autorisée, puis le rapport devra comporter 22 lignes récentes, avec les statuts réels de chaque source et une validation stricte réussie avant publication. OpenAlex 429 et MONIA 403 restent des incidents opérationnels à résoudre sans contournement.

## Correction du mode non strict pour les rapports périmés — 29 novembre 2026

### Défaut confirmé
À 24,01 heures, le snapshot consolidé a fait échouer le validateur non strict parce que chaque ligne individuelle âgée de plus de 24 heures était classée dans `invalid_health_row_timestamps`. Le mode non strict ne pouvait donc pas remplir sa fonction d'avertissement, même si son option `--strict` est précisément destinée à réserver l'échec de fraîcheur à la gate finale.

### Correction
Le validateur distingue désormais :
- **Horodatage absent, mal formé, décalage impossible ou futur** : erreur, même en mode non strict.
- **Horodatage valide mais périmé** : avertissement en mode non strict ; échec en mode `--strict`.
- **Rapport global périmé** : avertissement en mode non strict ; échec en mode `--strict`.
- **Source activée sans ligne de santé** : avertissement en mode non strict ; échec en mode `--strict`.

Les diagnostics périmés sont retournés dans `stale_health_row_timestamps`, séparés des timestamps réellement invalides. `diagnostics_complete` reste faux lorsqu'une ligne est périmée afin que la gate stricte la rejette.

### Tests et preuve
- Teste explicitement qu'un rapport périmé mais structurellement valide passe en mode non strict.
- Vérifie que le même rapport échoue en mode strict.
- Distingue les dates manquantes, mal formées, futures et simplement périmées.
- Run Python : [46283493008](https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46283493008) — **323 tests réussis** sur le commit `263fca94ed9ebb25dd401943292bf495d31dc9e0`.

### Limite opérationnelle
Le snapshot réel du dépôt reste ancien et incomplet (20 lignes pour 22 sources activées). Le mode non strict peut maintenant signaler cette situation sans faire échouer les contrôles de code ; la gate stricte après une collecte complète doit toujours refuser le snapshot tant qu'il n'a pas 22 diagnostics récents. Aucun statut n'a été inventé et aucune collecte complète n'a été lancée.

## Absence de faux statut vert pour un diagnostic périmé

Un dernier ajustement évite qu'un rapport globalement récent soit annoncé « OK » si une ligne individuelle est déjà périmée. Le message de succès exige désormais `diagnostics_complete=true`. En mode normal, une ligne périmée déclenche un avertissement explicite sans message vert ; en mode strict, elle reste bloquante.

Le test CLI couvre maintenant les trois propriétés ensemble : code retour 0 en mode normal, avertissement présent et absence du message `SOURCE HEALTH OK`. Le test strict continue d'exiger un échec. Cette assertion est ajoutée dans le commit `1c5313ae54ede7022111d2c2813fc2f76942b475` et sera exécutée par le prochain run CI déclenché avec la mise à jour documentaire.
