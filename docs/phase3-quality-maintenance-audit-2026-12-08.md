# KITN — Audit qualité, données et maintenance (Phase 3)

Date de contrôle : 8 décembre 2026  
Branche de référence : `main`

## État des données

- Index documentaire : 405 notices.
- Notices de veille à vérifier : 12.
- Documents de bibliothèque à vérifier : 8.
- Publications scientifiques à vérifier : 28.
- Les historiques nationaux et régionaux ont été comparés au snapshot antérieur : aucune perte d'indicateurs, de séries ou d'observations n'a été détectée dans cette comparaison.
- Les index `data/index/search-index.json` et `public/data/index/search-index.json` sont identiques après synchronisation.

## Corrections éditoriales effectuées

- Le contrôle CI a confirmé que `resume_fr` doit rester réservé aux publications anglophones déjà validées éditorialement.
- Les 22 traductions préparées pour des notices encore `a_verifier` ont été retirées avant fusion ; aucun contenu de ces notices n'a été promu comme validé.
- Les 167 résumés français déjà validés ont été conservés. Les abstracts d'origine restent intacts.
- Les publications sans résumé source n'ont reçu aucun contenu inventé.
- Ajout de six liens PDF issus des pages officielles de la Cour des comptes, du HCP et de l'IRES. Les URL ont été relevées sur les pages institutionnelles. Le téléchargement binaire de tous les PDF n'a pas pu être vérifié individuellement dans cet audit.

## Contrôle des notices de veille

Les pages consultées correspondent aux titres de leurs notices. La liste contient néanmoins des éléments qui ne sont pas des articles de veille stratégique : actualité sportive, contenu lifestyle et page dynamique de résultats électoraux. Ils restent en `a_verifier` et ne doivent pas être promus automatiquement. Une revue éditoriale doit décider s'ils sont à archiver, reclasser ou conserver comme ressources de référence.

## Publications scientifiques

- 267 notices scientifiques sont indexées.
- 12 abstracts anglais précédemment dépourvus de résumé français ont reçu une traduction synthétique.
- 31 notices restent sans abstract exploitable ; aucun résumé ne doit être inventé pour les compléter.
- Les 28 notices `a_verifier` nécessitent un contrôle de pertinence, de métadonnées et de lien au Maroc.

## Collecte et exécution

La PR #67, qui réévalue les statuts des dates de publication conservées à chaque collecte, a été fusionnée après succès des tests Python, frontend, des builds Vite et Astro et de la validation de PR.

Une exécution automatique de collecte déclenchée pendant les mises à jour manuelles des deux index a rencontré un conflit Git lors de son rebase. Une exécution suivante sur un commit antérieur a échoué au contrôle frontend parce que 22 résumés non validés avaient été ajoutés ; ces champs ont été rétablis à vide dans la PR #68, puis les tests Python, frontend, le build Vite et le build Astro ont réussi. La collecte de production doit encore être confirmée sur le dernier commit.

## Dépôt et sécurité

- La branche `main` est actuellement signalée comme non protégée.
- La PR #52 est divergente par rapport à `main` (16 commits en avance et 52 en retard au moment du contrôle). Elle ajoute notamment un outillage de configuration Cloudflare Workers Preview distinct de Cloudflare Pages. Elle ne doit pas être fusionnée en bloc.
- Les règles de protection de branche ne peuvent pas être modifiées avec les permissions GitHub disponibles pour cet audit. Un administrateur du dépôt doit activer la protection de `main`.
- Les anciennes branches doivent être supprimées seulement après vérification qu'elles ne portent aucun travail encore utile. Aucun nettoyage massif n'est effectué automatiquement.

## Actions restantes avant clôture Phase 3

1. Confirmer le résultat de la nouvelle exécution du workflow de collecte.
2. Revoir manuellement les 12 notices de veille, les 8 documents de bibliothèque et les 28 publications scientifiques signalés.
3. Vérifier les PDF qui n'ont pas de lien direct enregistré, notamment les publications de la Cour des comptes 2023-2024 et 2021.
4. Activer la protection de `main` : exiger les contrôles CI avant fusion, interdire les force-push et la suppression de la branche.
5. Décider du traitement de la PR #52 et nettoyer les branches obsolètes après revue.

## Règle de maintenance

Ne jamais transformer automatiquement `a_verifier` en `valide` uniquement parce qu'une URL répond ou qu'un résumé a été traduit. La validation doit tenir compte de la pertinence thématique, de la source, de la date, de la cohérence des métadonnées et de la disponibilité du document.
