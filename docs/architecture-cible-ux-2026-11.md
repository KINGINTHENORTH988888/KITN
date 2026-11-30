# KITN — Architecture cible et refonte UX

> Document de conception évolutif — première implémentation UI en cours. Il ne vaut pas validation définitive de l'architecture.

## 1. Principe directeur

KITN est une plateforme de connaissance sur le Maroc. L'interface doit rester sobre et lumineuse tandis que la profondeur fonctionnelle se trouve dans les espaces dédiés. L'accueil oriente ; il ne cherche pas à tout afficher.

## 2. Navigation principale

L'en-tête public comporte six entrées, sans afficher les outils internes d'administration :

1. **Accueil** — présentation de KITN, accès aux espaces et une sélection limitée de publications.
2. **Maroc en chiffres** — pilier statistique : indicateurs nationaux, économie et finances publiques, société et développement humain, données régionales, séries historiques, comparaisons, graphiques et méthodologies.
3. **Veille** — actualités et suivi institutionnel, classés par domaines et par institutions.
4. **Études & recherche** — publications scientifiques, études sectorielles, auteurs, disciplines, années et DOI.
5. **Bibliothèque** — rapports, documents institutionnels, textes de référence, ressources téléchargeables et notices documentaires.
6. **Concours & opportunités** — veille de recrutement ciblée, avis officiels Emploi Public, conditions, correspondance avec le profil, échéances et liens de candidature.

Les menus déroulants donnent accès à des sous-espaces utiles sans multiplier les liens dans l'en-tête. Le menu mobile reprend la même hiérarchie sous forme verticale.

## 3. Domaines de classement transversaux

Les six pôles servent à classer les ressources, pas à remplacer les espaces de navigation :

- institutions_gouvernance
- economie_finances_publiques
- societe_developpement_humain
- relations_internationales_geopolitique
- securite_affaires_interieures
- recherche_scientifique

Un même domaine peut alimenter plusieurs espaces. Exemple : une publication du HCP relève du pôle « société & développement humain » et peut apparaître dans « Maroc en chiffres », « Veille » ou « Bibliothèque » selon sa nature.

## 4. Rôle des fonctions techniques existantes

| Fonction existante | Destination UX |
|---|---|
| Collecte multi-sources et index de publications | Veille, Études & recherche, Bibliothèque |
| Statistiques nationales World Bank / institutions | Maroc en chiffres |
| Séries régionales HCP | Maroc en chiffres > Comparaison régionale |
| Santé des sources et contrôles | Espace interne de pilotage, pas dans le menu public |
| Contributions manuelles | Outil éditorial privé, pas une rubrique publique |
| Favoris et recherche documentaire | Fonctionnalités transversales |
| Avis officiels de recrutement et qualification personnalisée | Concours & opportunités |

## 5. Identité visuelle

- Fond principal blanc ou blanc cassé très léger.
- Texte bleu nuit / anthracite pour le contraste.
- Bleu institutionnel comme couleur de structure.
- Vert pétrole discret pour les actions et données positives.
- Ambre réservé aux alertes ou aux éléments à vérifier.
- Couleurs secondaires limitées et cohérentes par espace.
- Typographie sans empattement lisible, titres courts, paragraphes aérés, largeur de lecture maîtrisée.
- Cartes éditoriales sobres ; éviter les tableaux de bord surchargés sur l'accueil.

## 6. Accueil

L'accueil doit contenir uniquement : une promesse claire et courte ; un accès visible à la recherche globale ; six accès aux espaces ; trois publications ou informations mises en avant au maximum ; éventuellement quelques indicateurs vérifiés et datés, uniquement s'ils apportent une vraie valeur.

Les QCM, grands tableaux statistiques, filtres avancés et listes complètes restent dans leurs espaces respectifs.

## 7. Pages internes

Chaque espace dispose de son propre titre, d'une introduction brève, de ses outils et de ses filtres. La première implémentation utilise des URL propres (`/maroc-en-chiffres`, `/veille`, `/etudes-recherche`, `/bibliotheque`, `/concours-opportunites`) avec retour navigateur et fallback Cloudflare Pages. L'application reste techniquement une SPA Vite : les vues sont distinctes et adressables, mais ce ne sont pas encore des documents HTML autonomes.

Les publications mises en avant depuis l'accueil ouvrent désormais une page de lecture interne (`/publication/<id>`), avec métadonnées, résumé disponible, éventuelle analyse, citation et liens vers la source/DOI/PDF. Le texte intégral n'est pas inventé ni aspiré automatiquement : il ne sera reproduit que lorsque les droits ou la licence le permettent ; sinon KITN affiche une synthèse ou le résumé disponible et renvoie vers la source.

## 8. Administration et contributions

Ces fonctions ne sont pas des espaces publics. L'administration sert au pilotage technique et à la qualité des sources/données. Les contributions servent à saisir ou enrichir des ressources. Elles doivent être déplacées vers un espace éditorial privé ou un outil de gestion, protégées par authentification avant toute ouverture publique.

## 9. Séquence d'implémentation

1. Navigation par espaces, URL propres et accueil allégé (première version implémentée sur la branche de travail).
2. Pages internes avec sous-navigation et filtres spécifiques.
3. Pages de lecture des publications et règles de droits.
4. Refonte visuelle détaillée de Maroc en chiffres.
5. Intégration de la bibliothèque et de Concours & opportunités.
6. Tests desktop/mobile, français/arabe RTL, accessibilité, performance et non-régression.
7. Publication uniquement après revue du rendu et validation des données.

## 10. État et limites

Cette architecture est une proposition de travail. L'interface existante est une application Vite avec rendu côté client ; la première étape transforme la navigation et la composition des vues sans remplacer le pipeline de collecte. La migration vers de véritables routes multi-pages côté serveur pourra être envisagée après stabilisation, si elle apporte un bénéfice réel.

## 11. Décision produit — concours de recrutement ciblés (29 novembre 2026)

Cette section remplace l'ancienne interprétation « parcours de préparation DGSN / IRAT / Administrateur ». **KITN ne doit pas afficher de parcours pédagogiques DGSN ou IRAT, ni de cours, fiches de révision ou QCM associés à ces concours.** Les noms DGSN et IRAT sont conservés uniquement comme catégories possibles d'avis officiels de recrutement.

### Objectif de la rubrique

Créer une rubrique publique de veille intitulée **« Concours & opportunités »** (ou « Concours de recrutement »), alimentée prioritairement par les annonces officielles d'Emploi Public Maroc. Sa mission est de détecter, filtrer et publier les concours qui correspondent réellement au profil et aux objectifs professionnels du propriétaire du projet, et non de reproduire toutes les annonces du portail.

### Cibles prioritaires de pertinence

- **Administrateur 2e grade / Échelle 11** : priorité élevée, notamment lorsque les conditions de diplôme et de spécialité sont compatibles avec une Licence en gestion et un Master en Marketing stratégique et Management commercial et d'entreprise (MSMCE).
- **IRAT** : publier uniquement les avis de recrutement/concours officiels de l'Institut royal de l'administration territoriale lorsqu'ils correspondent aux conditions du profil. Aucun parcours de préparation IRAT.
- **Commissaire de police / DGSN** : publier uniquement les avis officiels de recrutement de commissaires lorsque l'annonce et les conditions correspondent au profil. Aucun parcours de préparation DGSN.
- **Autres concours Échelle 11 / Administrateur** : acceptés si les diplômes, spécialités et conditions sont compatibles, même si le titre du concours ne reprend pas exactement les mots-clés prioritaires.

### Règles de décision — ne pas confondre détection et pertinence

1. Détecter les nouvelles annonces à partir des pages officielles d'Emploi Public, puis ouvrir la page de détail officielle de chaque annonce.
2. Extraire au minimum : intitulé exact, administration organisatrice, grade/cadre, échelle si indiquée, nombre de postes, diplôme(s), spécialité(s), conditions d'accès, âge si indiqué, date limite, date du concours, code et documents joints.
3. Évaluer la compatibilité à partir des conditions réellement publiées : niveau de diplôme, spécialité exigée, équivalences explicitement admises et autres critères d'éligibilité. La simple présence des mots « Maroc », « administrateur », « ministère » ou « concours » ne suffit jamais.
4. Classer chaque annonce : **Correspondance forte**, **À vérifier** (information manquante ou formulation ambiguë) ou **Hors profil**. Les annonces « Hors profil » ne sont pas publiées dans le flux principal.
5. Ne jamais affirmer qu'une candidature est éligible si une condition essentielle n'est pas vérifiée. Afficher clairement les critères manquants ou à confirmer.
6. Dédupliquer par identifiant/code officiel et URL canonique ; mettre à jour une annonce existante si l'administration modifie ses dates ou documents ; conserver l'historique des changements.
7. Afficher la date de détection et la date de dernière vérification. Les concours expirés passent dans les archives et ne sont plus présentés comme ouverts.
8. Chaque fiche renvoie vers la page de détail officielle d'Emploi Public et, lorsqu'il existe, vers l'arrêté/PDF officiel. Ne jamais fabriquer une URL ni remplacer le lien de détail par la page d'accueil.
9. En cas d'échec de collecte, d'absence de données ou de page inaccessible, afficher l'état « non vérifié » en interne ; ne pas inventer les informations manquantes.
10. La publication automatique doit rester limitée aux correspondances fortes ; les cas ambigus attendent une validation éditoriale.

### Présentation attendue d'une fiche

- Intitulé et administration organisatrice.
- Grade / cadre / échelle.
- Nombre de postes.
- Diplômes et spécialités demandés, avec comparaison lisible aux diplômes du profil.
- Autres conditions importantes (âge, statut, expérience, équivalence), sans omission.
- Date limite et date du concours, avec état ouvert / bientôt clôturé / expiré.
- Badge de pertinence et justification factuelle courte.
- Liens officiels vers l'annonce détaillée et les documents de candidature.

Filtres souhaités : Échelle 11, Administrateur, IRAT, Commissaire DGSN, correspondance forte, à vérifier, candidatures ouvertes et archives.

### Conséquence sur KITN Academy et les données existantes

- Retirer de l'interface publique les trois onglets/parcours pédagogiques actuels DGSN, IRAT et concours administratifs génériques, ainsi que leur tableau de progression, leurs cours et leurs QCM.
- Ne pas supprimer immédiatement les données historiques de préparation : les conserver hors de l'interface publique pendant la migration, afin d'éviter toute perte irréversible.
- Réutiliser le collecteur Emploi Public existant comme point de départ, mais ajouter une vraie étape de qualification personnalisée avant l'indexation/publication.
- La rubrique de concours est un service de veille de recrutement, pas une Academy de préparation.
- Cette décision produit prévaut sur les formulations plus anciennes de ce document qui décrivent KITN Academy comme un espace de parcours/QCM DGSN ou IRAT.


### Implémentation engagée sur la branche d'audit

- La navigation française et arabe présente désormais « Concours & opportunités » / « مباريات وفرص التوظيف » à la place de KITN Academy.
- La vue publique a été remplacée par un flux de concours, une recherche textuelle et des filtres de correspondance, d'échéance, d'Administrateur Échelle 11, d'IRAT et de Commissaire DGSN. Les anciens QCM et parcours ne sont plus rendus dans cette vue.
- Le collecteur Emploi Public enrichit chaque avis officiel avec administration, grade, nombre de postes, diplôme, spécialité, conditions, âge, dates, code et liens officiels lorsqu'ils sont présents dans la page.
- Un moteur conservateur classe les annonces en « correspondance_forte », « a_verifier » ou « hors_profil ». Les concours génériques non ciblés sont exclus du flux. L'absence d'une information essentielle conduit à « a_verifier », jamais à une éligibilité supposée.
- La correspondance n'est jamais présentée comme une décision juridique d'éligibilité. La fiche conserve le lien de détail Emploi Public et le document officiel lorsqu'il est extrait.
- Les métadonnées de concours sont intégrées au fingerprint et à la fusion des notices, afin qu'une mise à jour de diplôme, de spécialité ou de délai ne soit pas perdue lors d'une collecte ultérieure.
- Les données historiques de l'ancienne Academy sont conservées dans le dépôt, mais son chargement public a été désactivé pour éviter une suppression irréversible pendant la migration.

**Validation restante :** les tests unitaires ajoutés couvrent la qualification, l'extraction HTML et la persistance des métadonnées. Ils doivent encore être exécutés par GitHub Actions sur le dernier SHA. Aucune collecte Emploi Public en direct n'a été déclenchée pendant cette modification ; le contenu réel affiché dépendra de la prochaine collecte autorisée du pipeline.


### Règle de publication publique renforcée

Seules les annonces classées « correspondance_forte » apparaissent dans le flux public. Les annonces « à vérifier » restent dans l'index de travail et ne sont pas publiées tant qu'une validation éditoriale n'a pas levé l'ambiguïté. Les annonces « hors profil » sont exclues du flux. Cette règle s'applique aux deux interfaces présentes dans le dépôt : l'application Vite (src/) et le site Astro (web/).
