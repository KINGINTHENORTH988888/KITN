# KITN — Architecture éditoriale cible

Version : Phase B, 9 décembre 2026

## Principes
- Six espaces publics autonomes, chacun avec une adresse stable et une page d'entrée dédiée.
- Les pôles de classification documentaire restent des catégories transversales : ils ne remplacent pas les espaces.
- Les données brutes, historiques et collecteurs restent inchangés pendant cette phase.
- Les dossiers thématiques relient les ressources de plusieurs espaces sans déplacer ni dupliquer les notices sources.
- La recherche globale interroge les notices et indicateurs disponibles, puis renvoie vers leur espace d'origine.
- Les espaces publics ne donnent aucun accès aux fonctions privées d'administration ou de contribution.

## Espaces et routes principales
| Espace | Route | Mission |
|---|---|---|
| Accueil | / | Orienter vers les espaces, dossiers et sélections éditoriales |
| Maroc en chiffres | /maroc-en-chiffres | Indicateurs nationaux et séries historiques |
| Veille | /veille | Actualités, institutions et évolutions publiques |
| Études & recherche | /etudes-recherche | Publications scientifiques, auteurs et DOI |
| Bibliothèque | /bibliotheque | Rapports, documents de référence et archives |
| KITN Academy | /academy | Ressources pédagogiques, fiches de révision et préparation |

## Sous-pages prévues
### Maroc en chiffres
- /maroc-en-chiffres/indicateurs-nationaux
- /maroc-en-chiffres/regions
- /maroc-en-chiffres/economie-finances
- /maroc-en-chiffres/developpement-humain

### Veille
- /veille/actualites-institutions
- /veille/gouvernance
- /veille/securite-affaires-interieures
- /veille/relations-internationales

### Études & recherche
- /etudes-recherche/recherche-scientifique
- /etudes-recherche/auteurs
- /etudes-recherche/disciplines

### Bibliothèque
- /bibliotheque/rapports
- /bibliotheque/documents-institutionnels
- /bibliotheque/archives

### KITN Academy
- /academy/concours
- /academy/fiches-revision
- /academy/parcours
- /academy/quiz

État de réalisation au 9 décembre 2026 :
- Implémentées dans cette tranche : /maroc-en-chiffres/indicateurs-nationaux, /maroc-en-chiffres/regions, /maroc-en-chiffres/economie-finances, /maroc-en-chiffres/developpement-humain, /veille/actualites-institutions, /veille/gouvernance, /veille/securite-affaires-interieures, /veille/relations-internationales, /etudes-recherche/recherche-scientifique, /etudes-recherche/auteurs, /etudes-recherche/disciplines, /bibliotheque/rapports, /bibliotheque/documents-institutionnels et /bibliotheque/archives. Elles réutilisent les données et filtres existants, avec des URL directes et partageables. Les pages Auteurs et Domaines sont construites à partir des publications indexées.
- Les autres sous-pages restent des cibles éditoriales : elles ne sont pas déclarées publiées tant que leur contenu et leur navigation ne sont pas implémentés et vérifiés.
- Les cinq dossiers thématiques sont implémentés dans la branche Phase B ; ils restent non publiés en production tant que la PR n’est pas fusionnée.
- KITN Academy est restaurée, mais ses sous-pages pédagogiques restent volontairement en attente : le corpus actuel indexe 24 notices de concours et ne contient pas encore de collection pédagogique vérifiée suffisante. Aucun parcours ou quiz fictif n’est créé.

## Dossiers thématiques transversaux
Entrée transversale : /dossiers. Les cinq premiers dossiers sont publiés dans la branche Phase B :
- /dossiers/marche-du-travail
- /dossiers/finances-publiques
- /dossiers/regionalisation-avancee
- /dossiers/gouvernance-territoriale
- /dossiers/securite-prevention

Chaque dossier dispose d'une synthèse éditoriale bilingue, d'une question de lecture, de compteurs calculés depuis l'index, de liens vers des indicateurs explicitement sélectionnés et de ressources regroupées par espace. Les ressources restent dans leurs fiches d'origine ; aucun contenu source n'est copié ni modifié. Les rapprochements documentaires sont indicatifs et filtrent les dates futures/anormales.

Un dossier KITN possède une page partageable et relie, sans recopier les sources :
1. une synthèse éditoriale KITN ;
2. les indicateurs pertinents ;
3. les actualités et décisions publiques ;
4. les études scientifiques ;
5. les rapports et documents de référence ;
6. les ressources pédagogiques utiles, le cas échéant.

Premiers dossiers proposés : marché du travail, finances publiques, régionalisation avancée, gouvernance territoriale, sécurité et prévention.

## Recherche globale
La recherche globale reste accessible depuis l'accueil et les espaces. Elle doit interroger titres, résumés, auteurs, institutions, mots-clés, DOI, références et indicateurs statistiques. Chaque résultat indique son espace d'origine et ouvre sa fiche ou sa page dédiée.

## Règles de navigation
- Les liens principaux ouvrent les six espaces.
- Les sous-rubriques sont de vrais liens partageables, pas seulement des filtres visuels.
- Les menus fonctionnent au clavier, au clic et au toucher ; le survol est un raccourci de bureau, jamais l'unique moyen d'accès.
- Les routes inconnues ne doivent pas afficher silencieusement l'accueil si une page 404 dédiée peut être fournie.
- Les pages françaises et arabes partagent la même architecture et respectent le sens RTL.
- Les redirections historiques ne doivent pas détourner /academy vers /bibliotheque.

## Correctifs de vérification — 10 décembre 2026
- La sous-page /bibliotheque/archives filtre les notices dont le statut de validation est exactement « archive » ; elle ne se limite plus à trier toute la Bibliothèque par date.
- Les dossiers affichent toutes les notices rapprochées, sans plafond arbitraire de quatre éléments par espace.
- Les notices « a_verifier » et « archive » portent un libellé explicite en français et en arabe.
- Les routes publiques inconnues affichent une page introuvable bilingue au lieu de retomber silencieusement sur l'accueil. Cette page est gérée côté client dans l'application Vite.
- La branche Phase B intègre le dernier rafraîchissement de données de main du 9 décembre 2026 (index, statistiques nationales et régionales), sans modification des collecteurs.
