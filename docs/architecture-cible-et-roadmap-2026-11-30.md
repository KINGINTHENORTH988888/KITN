# KITN — Architecture cible et feuille de route

Date : 30 novembre 2026  
Statut : proposition technique de référence — aucune infrastructure nouvelle n'est encore déployée.

## 1. Principes non négociables

- KITN est une plateforme indépendante, sans affiliation institutionnelle implicite.
- L'espace public ne montre jamais les journaux d'erreur, états HTTP, files de modération ou détails internes des collectes.
- L'administration est protégée côté serveur. Masquer un bouton ou une route dans le JavaScript public ne constitue pas une protection.
- Aucune donnée absente n'est inventée ; aucune série historique n'est remplacée sans provenance.
- Les articles de presse sont présentés sous forme de notices, résumés éditoriaux et courts extraits autorisés. Le texte intégral reste chez l'éditeur sauf licence ou accès ouvert autorisant sa republication.
- Pas d'API de traduction, d'IA ou de stockage payant obligatoire. Les contenus traduits doivent être relus ; une langue originale doit être explicitement signalée lorsqu'une traduction validée n'existe pas.
- La branche `main` et le site de production restent intacts jusqu'à validation explicite.

## 2. Architecture proposée

### Couche publique

- Application Vite actuelle, déployée sur Cloudflare Pages et accessible via `kitn.pages.dev`.
- Cinq espaces de contenu : Actualité & veille, Études & recherche, Maroc en chiffres, Bibliothèque, Concours & opportunités.
- Cartes éditoriales compactes, recherche simple, filtres utiles au public, pages de lecture internes et sources originales clairement créditées.
- Les fichiers JSON statiques actuels restent un mécanisme de secours et un moyen simple de servir rapidement les données publiques.
- Une API publique Cloudflare Pages Functions pourra servir les contenus publiés depuis D1 avec cache HTTP, sans exposer les tables d'administration.

### Couche données et automatisation

- GitHub Actions conserve la planification des collectes et l'exécution du pipeline Python existant.
- Le registre des sources reste versionné dans `data/sources.json` afin que les modifications soient auditées.
- Les collecteurs RSS/Atom, HTML et API officielles normalisent les notices dans un schéma commun.
- Les résultats passent par dédoublonnage, contrôle de date, validation de provenance, classification thématique et score de pertinence.
- Une notice détectée n'est pas automatiquement une notice publiable : les contenus incertains vont dans une file de revue.
- Un endpoint d'ingestion privé Pages Functions, protégé par un secret GitHub Actions, pourra écrire les lots validés ou à vérifier dans D1.
- D1 conserve les notices, versions, décisions éditoriales, historiques de collecte et événements d'erreur. Les fichiers statiques peuvent être générés depuis les seules notices publiées.

### Administration privée

- Routes dédiées `/admin` et `/api/admin/*`, avec contrôle d'accès effectué à chaque requête côté serveur.
- Authentification à compte unique pour le propriétaire, mot de passe stocké uniquement sous forme de hash dans un secret Cloudflare, secret de signature de session distinct.
- Session signée côté serveur, cookie `HttpOnly; Secure; SameSite=Strict`, expiration courte, protection CSRF, limitation des tentatives de connexion et journalisation des actions.
- Aucun secret, mot de passe, token d'ingestion ou droit administrateur dans les bundles JavaScript publics.
- Les actions de publication, rejet, correction ou suppression logique sont auditées ; les suppressions définitives sont évitées par défaut.
- La configuration des bindings D1 et secrets Cloudflare doit être réalisée dans les paramètres du projet, jamais committée dans Git.

## 3. Modèle de données minimal

### `content_items`

- identifiant stable, source et identifiant externe ;
- type : presse, étude scientifique, rapport, texte juridique, concours, ressource ;
- titre original, langue originale, titre FR validé, titre AR validé ;
- résumé original, résumé FR validé, résumé AR validé ;
- extrait court autorisé, auteur, éditeur, date de publication ;
- URL originale, DOI, PDF ouvert éventuel, licence et droits ;
- mots-clés, espace, thèmes, score de pertinence ;
- statut éditorial : `detected`, `review`, `published`, `rejected`, `archived` ;
- date de collecte, date de mise à jour et provenance.

### `source_runs` et `source_events`

- début/fin, source, statut, compteurs découverts/acceptés/rejetés ;
- diagnostic technique détaillé, conservé uniquement dans l'administration ;
- code HTTP, message d'erreur normalisé, prochaine tentative ;
- historique immuable des exécutions pour expliquer une baisse de volume.

### `statistics_series` et `statistics_observations`

- code d'indicateur, source, définition, unité, périodicité ;
- période d'observation, valeur, statut de qualité, date de publication source ;
- date de collecte séparée de la période statistique ;
- historique conservé, avec règles spécifiques pour les ruptures méthodologiques.

### `competitions`

- source officielle, URL et identifiant de l'annonce ;
- administration, intitulé, grade/échelle, postes, diplôme, spécialité ;
- dates limites, date d'épreuve, lieu, avis PDF ;
- état : ouvert, bientôt clôturé, expiré, annulé, à vérifier ;
- chaque champ absent reste explicitement inconnu, jamais inféré.

## 4. Politique éditoriale et langues

- En français, la page d'accueil et les cartes privilégient les notices avec titre et résumé français validés.
- En l'absence de traduction vérifiée, afficher un badge clair « Original en anglais/arabe » et ne pas présenter une traduction automatique comme un texte éditorial fiable.
- Une file de traduction permet de compléter progressivement les titres et résumés des notices les plus pertinentes.
- En arabe, même logique avec champs validés et interface RTL.
- Les contenus non traduits ne sont pas supprimés de la base ; ils restent accessibles via la langue originale.
- Les résumés sont reformulés, concis et attribués. Aucun article intégral protégé n'est copié.

## 5. Politique des sources

### HCP — priorité statistique

Priorité aux publications et tableaux quantitatifs du HCP : emploi, chômage, population, pauvreté, prix, éducation, santé, conditions de vie, enquêtes et données régionales. Chaque série doit conserver la période, l'unité, la définition et la méthodologie.

### Bank Al-Maghrib — sélection ciblée

Espace dédié limité aux indicateurs essentiels : taux directeur, inflation, décisions de politique monétaire, croissance et prévisions, crédit, réserves de change, dirham et rapports de conjoncture. Ne pas multiplier les collecteurs si les données officielles ne sont pas accessibles de manière stable.

### Presse et veille

Cible à terme : 10 à 20 médias réellement actifs, après test des flux et vérification des droits. Priorité aux flux RSS/Atom officiels, puis aux pages publiques lorsque les conditions d'accès le permettent. Les filtres doivent exclure sport, people, météo, faits divers non pertinents et contenus promotionnels. Les thèmes prioritaires sont politique publique, institutions, économie, finances publiques, emploi, sécurité, législation, réformes et relations internationales.

### Concours

Emploi Public est la source pivot. Les sites des administrations et établissements publics servent à confirmer les avis, PDF et conditions. Une annonce ne devient « ouverte » qu'après validation de sa date limite et de son lien officiel.

## 6. Déploiement sans coût obligatoire

- Cloudflare Pages pour l'application et les Pages Functions.
- Cloudflare D1 pour les données dynamiques de l'administration, dans les quotas gratuits disponibles.
- GitHub Actions pour les tâches planifiées et les tests, dans les quotas gratuits du compte.
- Pas de stockage R2 nécessaire au départ : les PDF restent chez les organismes éditeurs et sont ouverts depuis leur URL officielle.
- Pas de service externe payant requis pour la recherche, la traduction ou l'IA.
- Avant activation de D1, vérifier les quotas du plan Cloudflare réellement associé au compte et configurer une alerte de consommation si disponible.

## 7. Phasage de livraison

### Phase A — Expérience publique
- identité indépendante, accueil, navigation et pied de page ;
- disparition des diagnostics techniques et des contrôles d'administration ;
- fiches compactes, lecture interne, recherche et responsive ;
- cohérence FR/AR et états vides/chargement/erreur.

### Phase B — Qualité éditoriale
- filtrage thématique plus strict et dédoublonnage multi-sources ;
- sélection de 10 à 20 flux réellement testés ;
- résumé interne, extrait limité et attribution claire ;
- file de traduction validée et badges de langue ;
- études classées selon leur utilité pour les concours et politiques publiques.

### Phase C — Données et opportunités
- HCP en source statistique prioritaire, historique et dates correctement séparées ;
- espace BAM ciblé ;
- collecte officielle des concours, échéances et documents ;
- détection des liens morts et des doublons.

### Phase D — Administration sécurisée
- D1, Pages Functions, authentification et autorisations serveur ;
- modération des notices, corrections, publications et archivage ;
- état des sources, exécutions, erreurs, relance et historique ;
- export de sauvegarde et audit des actions.

### Phase E — Recette et mise en production
- tests unitaires Python et frontend ;
- tests d'intégration API/D1 et authentification ;
- vérification desktop, tablette, mobile 360/390 px et arabe RTL ;
- contrôle de toutes les routes, liens, lecteurs PDF, sources et échéances ;
- preview Cloudflare testée par l'utilisateur ;
- fusion et production uniquement après accord explicite.

## 8. Critères de fin

KITN n'est considérée comme prête que si :
1. les cinq espaces affichent des contenus utiles et correctement classés ;
2. aucune erreur ou donnée de maintenance n'est exposée au public ;
3. les langues sont cohérentes et les contenus non traduits identifiés ;
4. chaque chiffre et chaque avis de concours renvoie à une provenance vérifiable ;
5. les collectes planifiées sont observables dans l'administration et leurs échecs n'altèrent pas les données précédentes ;
6. l'administration est inaccessible sans authentification serveur valide ;
7. les tests et la recette visuelle de la version preview sont concluants ;
8. la production n'est modifiée qu'après validation.


## 9. Organisation de l'information et navigation — chantier prioritaire

### Diagnostic vérifié de la version réellement déployée

Le dépôt distingue deux interfaces qu'il ne faut pas confondre :

- **Application active :** Vite à la racine du dépôt (`index.html`, `src/`, `package.json`), publiée sur Cloudflare Pages `kitn.pages.dev`. C'est cette application qui constitue la référence pour la recette publique et la validation utilisateur.
- **Prototype expérimental :** Astro dans `web/`, distinct de l'application active et non construit par le workflow principal décrit dans le README. Les routes Astro `/etudes-recherche` et `/maroc-en-chiffres` existent dans ce prototype, mais leur présence ne signifie pas qu'elles sont déployées sur le site Pages.

La navigation et les espaces doivent donc être validés dans l'application Vite active. Les modifications du prototype Astro ne sont pas comptabilisées comme des fonctionnalités livrées au site public tant que le choix de déploiement n'a pas été explicitement effectué.

### Architecture de navigation cible

1. **Accueil** — orientation vers les espaces et les contenus utiles, sans compteurs techniques de collecte.
2. **Veille** — actualités, signaux et publications stratégiques liés au Maroc, avec recherche et filtres éditoriaux.
3. **Études & recherche** — publications scientifiques, auteurs et DOI, en respectant la langue originale lorsque la traduction n'est pas validée.
4. **Maroc en chiffres** — indicateurs nationaux et régionaux, périodes d'observation, unités, sources et méthodologies.
5. **Bibliothèque** — rapports et documents de référence organisés par domaines, avec accès aux fiches et sources originales.
6. **Concours & opportunités** — avis officiels, diplômes, spécialités, échéances et liens de candidature ; les champs inconnus restent inconnus.
7. **Favoris** — accès utilitaire secondaire, sans concurrencer les espaces de contenu.

### Règles UX à appliquer

- Le menu principal privilégie les cinq espaces de contenu ; Favoris reste un accès utilitaire secondaire.
- Aucun lien ne doit pointer vers une route inexistante ou une page qui ne présente pas réellement la fonction annoncée.
- Les intitulés doivent être courts, compréhensibles et cohérents en français et en arabe ; l'ordre des éléments doit rester identique en RTL.
- L'accueil propose des chemins directs par intention : s'informer, consulter les concours, explorer les chiffres, rechercher un document.
- Les pages longues gardent une hiérarchie constante : titre et promesse, recherche/filtres, contenu principal, état vide explicite, sources et méthode lorsque nécessaire.
- Les diagnostics de collecte, codes HTTP, compteurs d'exécution et erreurs internes restent dans les outils privés, jamais dans l'espace public.
- Sur mobile, la navigation reste accessible, les filtres ne débordent pas et les actions prioritaires restent visibles.
- Chaque page fournit un titre unique, un état actif de navigation, un titre principal unique et une structure de titres logique.

### Ordre d'exécution

**Étape 1 — recette de l'application active :** contrôler les six espaces Vite, les URL directes, la navigation clavier, les liens internes et les états vides sur la preview Cloudflare Pages.

**Étape 2 — cohérence fonctionnelle :** corriger les écarts de contenu ou de navigation dans `src/` et `public/`, qui alimentent réellement le site Pages. Ne pas dupliquer une fonctionnalité dans `web/` sans décision d'architecture.

**Étape 3 — recette bilingue et responsive :** vérifier les parcours Accueil → Veille → Fiche, Accueil → Concours, Accueil → Bibliothèque → Fiche, ainsi que les vues Études & recherche et Maroc en chiffres ; tester FR, AR/RTL, clavier et mobile.

Le prototype Astro reste isolé tant que son rôle et son mode de déploiement ne sont pas validés. Aucune modification de production n'est autorisée par ce plan ; toute fusion ou publication de production nécessite une validation explicite.
