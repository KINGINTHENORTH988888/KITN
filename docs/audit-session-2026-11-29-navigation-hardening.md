# KITN — Durcissement navigation SPA et diagnostic du rendu

Date : 29 novembre 2026 (UTC)  
Branche : `audit/kitn-quality-review-2026-11`  
PR : #22 — ouverte, en brouillon, non fusionnée  
Tête au moment de la rédaction : `0d32452e1dc44f56bbe49f8fac270005fe537f99`

## Modifications effectuées

1. **Diagnostic par phase de rendu**
   - Ajout de `window.__KITN_RENDER_STAGE` avec des jalons explicites : état, données dérivées, template, DOM prêt, résultats, modale et initialisation statistique.
   - L'alerte de navigation expose maintenant `data-error-name`, `data-error-message` et `data-render-stage`, limités en longueur.
   - Objectif : lors d'une reproduction réelle, identifier précisément la phase qui lève l'exception au lieu de recevoir uniquement le message générique.

2. **Isolation des composants**
   - Les principaux rendus des espaces sont protégés individuellement.
   - Le panneau de filtres scientifiques est maintenant également isolé.
   - Les erreurs de résultats et de modale ne doivent plus interrompre l'affichage du reste de l'espace.

3. **Transaction de navigation**
   - Le handler mémorise désormais l'ensemble des états qu'il modifie : espace, article, vue et catégorie statistiques, pagination, filtres de pôles et état du menu mobile.
   - Si le rendu échoue, ces états sont restaurés avant le rendu de retour.
   - L'URL n'est modifiée qu'après un rendu réussi.

4. **Historique navigateur**
   - Le handler `popstate` intercepte aussi les exceptions.
   - En cas d'échec, il restaure l'espace/article précédents, tente de restaurer l'interface, puis replace l'URL sur la route cohérente et affiche l'alerte diagnostique.

## Validation sur la tête 0d32452

- Tests frontend : 185 réussis, 0 échec.
- Tests Python : réussis.
- Build Cloudflare Pages : réussi.
- Preview du commit : https://ce291f73.kitn.pages.dev
- Preview de branche : https://audit-kitn-quality-review-20.kitn.pages.dev

Les validations précédentes du commit `dc503e8` ont également passé les tests frontend/Python, le build Vite et les contrôles du workflow PR. Le workflow principal du commit `fa3d20d` était encore en cours au moment du contrôle ; ne pas le présenter comme validé pour `0d32452`.

## Limites non levées

- L'automatisation de navigateur interactive n'a pas pu être menée à terme dans cette session. Aucun clic réel sur les cinq liens d'en-tête n'est donc déclaré validé.
- Le défaut d'affichage initial n'est pas encore expliqué par une exception observée. Les attributs diagnostiques permettront de récupérer la phase et le message exacts lors d'une reproduction.
- La photographie du hero et son contraste sont améliorés par CSS, mais la correction visuelle du halo/gouttière gauche reste à confirmer sur écran réel.
- Le fichier `data/sources-health.json` consulté contient 20 lignes alors que le registre de branche déclare 22 sources activées. Les audits antérieurs indiquent que les lignes manquantes concernent `alalam_ar` et `hcp_social_indicators_2026`, ajouts postérieurs au snapshot. Il faut une collecte complète autorisée pour produire un rapport frais de 22 lignes ; aucun rapport n'a été falsifié ni régénéré pendant cette session.
- L'arbre Git de `main` contient déjà 227 entrées sous `node_modules/` et 7 sous `dist/`; la branche d'audit les hérite sans en ajouter. Malgré leur présence dans `.gitignore`, ces fichiers sont déjà suivis. Aucun fichier généré n'a été supprimé : une opération de nettoyage doit être séparée et explicitement autorisée.
- La comparaison de branche indique une divergence avec `main` (branche en avance et en retard). Aucun merge/rebase n'a été fait, conformément aux garde-fous.

## Prochaines actions

1. Reproduire les clics sur Accueil, Maroc en chiffres, Veille, Études & recherche, Bibliothèque et Academy dans un vrai navigateur.
2. Si l'alerte apparaît, relever `data-error-name`, `data-error-message` et `data-render-stage`, ainsi que l'exception console, puis corriger la source exacte.
3. Vérifier visuellement le hero sur desktop/mobile et ajuster le cadrage de la photographie si la zone claire gauche persiste.
4. Exécuter une collecte complète autorisée pour obtenir 22 lignes de santé récentes, puis contrôler chaque statut et les deux copies du rapport.
5. Auditer la divergence de branche avec `main` avant toute proposition de rapprochement ; ne pas fusionner automatiquement.
6. Traiter séparément les artefacts suivis hérités (`node_modules/`, `dist/`) après vérification des règles de build et avec autorisation.

## Garde-fous

Aucun merge, rebase, modification de `main`, déploiement de production, suppression de données, consultation/modification de secrets, achat ou souscription n'a été effectué.


## Validation complémentaire — tête 9e66b03 (29 novembre 2026)

- Commit contrôlé : `9e66b0303ca6c058ad5af959aecacaf2726d02ee`.
- Suite Python : **323 tests réussis**.
- Suite frontend : **186 tests réussis, 0 échec**.
- Workflow `KITN Veille Automatisée` : réussi. Le job de validation PR a terminé tous les contrôles.
- Étapes validées : couverture des sources, PDF HCP régional, PDF HCP social 2026, flux RSS Al Alam arabe, snapshots nationaux/régionaux, index scientifique, distribution statistique, build Vite racine et assets Astro Worker.
- Contrôles Cloudflare : build Pages preview réussi et build Worker preview réussi. Pages preview : https://0fe3fa47.kitn.pages.dev.
- Le contrôle de couverture du rapport versionné confirme **22 sources activées, 20 lignes de santé, 2 absentes** (`alalam_ar`, `hcp_social_indicators_2026`). Le rapport a été mis à jour le 28 novembre 2026 à 16:19:02 UTC ; au moment du workflow, il avait 25,26 heures et les 20 diagnostics individuels dépassaient 24 heures. Le job avertit mais ne déclenche pas de collecte ni de modification du snapshot.
- Les validations du PDF HCP et des instantanés sont des contrôles ponctuels de la prévisualisation et des données fournies ; elles ne remplacent pas une collecte complète des 22 sources activées.
- Une tentative de test interactif du navigateur n'a pas démarré : le fournisseur d'automatisation a répondu que son solde était négatif. Aucun rechargement, paiement ou nouvel essai n'a été effectué. Le contrôle manuel des clics d'en-tête reste donc à faire.
- PR #22 reste ouverte, en brouillon et non fusionnée. Aucun changement de `main`, aucun déploiement de production, aucune suppression de données.


## Durcissement supplémentaire des rendus asynchrones — 29 novembre 2026

- Commit applicatif : `8e49fbc08e92d655bdf73df54da74ef692d71aa4`.
- Les chargements asynchrones Statistiques nationales, Statistiques régionales, rapport de santé des sources et index de recherche déclenchent des rendus après les réponses réseau. Ces rendus étaient auparavant appelés sans frontière d'exception uniforme.
- Ajout de `renderSafelyAfterAsync(context)` : les exceptions de ces rafraîchissements sont capturées, consignées avec le contexte, la phase, le nom et le message, puis signalées dans l'interface sans laisser une promesse rejetée sans diagnostic.
- Les deux phases de rendu des statistiques (chargement et données chargées) sont protégées. Le rendu des résultats déclenché hors de l'espace Statistiques dispose aussi d'une récupération protégée.
- Tests de non-régression dédiés ajoutés dans `tests/navigation.test.js`.
- Une première exécution CI a révélé une assertion de test incorrecte (elle cherchait un attribut HTML littéral au lieu de la propriété `dataset`) ; le test a été corrigé avant validation finale.
- Commit de test corrigé : `9bd57086c067584691862909372c5bb260c8fb04`.
- Validation finale sur `9bd5708` : **323 tests Python réussis**, **187 tests frontend réussis (0 échec)**, workflow `KITN Veille Automatisée` réussi, contrôles HCP/statistiques/index et build racine/Astro réussis.
- Cloudflare Pages preview réussi : https://f5eb2697.kitn.pages.dev.
- Le build Worker Cloudflare était encore en cours au dernier contrôle ; il reste à confirmer séparément.
- La navigation réelle par clic n'a pas été testée dans un navigateur : le fournisseur d'automatisation a refusé de démarrer faute de solde. Aucun paiement ou rechargement n'a été effectué.


## Diagnostic visible des échecs de navigation — 29 novembre 2026

- Commit de correction : `32b04b5de7c825ce6072bd8721bb98fa91cfd54c`.
- Les deux points de capture de navigation (clic sur les espaces et historique précédent/suivant) affichent maintenant, en plus du message utilisateur, un diagnostic concis : nom de l'exception, message et étape exacte du rendu.
- Le diagnostic est aussi exposé dans `data-diagnostic`, et les attributs `data-error-name`, `data-error-message`, `data-render-stage` restent disponibles pour inspection.
- Commit de tests : `7e840b984bdabfc10a66aa1d466c4e45886f0686`.
- Validation GitHub Actions du commit `7e840b9` : **188 tests frontend réussis, 0 échec ; 323 tests Python réussis**.
- Run Tests : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/46291413675.
- Le workflow `KITN Veille Automatisée` déclenché par le commit précédent `32b04b5` était encore en cours au moment de cette note. La validation finale de ce workflow et le build Cloudflare associé restent à confirmer.
- La comparaison en lecture seule du registre et du snapshot confirme exactement 22 sources activées, 20 diagnostics, aucune ligne surnuméraire et deux identifiants absents : `alalam_ar` et `hcp_social_indicators_2026`. Snapshot horodaté `2026-11-28T16:19:02Z`. Aucun diagnostic artificiel ajouté.
- Aucun test de clic interactif réel n'a été exécuté ; le bug visuel/navigation demeure non confirmé comme résolu. La nouvelle instrumentation doit permettre de remonter son exception exacte dès qu'un utilisateur reproduit le problème sur cette prévisualisation.
- PR #22 reste ouverte et non fusionnée ; aucun déploiement production, aucune modification de `main`.


## Recette après affichage des diagnostics et responsive — 29 novembre 2026

- Commit de style : `b7859fe26bf0fcbed920244af3d32dd282c99151` — les diagnostics longs restent lisibles sur mobile (retour à la ligne forcé, largeur bornée).
- Commit de test : `e924cbbc745bec5b2e47797351390c5b1110e354` — test responsive dédié.
- Résultat du workflow Tests sur `e924cbb` : **189 tests frontend réussis, 0 échec ; 323 tests Python réussis**.
- Cloudflare Pages : succès, preview du commit https://35561b75.kitn.pages.dev.
- Cloudflare Workers Builds : succès sur le commit `e924cbb`.
- Workflow `KITN Veille Automatisée` du commit précédent `b7859fe` : validation PR réussie ; les contrôles HCP régional, HCP social 2026, RSS Al Alam arabe, snapshots national/régional, index scientifique, distribution statistique, build Vite et build Astro sont passés. Le job de collecte/mise à jour est resté volontairement ignoré (aucune collecte générale lancée).
- PR #22 : toujours ouverte, brouillon, non fusionnée ; tête confirmée `e924cbbc745bec5b2e47797351390c5b1110e354`, 116 fichiers modifiés.
- Aucune fusion, aucun changement de `main`, aucun déploiement de production, aucune suppression de données.
- **Limite restante :** la navigation n'a toujours pas été testée par de vrais clics dans un navigateur automatisé. La preview contient maintenant le diagnostic visible ; si l'erreur se reproduit, le texte après « Diagnostic » donne l'exception et l'étape exacte à corriger.


## Unification des points d'entrée de navigation — 29 novembre 2026

- Commit applicatif : `a5d0d11abbc0263a706881123d2965088f2919e1`.
- Constat : les liens de l'en-tête passaient par le gestionnaire délégué et protégé, mais les raccourcis `data-jump-space`, le logo KITN et le bouton « retour au portail » utilisaient encore des gestionnaires distincts qui modifiaient l'historique avant le rendu. Ils pouvaient donc reproduire le même défaut d'URL mise à jour / contenu non actualisé.
- Correction : les trois familles de commandes passent maintenant par le même gestionnaire délégué `[data-space-id], [data-jump-space]`, avec rendu avant `pushState`, rollback de l'état en cas d'exception et diagnostic visible. Le logo et le bouton retour utilisent désormais `data-space-id="all"`.
- Tests de non-régression supplémentaires : logo, retour au portail, raccourcis de la page d'accueil, navigation mobile et routes canoniques.
- Les premières exécutions ont exposé des assertions obsolètes liées à l'ancien mécanisme ; elles ont été adaptées au comportement centralisé. Aucun échec applicatif n'a été masqué.
- Commit de tests corrigés : `e6ce7ff8f0a6b5877cac0771d4485b9ad7cfcf73`.
- Validation frontend sur `e6ce7ff` : **190 tests réussis, 0 échec**. Validation Python : **323 tests réussis** (le job affichait encore le statut en cours au dernier contrôle malgré le résumé de succès).
- La vérification navigateur réelle demeure indispensable pour confirmer le comportement sur la prévisualisation. Aucun diagnostic runtime de clic n'a encore été fourni par une session navigateur.
- PR #22 reste ouverte, en brouillon et non fusionnée ; aucun déploiement de production, aucune modification de `main`.
