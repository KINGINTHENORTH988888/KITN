# KITN — Pilotage Cloudflare Workers Builds sans navigateur automatisé

## Objectif

Remplacer toute dépendance à un robot de navigation par l'API officielle Cloudflare Workers Builds. Cette procédure ne touche qu'à la commande de prévisualisation du Worker `kitn`. Elle ne modifie ni le site Cloudflare Pages `kitn.pages.dev`, ni les données KITN, ni la commande de déploiement Worker de production.

## Pourquoi cette séparation est importante

Le dépôt contient deux cibles distinctes :

- l'application Vite à la racine, utilisée par Cloudflare Pages pour `https://kitn.pages.dev` ;
- le prototype Astro dans `web/`, construit séparément et utilisé par le Worker Preview décrit dans la note d'architecture Cloudflare.

La commande Preview visée est donc :

```bash
npx wrangler preview --config web/wrangler.jsonc
```

Ne pas remplacer la commande de production et ne pas modifier le build command/root directory sans audit distinct.

## Outil ajouté

`scripts/cloudflare_workers_preview.py` utilise uniquement la bibliothèque standard Python et l'API HTTPS officielle Cloudflare. Aucun service externe d'automatisation n'est requis.

Le script est en lecture seule par défaut. Il :
1. lit la configuration Workers Builds du Worker via GET ;
2. affiche la commande Preview actuelle et l'état Preview ;
3. avec `--apply` seulement, envoie un PATCH limité à `previews_base_config.deploy_command` ;
4. demande aussi la mise à jour des previews déjà existantes ;
5. relit la configuration et vérifie que la commande Preview attendue est enregistrée ;
6. compare les champs de production pertinents avant/après pour détecter toute modification inattendue.

## Prérequis Cloudflare

La Builds API exige un **jeton API appartenant à l'utilisateur Cloudflare**. Un jeton détenu par le compte peut être rejeté par cette API. Le jeton doit disposer de la permission Cloudflare Workers CI en écriture (Workers CI Write) sur le compte concerné. Ne jamais placer le jeton dans le dépôt, dans une issue, dans un commit ou dans un message ChatGPT.

Il faut également connaître :
- l'identifiant du compte Cloudflare ;
- le nom du Worker (par défaut `kitn`). Le script retrouve automatiquement son **Worker tag** via l'API Workers Scripts. Si tu connais déjà le tag, tu peux le fournir explicitement dans `CLOUDFLARE_WORKER_TAG`.

Ces valeurs ne sont pas codées en dur dans le script.

## Exécution locale

Dans un terminal où Python 3 est installé, définir les variables d'environnement sans les inscrire dans l'historique des commandes :

- `CLOUDFLARE_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`
- `CLOUDFLARE_WORKER_NAME` (facultatif, par défaut `kitn`) ; ou `CLOUDFLARE_WORKER_TAG` (facultatif, prioritaire si fourni)

Puis lancer d'abord le contrôle en lecture seule :

```bash
python scripts/cloudflare_workers_preview.py
```

Si la configuration lue correspond bien au Worker attendu et que le rapport est cohérent, appliquer explicitement :

```bash
python scripts/cloudflare_workers_preview.py --apply
```

Le script échoue sans modifier quoi que ce soit si une variable manque, si l'API refuse l'accès, si les Previews sont désactivées ou si le contrôle de relecture ne confirme pas la modification.

## Limites de vérification

Le script est prêt dans le dépôt, mais son exécution réelle nécessite les identifiants Cloudflare privés ci-dessus. Ils ne sont pas accessibles depuis les permissions GitHub disponibles dans cette session. Aucune modification Cloudflare n'est donc déclarée effectuée tant que le script n'a pas renvoyé `SUCCESS`.

## Références officielles

- https://developers.cloudflare.com/workers/ci-cd/builds/api-reference/
- https://developers.cloudflare.com/workers/ci-cd/builds/configuration/
- https://developers.cloudflare.com/api/resources/workers_builds/subresources/triggers/methods/update/
