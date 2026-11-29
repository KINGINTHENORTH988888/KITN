# KITN — Enrichissement visuel des espaces

Date : 29 novembre 2026  
Branche : `audit/kitn-quality-review-2026-11`  
Périmètre : application Vite racine (`src/main.js`, `src/style.css`)

## Intention de design

Ajouter une photographie contextuelle discrète à l'accueil et aux pages d'espaces pour rendre KITN plus accueillant sans transformer l'interface documentaire en site éditorial surchargé. Les photos sont des repères visuels : elles ne remplacent ni les données, ni les graphiques, ni les sources.

## Intégration réalisée

- Accueil : **Bab Boujloud à Fès**, pour ancrer visuellement KITN dans la ville de l'utilisateur.
- Maroc en chiffres : paysage des montagnes de l'Atlas, pour évoquer la diversité territoriale.
- Actualité & veille : **Tour Hassan à Rabat**, conservée comme repère de la capitale et des institutions.
- Études & recherche : scène de lecture et de travail documentaire.
- Bibliothèque : salle de lecture et rayonnages.
- Concours & opportunités / Academy : photographie du Parlement marocain, en cohérence avec les institutions publiques.

Les pages d'espaces affichent la photographie dans l'en-tête existant, sans ajouter une deuxième grande section ni déplacer les outils de recherche.

## Sources et crédits des images

1. Tour Hassan — Hassan Bouamoud, Pexels, licence Pexels Free : https://www.pexels.com/photo/hassan-tower-in-rabat-morocco-with-architectural-details-35839272/
2. Montagnes de l'Atlas — pierre matile, Pexels, licence Pexels Free : https://www.pexels.com/photo/breathtaking-landscape-of-the-atlas-mountains-morocco-37401852/
3. Parlement marocain — Fernando Pascullo, Wikimedia Commons, CC BY-SA 4.0 : https://commons.wikimedia.org/wiki/File:Moroccan_Parliament_Building.jpg
4. Lecture et étude — Tima Miroshnichenko, Pexels, licence Pexels Free : https://www.pexels.com/photo/a-man-reading-a-book-in-the-library-6550123/
5. Salle de lecture — Titchenko Valeria, Pexels, licence Pexels Free : https://www.pexels.com/photo/reading-room-in-library-17428653/

Pour la photographie Wikimedia, l'interface affiche l'auteur, un lien vers la page du fichier et un lien explicite vers la licence CC BY-SA 4.0. Les images Pexels renvoient vers leurs pages d'origine et affichent le crédit du photographe.

## Qualité d'interface

- Images de contenu avec textes alternatifs français et arabe.
- Chargement différé pour les photos des espaces ; priorité de chargement pour la photo hero.
- Recadrage `object-fit: cover`, ratio paysage et coins arrondis cohérents.
- Légendes et crédits lisibles sur dégradé, sans recouvrir les titres ou les commandes.
- Mise en page responsive : photo latérale sur grand écran, empilée sous le titre sur mobile.
- Aucun changement au moteur de recherche, aux filtres, aux données statistiques ou au pipeline.

## Limites et validation restante

- Les images sont chargées depuis Pexels et Wikimedia Commons ; elles ne sont pas encore auto-hébergées dans `public/`. La disponibilité dépend donc de ces hébergeurs et du réseau du visiteur.
- Le build Vite racine et les tests frontend sont maintenant confirmés verts dans la CI de la PR (174 tests frontend, 0 échec) sur la tête contrôlée du 29 novembre 2026.
- La recette visuelle interactive desktop/mobile et RTL arabe reste non effectuée : le navigateur automatisé n'a pas pu démarrer faute de solde disponible pour ce service. Aucun crédit ni achat n'a été ajouté.
- Les URLs directes des images et les comportements de repli en cas d'indisponibilité des hébergeurs restent à vérifier dans un navigateur réel.
- Évaluer plus tard un auto-hébergement optimisé (WebP/AVIF, tailles responsive) si l'accès et les droits de réutilisation sont confirmés.

## État

Modifications enregistrées sur la branche d'audit uniquement. PR #22 reste ouverte et en brouillon. Aucun merge, déploiement ou changement de production.

## Ajustement d'identité locale — Fès

À la demande de l'utilisateur, l'image principale de l'accueil a été remplacée par Bab Boujloud, porte emblématique de la médina de Fès. La photo est créditée à Marokistorique sur Wikimedia Commons et publiée sous CC0 1.0 : https://commons.wikimedia.org/wiki/File:Bab_Bou_Jeloud_4.jpg. La légende FR/AR identifie explicitement Fès et Bab Boujloud.

La Tour Hassan n'a pas été supprimée : elle a été déplacée vers l'espace « Actualité & veille », où elle sert de repère visuel pour les institutions et la capitale. Le Parlement marocain reste dans « Concours & opportunités », avec le lien de licence CC BY-SA 4.0 conservé dans le crédit.

Cette modification est enregistrée sur la branche d'audit. Le build Vite et les 174 tests frontend ont été confirmés réussis dans les workflows de validation de la PR. Le rendu réel des images, leur disponibilité réseau et l'affichage mobile/RTL restent à vérifier dans un navigateur ; aucune recette visuelle manuelle n'est déclarée.

## Refonte éditoriale immersive — 29 novembre 2026

À la suite du retour utilisateur, la direction visuelle a été revue pour sortir du rendu de portail administratif statique et aller vers une expérience éditoriale plus immersive, inspirée des principes d'expérience de Visit Morocco : grande photographie d'ouverture, découverte par images, contenus vidéo et hiérarchie visuelle plus généreuse. Il ne s'agit pas de copier l'identité graphique de l'ONMT.

### Modifications sur la branche d'audit
- Accueil : la photo de Bab Boujloud devient un véritable hero pleine largeur, avec voile de contraste, titrage plus ample, boutons arrondis et légende photo lisible.
- Cinq espaces : les cartes de navigation affichent maintenant leurs photos respectives (Atlas, Tour Hassan, bibliothèque/recherche, Parlement) plutôt que des cartes textuelles uniformes.
- Vidéos : ajout de deux lecteurs YouTube en chargement différé via le domaine de confidentialité renforcée `youtube-nocookie.com`, intégrés depuis la chaîne Visit Morocco :
  - [The Perfect Day at the Majorelle Garden in Marrakech](https://www.youtube.com/watch?v=gEyDa7-VyRY)
  - [Epic Sunrise in the Atlas Mountains](https://www.youtube.com/watch?v=r3rGNezvyOA)
- Couleurs : palette ivoire, vert profond et cuivre/doré ; typographie Manrope/DM Sans déjà chargée ; adaptations responsive et prise en compte de `prefers-reduced-motion`.

### Navigation mobile
Le bouton principal d'une catégorie ouvre désormais directement l'espace correspondant. L'ouverture du sous-menu est confiée à un bouton séparé, explicite et accessible, afin qu'un premier clic sur « Maroc en chiffres », « Veille » ou « Études & recherche » ne se contente plus de déplier le menu. Les liens internes continuent d'utiliser les routes canoniques et l'historique du navigateur.

### Limites de validation
Les tests de régression ont été mis à jour, mais le run CI de cette nouvelle refonte doit encore confirmer la compilation et les tests. La recette interactive dans un navigateur n'a pas été exécutée : le service d'automatisation de navigateur n'a pas pu démarrer avec le solde disponible. Les vidéos externes nécessitent une connexion et peuvent être bloquées par les réglages de confidentialité ou de réseau. Aucun déploiement de production n'a été effectué.

### Suite de régression — correctif de test
Le premier passage de validation a correctement détecté une assertion de test trop échappée (le test recherchait un antislash littéral au lieu de la méthode `getAttribute`). L'assertion a été simplifiée pour vérifier le comportement du gestionnaire sans dépendre d'une expression régulière fragile. Le workflow Python indépendant est vert ; le workflow complet frontend/build doit reconfirmer cette version.
