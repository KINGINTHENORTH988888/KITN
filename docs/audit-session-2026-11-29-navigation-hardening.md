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
