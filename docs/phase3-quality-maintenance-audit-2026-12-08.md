# KITN — Audit qualité, données et maintenance (Phase 3)

Date du contrôle initial : 8 décembre 2026  
Actualisation : 9 décembre 2026  
Branche de référence : `main`  
Commit `main` contrôlé : `7f278172c5d7268a639ef3c38995e604fe3c1057`

## 1. État des données documentaires

Le dernier index de production est daté du 8 décembre 2026 à 23:55:20 UTC. Il contient 405 notices :

| Espace | Notices |
|---|---:|
| Veille | 45 |
| Bibliothèque | 38 |
| Études scientifiques | 267 |
| Academy | 24 |
| Maroc en chiffres | 31 |
| **Total** | **405** |

- 355 notices sont validées et 50 restent `a_verifier`.
- Les 50 notices à vérifier se répartissent en 12 notices de veille, 8 documents de bibliothèque et 28 publications scientifiques.
- Les 167 champs `resume_fr` présents appartiennent tous à des publications anglophones validées et sans anomalie de date. Aucun résumé français n'est attaché à une notice non validée.
- Aucun identifiant de notice dupliqué n'a été détecté.
- Trois notices manuelles n'ont pas d'URL de publication ; elles sont des fiches KITN internes, et non des liens de source manquants.
- Onze URL de publication utilisent encore HTTP plutôt que HTTPS, notamment des DOI et d'anciens liens éditeurs. Elles doivent être normalisées ou contrôlées ; cela ne prouve pas qu'elles sont inaccessibles.

### Dates scientifiques

La réévaluation automatique des dates fusionnée dans la PR #67 fonctionne sur le snapshot courant :
- 22 notices conservent le statut `date_future_a_verifier` et `date_anomalie=true`, car leur date annoncée est postérieure au 9 décembre 2026.
- Aucune ancienne date future devenue passée n'est encore signalée dans le snapshot.
- Les six autres notices scientifiques à vérifier ont des dates non futures (précision mensuelle, dates récentes ou publication ancienne) ; leur contrôle restant porte surtout sur les métadonnées et la pertinence.

Les 22 dates futures ne doivent pas être corrigées automatiquement : elles doivent rester signalées jusqu'à vérification de la source éditoriale.

## 2. Statistiques et conservation des historiques

Les snapshots nationaux et régionaux ont été relus directement sur `main` :

| Contrôle | Résultat |
|---|---:|
| Indicateurs nationaux | 1 095 |
| Observations historiques nationales | 99 405 |
| Séries régionales | 342 |
| Observations historiques régionales | 930 |
| Territoires représentés | 12 régions + niveau national |
| Historiques vides | 0 |
| Séries avec périodes dupliquées | 0 |

Les 342 séries régionales sont réparties entre 234 séries de l'Enquête sur la main-d'œuvre et 108 séries des indicateurs sociaux HCP 2026.

Deux séries Bank Al-Maghrib MONIA sont explicitement marquées `carried_forward` :
- `BAM_MONIA_RATE`
- `BAM_MONIA_VOLUME`

Leur dernière observation conservée est datée du 25 novembre 2026. Elles ne sont pas présentées comme des données nouvellement collectées. Les autres séries nationales et les 342 séries régionales sont marquées `collected`.

Les trois paires de fichiers internes/publics sont identiques au niveau du blob Git :
- index documentaire ;
- statistiques nationales ;
- statistiques régionales.

## 3. Collecte automatique et fraîcheur

Le fichier de configuration contient 66 sources, dont 20 activées et 46 désactivées. Le snapshot documentaire indique, pour la dernière collecte :
- 20 sources actives ;
- 1 381 éléments récupérés ;
- 285 éléments traités ;
- 4 notices mises à jour ;
- 0 nouvelle notice ajoutée.

Le commit `7f27817`, créé par `github-actions[bot]` à 23:58:07 UTC, est bien le HEAD de `main`. Le workflow `.github/workflows/main.yml` exécute, avant le commit automatique, les tests Python, le pipeline, le contrôle strict de couverture/fraîcheur du rapport de santé, les tests frontend et le build Vite. La présence du commit généré après ces étapes constitue un indice fort que ces étapes ont été franchies.

Limite de preuve : le connecteur GitHub utilisé pour cet audit n'a pas retourné les détails du run ni ses journaux. Le rapport `data/sources-health.json` est généré dans le runner et n'est pas versionné ; `public/data/sources-health.json` est absent. Le statut ligne par ligne des 20 sources ne peut donc pas être reproduit à partir du dépôt seul.

## 4. Revue éditoriale des 12 notices de veille

Les 12 notices sont toujours à faible confiance et `a_verifier`. Aucune n'a été promue automatiquement.

Le premier tri éditorial distingue :
- **Potentiellement pertinentes** : Conseil national de la presse, innovation IA, retours de ressortissants sénégalais, violences envers les personnels éducatifs, débat sur l'école publique, dialogue social et salaires.
- **Hors périmètre évident** : actualité sportive sur la fin de carrière de Noureddine Amrabat, prix de l'Omra et marché de Noël/lifestyle.
- **À arbitrer** : fait divers sur l'autoroute, activité interne d'un parti politique et page générique de résultats électoraux 2026.

Ce tri est une revue de pertinence à partir des métadonnées et résumés indexés. Il ne remplace pas une vérification éditoriale complète des pages sources, dont plusieurs n'étaient pas accessibles au navigateur de contrôle. Les notices restent donc en attente d'une décision de conservation, reclassement ou archivage.

## 5. Revue des 8 documents de bibliothèque et des PDF

Les huit documents restent `a_verifier`. Six possèdent un champ `pdf_direct`, mais l'existence du champ ne suffit pas à prouver que le binaire est téléchargeable et correspond au bon document.

Contrôles externes effectués :
- **HCP — Note sur le travail des enfants 2026** : page institutionnelle confirmée ; les versions française et arabe sont proposées. Le PDF français enregistré a été ouvert et son contenu correspond à la note.
- **Cour des comptes — Rapport annuel 2024-2025** : page institutionnelle confirmée ; le PDF du Bulletin officiel enregistré correspond bien au rapport 2024-2025.
- **Cour des comptes — Rapport annuel 2022-2023** : le PDF officiel enregistré a été ouvert et son titre correspond au rapport.
- **Cour des comptes — Rapport annuel 2019-2020** : le PDF officiel enregistré a été ouvert et son titre correspond au rapport.
- **Cour des comptes — Rapport annuel 2025-2026** : la publication est annoncée par la Cour le 8 décembre 2026. Le PDF direct enregistré n'a pas pu être contrôlé indépendamment ; il reste à vérifier.
- **IRES — Tableau de bord stratégique, 12e édition** : la page et le PDF enregistrés n'ont pas pu être contrôlés par le navigateur ; leur accessibilité reste indéterminée.
- **Cour des comptes — Rapports 2023-2024 et 2021** : les pages officielles confirment l'existence des rapports et de fichiers PDF téléchargeables, mais les deux notices KITN ne possèdent pas de `pdf_direct`. Il faut récupérer les liens directs officiels avant de compléter les notices.

Les 131 publications scientifiques disposant d'une URL PDF n'ont pas encore fait l'objet d'un contrôle binaire individuel. Ce point reste ouvert ; aucun lien n'est déclaré cassé sur la seule base d'un échec d'accès du navigateur.

## 6. Dépôt GitHub, PR et branches

- Les PR #67 (actualisation des dates) et #68 (règle éditoriale des résumés français) sont fusionnées dans `main`.
- La PR #52 est toujours ouverte et divergente : 16 commits en avance et 62 en retard sur le HEAD actuel de `main`. Elle touche huit fichiers, pas uniquement les trois fichiers SEO annoncés.
- Les fichiers SEO `public/_redirects`, `public/robots.txt` et `public/sitemap.xml` existent déjà dans `main`. La branche #52 contient aussi un workflow, un script, des tests et une documentation liés à Cloudflare Workers Preview, absents de `main`. Ces éléments distincts ne justifient pas une fusion globale de la PR.
- Quatorze PR sont actuellement ouvertes. Soixante-huit branches ont été recensées dans le premier relevé. Plusieurs branches sont encore associées à des PR ouvertes ; aucun nettoyage massif ni aucune suppression n'a été effectué.
- Le dernier audit avait signalé `main` comme non protégée. La protection n'a pas pu être reconsultée ou modifiée avec les actions GitHub disponibles dans cette session. Elle reste à confirmer et à activer manuellement dans les paramètres du dépôt.

## 7. Décision Phase 3

**Phase 3 : avancée, mais non clôturée.**

Les historiques statistiques, la synchronisation des miroirs, les corrections éditoriales déjà fusionnées et le passage du pipeline jusqu'au commit automatique sont confirmés. Les risques restants sont circonscrits :
1. terminer la revue éditoriale des 50 notices `a_verifier` sans promotion automatique ;
2. compléter les deux liens PDF manquants de la Bibliothèque et contrôler les deux liens encore indéterminés ;
3. organiser le contrôle des 131 URL PDF scientifiques ;
4. vérifier/activer la protection de `main` ;
5. décider du sort de la PR #52 et nettoyer les branches uniquement après revue individuelle ;
6. conserver un résultat exploitable du rapport de santé des sources, sans l'exposer dans les ressources publiques.

## Règle de maintenance

Ne jamais transformer automatiquement `a_verifier` en `valide` uniquement parce qu'une URL répond ou qu'un résumé a été traduit. La validation doit tenir compte de la pertinence thématique, de la source, de la date, de la cohérence des métadonnées et de la disponibilité réelle du document.
