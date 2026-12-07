# Intégration Firecrawl — KITN

## État

Le connecteur Python est optionnel et reste désactivé par défaut. Il utilise l'API officielle Firecrawl v2 (POST https://api.firecrawl.dev/v2/scrape) et ne dépend pas de la connexion Firecrawl de l'interface ChatGPT : les identifiants de cette connexion ne sont pas transmis à GitHub Actions.

## Activation sécurisée

1. Créer/récupérer une clé API Firecrawl depuis le compte Firecrawl.
2. Dans GitHub, ouvrir **Settings → Secrets and variables → Actions**.
3. Ajouter un secret nommé `FIRECRAWL_API_KEY`. Ne jamais inscrire la valeur dans Git, les logs, les fichiers de configuration ou une conversation.
4. Après validation du secret, activer uniquement les entrées `firecrawl_hcp`, `firecrawl_bam` et `firecrawl_cese` dans `data/sources.json`.
5. Lancer le workflow sur une branche de test avant toute activation sur `main`.

## Garde-fous

- Les trois sources sont désactivées par défaut.
- Le collecteur ne scrape que les pages de listing configurées, avec un maximum de 5 documents acceptés par source lors de la prévisualisation manuelle actuelle (une page de listing par source).
- Les liens extraits sont limités aux domaines institutionnels autorisés.
- Les PDF ne sont pas téléchargés par ce connecteur : seuls leurs liens et métadonnées sont indexés.
- Les doublons sont filtrés avant le pipeline commun, qui applique ensuite sa déduplication par DOI, titre/date et URL.
- La clé est transmise dans l'en-tête Authorization, jamais dans l'URL.
- Les erreurs Firecrawl sont remontées à la santé des sources sans exposer la clé.
- Le connecteur ne remplace aucun collecteur HCP, BAM ou CESE existant.

## Sources configurées

- HCP : dernières parutions et calendrier officiel.
- Bank Al-Maghrib : communiqués et indicateurs clés des statistiques monétaires.
- CESE : avis et rapports.

## Coût

Chaque page de listing est une extraction facturée selon les tarifs et crédits du compte Firecrawl. Les gros PDF ne sont volontairement pas téléchargés. Le quota doit être contrôlé avant d'augmenter la fréquence ou le nombre de pages.
