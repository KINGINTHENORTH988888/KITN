# KITN — Politique des données et de l'automatisation

Dernière révision : 7 décembre 2026

## Inventaire des sources

- Le nombre de sources actives est calculé à partir de `data/sources.json`, avec `enabled: true` (ou sans drapeau de désactivation).
- Le rapport `data/sources-health.json` doit contenir exactement une ligne pour chaque source active, sans doublon ni source inattendue.
- Une source suspendue reste dans l'inventaire avec `enabled: false`. Elle n'est pas supprimée : son identifiant, sa configuration et son historique restent disponibles.
- Hespress (`hespress_ar`) reste suspendue jusqu'à une décision explicite de réactivation. La suspension ne justifie aucune suppression des documents déjà collectés.

## MONIA — continuité sans fausse fraîcheur

- Les séries `BAM_MONIA_RATE` et `BAM_MONIA_VOLUME` restent publiées lorsqu'une collecte échoue.
- Un échec de collecte (notamment HTTP 403) doit produire un avertissement explicite et conserver les dernières observations valides.
- Les valeurs conservées ne doivent jamais être présentées comme nouvellement collectées : le statut doit rester `carried_forward` et la date de dernière collecte réussie doit rester celle de la collecte réellement réussie.
- Aucune valeur ne peut être estimée, interpolée ou inventée pour remplacer une observation manquante.

## Historiques statistiques

- Les historiques sont fusionnés par période ; une nouvelle observation peut corriger la valeur d'une période existante.
- Les autres périodes historiques doivent être conservées.
- Aucun plafond arbitraire de 1 000 observations ne doit être appliqué au moment de la fusion.
- Toute optimisation de taille doit préserver l'intégralité des observations et leur ordre chronologique.
- Les champs `latest` et `previous` sont dérivés des deux dernières observations chronologiques.

## Firecrawl — activation contrôlée

- Les sources `firecrawl_hcp`, `firecrawl_bam` et `firecrawl_cese` restent désactivées dans la collecte régulière.
- Le seul parcours autorisé est une exécution manuelle du workflow `Firecrawl institutional preview (read-only)` sur la branche dédiée `feat/firecrawl-institutional-ingestion`.
- Le secret `FIRECRAWL_API_KEY` est injecté uniquement dans ce job ; il ne doit jamais être exposé dans les journaux, artefacts ou données versionnées.
- La prévisualisation est bornée à une page de liste et cinq documents maximum par institution.
- Le job est en lecture seule : pas de commit, push, modification des snapshots, publication ni déploiement.
- Une activation en collecte régulière exige une décision distincte, une PR dédiée, des tests, un contrôle des doublons et une validation explicite. La présence du secret ne vaut pas autorisation d'activation.

## Garde-fous de livraison

- Les snapshots générés doivent rester cohérents entre `data/` et `public/data/`.
- Le contrôle strict de couverture et de fraîcheur des sources doit réussir avant tout commit automatique des snapshots.
- Les historiques et les collecteurs existants ne doivent pas être supprimés pour simplifier l'intégration.
- Toute modification de `main` passe par une PR ; aucun déploiement de production n'est déclenché manuellement dans le cadre de cette politique.
