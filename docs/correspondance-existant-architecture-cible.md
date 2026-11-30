# KITN — Correspondance entre l'existant et l'architecture cible

> **Version réconciliée — 30 novembre 2026.** Ce document remplace la version du 27 novembre, qui décrivait encore une Academy pédagogique. Le périmètre actuel ne comporte aucun parcours de préparation, cours, fiche de révision ou QCM DGSN/IRAT/Administrateur.

## 1. Règle générale

La refonte déplace les fonctionnalités utiles sans perdre les données, identifiants, sources, URL canoniques ni historiques. Chaque migration doit être accompagnée d'un contrôle de non-régression. Les données générées ne sont jamais modifiées artificiellement pour satisfaire un test.

## 2. Correspondance des espaces publics

| Espace public | Contenu et responsabilités |
|---|---|
| Accueil | Orientation, recherche globale et sélection limitée de contenus vérifiés. |
| Maroc en chiffres | Indicateurs nationaux, séries historiques, comparaisons régionales, définitions, unités, périodes et sources. |
| Veille | Actualités et suivi institutionnel, classés par domaines et institutions. |
| Études & recherche | Publications scientifiques, auteurs, disciplines, années, résumés et DOI. |
| Bibliothèque | Rapports et documents institutionnels, notices, archives et liens vers les originaux. |
| Concours & opportunités | Veille des avis officiels de recrutement, conditions, correspondance informative avec le profil, échéances et liens directs de candidature. |

Les six pôles de classement sont transversaux ; ils ne remplacent pas les six espaces de navigation.

## 3. Concours & opportunités — périmètre obligatoire

La source prioritaire est Emploi Public Maroc. Chaque annonce retenue doit être ouverte sur sa page officielle et ses pièces jointes examinées lorsqu'elles existent.

Champs à extraire lorsque publiés : intitulé exact, administration, grade/cadre, échelle, nombre de postes, diplôme, spécialité, conditions, âge, date limite, date du concours, code et documents officiels.

La qualification doit distinguer :
- **Correspondance forte** : les exigences essentielles publiées correspondent aux diplômes et spécialités du profil de référence ;
- **À vérifier** : une information essentielle manque, est ambiguë ou nécessite une lecture humaine ;
- **Hors profil** : une condition publiée exclut clairement le profil.

Les mots-clés ne constituent jamais une preuve d'éligibilité. L'interface doit rappeler qu'il s'agit d'une présélection informative, pas d'une garantie juridique. Les annonces ambiguës ne sont pas promues en correspondance forte.

Priorités de veille : Administrateur 2e grade / Échelle 11, IRAT et Commissaire DGSN, ainsi que tout autre concours réellement compatible avec Licence en Gestion + Master MSMCE. Les intitulés DGSN et IRAT désignent uniquement des avis officiels de recrutement, jamais des parcours pédagogiques.

## 4. Contrats de données à préserver

### Index documentaire
Conserver les identifiants stables, titres, sources, URL canoniques, DOI, type documentaire, espace, pôle, langue, date de publication et son statut, date de collecte, date de mise à jour, résumé disponible et statut de validation.

### Séries statistiques
Conserver le code indicateur, libellés FR/AR, définition, unité, échelle, fréquence, catégorie, source institutionnelle, URL de provenance, observations historiques, dernière période observée, date de collecte, fraîcheur, statut de validation et notes méthodologiques.

Une observation ne doit pas être comparée à une autre sans vérifier la comparabilité des définitions, unités, périodes et périmètres géographiques.

### Avis de recrutement
Conserver l'identifiant/code officiel, l'URL de détail, les PDF, les champs extraits, la date de dernière vérification, le statut d'extraction, les raisons de correspondance, les éléments incertains et l'historique des changements de l'avis.

## 5. Fonctionnalités transversales

- Recherche globale avec normalisation des accents et prise en charge FR/AR.
- Filtres et pagination propres à chaque espace.
- Favoris locaux clairement identifiés comme locaux et exportables.
- Navigation par URL, retour/précédent navigateur et liens directs.
- Affichage des sources et de la date de mise à jour.
- Contrôle des dates futures, des doublons et des liens morts.
- Respect des licences : ne pas reproduire un texte intégral sans droit ; renvoyer vers la source lorsque nécessaire.

## 6. Administration et contributions

Les outils de pilotage, diagnostics de sources, import/export de maintenance et opérations éditoriales ne sont pas des espaces publics. Les contributions publiques éventuelles doivent rester en attente de modération. Aucune opération sensible ne doit être exposée sans authentification, rôles et journalisation.

## 7. Migration sans rupture

1. Stabiliser les contrats de données et les identifiants.
2. Tester les vrais fichiers issus des collecteurs.
3. Construire une couche de lecture commune.
4. Déployer les espaces dédiés en prévisualisation.
5. Comparer les identifiants, DOI, codes d'indicateurs, observations, URL et avis officiels avant/après.
6. Tester desktop, mobile, FR/AR RTL, clavier et accessibilité.
7. Vérifier les liens et les sources officielles.
8. Préparer une sauvegarde et un rollback.
9. Fusionner ou publier uniquement après recette et autorisation explicite.

## 8. Contrôles de non-régression

Avant chaque migration, comparer :
- le nombre de notices et leur répartition par espace ;
- l'ensemble des identifiants, DOI et URL canoniques ;
- les codes d'indicateurs et le nombre d'observations par série ;
- les unités, périodes, sources et valeurs manquantes ;
- les avis de recrutement, pièces jointes, échéances et statuts de correspondance ;
- les favoris/exportations locales lorsque leur migration est concernée ;
- les libellés, langues, filtres, liens directs et retours navigateur.

Une différence n'est pas automatiquement une erreur, mais elle doit être expliquée et documentée avant de poursuivre.

## 9. Statut des anciens contenus Academy

Les anciennes données et pages pédagogiques peuvent rester dans l'historique Git à des fins d'archive. Elles ne sont pas chargées dans l'interface publique et ne font plus partie de la feuille de route de livraison. L'identifiant technique historique `academy` est conservé temporairement dans le code pour limiter le risque de migration, tandis que la route publique est désormais `/concours-opportunites`. L'ancienne URL `/academy` redirige vers la nouvelle route.
