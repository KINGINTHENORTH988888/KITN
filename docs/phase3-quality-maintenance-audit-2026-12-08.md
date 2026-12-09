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


## 8. Addendum de vérification — 9 décembre 2026, après intégration de la PR #71

### 8.1 Collecte automatique : preuve du workflow

Le commit automatique du 9 décembre à 00:17 UTC est associé au run GitHub Actions **KITN Veille Automatisée #1717** (run ID `48194087212`). Le run est terminé avec succès. Les jobs de tests et contrôles statistiques, collecte, fraîcheur des sources et commit des données sont réussis. Le commit de collecte vérifié est `bcdd84fe9c9dbd0d3fab45c8fad0f30b7555190e`.

Cette preuve remplace la réserve du §3 sur l'absence de résultat CI associé au commit du 8 décembre. Elle valide cette exécution précise, pas la disponibilité permanente de chacune des sources.

### 8.2 PDF institutionnels : mise à jour factuelle

- **HCP — Travail des enfants 2026** : le PDF direct français `https://www.hcp.ma/attachment/2883730/` a été ouvert. Le document porte bien sur la journée mondiale contre le travail des enfants et présente les données HCP 2025. La page institutionnelle confirme également les versions française et arabe.
- **Cour des comptes — 2024-2025** : le PDF SGG `BO_7476-bis_Ar.pdf` a été ouvert. Son sommaire et sa page de titre identifient le rapport annuel au titre de 2024-2025 (intitulé arabe 2025-2024). Le lien direct est confirmé.
- **Cour des comptes — 2023-2024** : la page institutionnelle confirme que le rapport existe et qu'un PDF téléchargeable est proposé via le SGG. Le champ `pdf_direct` de la notice KITN est toujours vide ; le lien doit être extrait de la page officielle avant mise à jour.
- **Cour des comptes — 2025-2026** : la page de publication est présente dans l'index, mais le PDF direct `BO_7567-bis_Ar.pdf` n'a pas pu être contrôlé indépendamment. Ne pas le confondre avec le BO n°7476 bis, qui correspond au rapport 2024-2025.
- **IRES — Tableau de bord stratégique, 12e édition** : l'URL PDF directe reste non vérifiée. L'échec d'accès du navigateur n'établit pas que le fichier est absent.
- **Cour des comptes — 2021** : le lien officiel du BO n°7175 bis a été ajouté aux deux index synchronisés par la PR #71. Le statut éditorial demeure `a_verifier`.

Aucune notice n'a été promue à `valide` à la seule suite d'un contrôle d'URL.

### 8.3 PR #70 remplacée et PR #71 intégrée

La PR #70 a été clôturée comme remplacée, sans suppression de sa branche. Une nouvelle PR #71 a été créée depuis le `main` actualisé afin de préserver les dates scientifiques postérieures mises à jour par la collecte automatique. La PR #71 a passé les contrôles Python, frontend, validation intégrée et Cloudflare Pages, puis a été fusionnée.

Commit de fusion : `e0a75abcee900d18a4fcdd7d67b55ec915ea2e8a`.

La correction porte sur les deux miroirs `data/index/search-index.json` et `public/data/index/search-index.json`, avec conservation du statut `a_verifier`.

### 8.4 État du dépôt et tri prudent des PR ouvertes

Au contrôle du 9 décembre : `main` pointe sur `e0a75abcee900d18a4fcdd7d67b55ec915ea2e8a`, n'est pas protégée, 15 PR sont ouvertes et 73 branches existent. Aucune branche n'a été supprimée.

Tri opérationnel des PR ouvertes, basé sur les fichiers et volumes réellement modifiés :
- **À préserver / examiner séparément** : #60 (KITN Academy), #48 (collecte et contrôles CI), #52 (SEO + workflow et scripts Cloudflare Preview ; branche divergente), #4 (audit des sources).
- **Expérimentations à conserver hors production** : #47, #45 et #44 (refonte éditoriale / Morocco Observatory et Lab).
- **Anciennes refontes d'interface volumineuses, non fusionnables directement** : #43, #42, #41 et #40. Elles partagent de nombreux fichiers avec des versions antérieures et incluent parfois des modifications de pipeline, workflow, données ou fichiers générés ; aucune fusion ou suppression ne doit être faite sans extraction ciblée des seuls changements utiles.
- **Anciennes corrections fonctionnelles/statistiques à comparer au code actuel avant clôture** : #31, #30 et #29.
- **Audit technique historique très divergent** : #22 (1 600 commits indiqués, 127 fichiers modifiés) ; ne pas fusionner en bloc.

Ce classement est un tri de risque et de destination, pas une validation fonctionnelle de chaque branche. Les branches restent conservées. Aucune PR n'a été fermée sur la seule base de son ancienneté.

### 8.5 Protection de main : blocage administratif restant

Le contrôle GitHub confirme encore `protected: false` pour `main`. Les actions GitHub disponibles dans cette session permettent de lire les paramètres, mais ne fournissent pas d'opération d'administration pour créer une règle de protection ou un ruleset. L'essai d'automatisation du navigateur n'a pas pu ouvrir une session authentifiée. La protection ne peut donc pas être déclarée activée.

À appliquer dans GitHub Settings : interdire les force-push et la suppression de `main`, puis exiger les contrôles CI adaptés. Ne pas activer une obligation générale de PR sans adapter au préalable le workflow automatique qui pousse ses snapshots directement sur `main`.

### 8.6 Décision actualisée

La collecte automatique est désormais validée sur un run réel. La PR #71 est fusionnée et les index restent synchronisés. Les chantiers encore ouverts sont : revue des notices, contrôle des PDF scientifiques (131 URL), récupération du PDF 2023-2024, vérification des liens 2025-2026 et IRES, protection administrative de `main`, puis décision individuelle sur les anciennes PR et branches.

**Phase 3 reste en cours.** Aucun déploiement manuel, aucune suppression de branche et aucune fusion non contrôlée n'ont été effectués pendant cet addendum.


## 9. Inventaire de contrôle après fusion des PR #72 et #73 — 9 décembre 2026

### 9.1 État réel de l'index de veille

Contrôle effectué sur `main` après la fusion de la PR #73 (commit `1040dfa123eb17661f45d9ec080e1be98d68cae9`) :

- **405 notices** au total.
- **355** avec le statut `valide`.
- **47** avec le statut `a_verifier`.
- **3** avec le statut `archive`, correspondant aux trois notices hors périmètre archivées par la PR #73.
- Les deux fichiers `data/index/search-index.json` et `public/data/index/search-index.json` ont un contenu strictement identique.

La PR #73 n'a supprimé aucune notice et n'a promu aucune notice à `valide`.

### 9.2 Composition des 47 notices à vérifier

Répartition par type documentaire :

- 28 publications scientifiques ;
- 6 rapports ;
- 9 articles de presse ;
- 2 statistiques ;
- 2 rapports institutionnels.

**22 notices présentent un indicateur `date_anomalie` et `date_statut: date_future_a_verifier`.** Elles sont principalement des publications scientifiques datées de 2027. Ces dates sont conservées en l'état et doivent être confrontées aux métadonnées des éditeurs/dépôts avant toute correction. Une date future signalée n'est pas, à elle seule, une preuve de fausse publication.

Les 47 notices disposent d'une URL de publication dans l'index. L'absence de PDF direct pour certaines notices n'est pas automatiquement une anomalie : notamment pour les articles de presse et les notices statistiques.

### 9.3 Inventaire des PDF

Sur l'ensemble des 405 notices :

- **162** comportent un champ `pdf_direct`.
- Parmi elles, **131** sont des publications scientifiques.
- Les 31 autres PDF concernent principalement les concours et les rapports institutionnels.

Le contrôle de structure montre que le champ normalisé `verification_liens.pdf_statut` est absent pour ces 162 entrées. Cela signifie que l'index ne fournit pas encore de preuve normalisée de vérification individuelle de ces liens. Les contrôles manuels documentés au §8 restent valables pour les PDF institutionnels effectivement ouverts ; ils ne doivent pas être extrapolés aux 131 PDF scientifiques.

Aucun statut de validation éditoriale n'a été modifié sur la base de ce seul inventaire. Le contrôle individuel des 131 PDF scientifiques reste à effectuer.

### 9.4 État des PR et de la production après les deux fusions

- PR #72 fusionnée : `c6addc7ba632380039663b513146bcd09166e138`.
- PR #73 fusionnée : `1040dfa123eb17661f45d9ec080e1be98d68cae9`.
- `main` pointe sur `1040dfa123eb17661f45d9ec080e1be98d68cae9`.
- `main` reste non protégée (`protected: false`) ; aucune règle de protection n'est déclarée active.

### 9.5 Décision

Le tri initial des notices hors périmètre est effectué pour les trois cas manifestes identifiés. La revue des 47 notices `a_verifier` n'est pas close ; les 22 dates futures demandent une vérification des métadonnées. Le contrôle individuel des 131 PDF scientifiques demeure un chantier séparé.

**La Phase 3 reste en cours.** Cet inventaire ne constitue ni une validation globale des notices, ni une vérification individuelle des liens PDF.


## 10. Vérification ciblée des 22 dates futures — 9 décembre 2026

Une vérification externe ciblée a été engagée sur les DOI et pages éditeurs des notices signalées `date_future_a_verifier`. Le premier constat est important : **une année de numéro/volume 2027 ne signifie pas nécessairement que le document n'est pas encore publié**. Plusieurs éditeurs publient les articles en ligne avant leur affectation à un numéro imprimé ultérieur.

### 10.1 Cas confirmés en ligne avant leur numéro 2027

Les pages éditeur ou PubMed consultées confirment notamment :

- **Evolution of geriatric oncology care in Morocco** — PubMed indique une publication le 2 novembre 2026, statut *ahead of print*, DOI `10.1016/j.jgo.2026.104681`, alors que l'index indique un numéro 2027. Source : https://pubmed.ncbi.nlm.nih.gov/42971002/
- **The double burden of malnutrition at the household level in Morocco** — ScienceDirect indique « Available online 14 November 2026 » pour le DOI `10.1016/j.hnm.2026.200393`, alors que le numéro est daté 2027. Source : https://www.sciencedirect.com/science/article/pii/S2666149726000344
- **Multi-objective optimization and decision-making for renewable energy production and enhancement of wind turbine selection in Morocco** — une page institutionnelle d'université indique le 1 avril 2027 pour le numéro, tandis qu'une notice bibliographique consultée indique une publication au 29 septembre 2026. Sources : https://www.ut.edu.sa/en/about-ut/faculty-members/hsamkari et https://www.scilit.com/scholars/019f27a9fe8373198e3c61ff61f61fda
- **Energy management and robust power control ...** — ScienceDirect/EurekaMag indiquent un numéro de mars 2027, DOI `10.1016/j.epsr.2026.113682`. La date de première mise en ligne reste à confirmer. Sources : https://www.sciencedirect.com/science/article/abs/pii/S0378779626009752 et https://eurekamag.com/research/108/881/108881048.php
- **Lower Cretaceous ... belemnites** — les notices bibliographiques confirment le volume 191 de *Cretaceous Research* en 2027, DOI `10.1016/j.cretres.2026.106502`. La date de première mise en ligne reste à confirmer. Source : https://www.eurekamag.com/research/111/761/111761811.php
- **Spatiotemporal dynamics ... Leishmaniasis** — PubMed distingue explicitement la publication de numéro en février 2027 et la date électronique du 10 août 2026, DOI `10.1016/j.parint.2026.103363`. Source : https://pubmed.ncbi.nlm.nih.gov/42575387/
- **Acute Upper Limb Ischemia** — PubMed indique le 28 octobre 2026 et le statut *ahead of print*, DOI `10.1016/j.avsg.2026.10.026`. Source : https://pubmed.ncbi.nlm.nih.gov/42951201/
- **Prioritizing sustainable water technologies in Morocco** — l'éditeur indique un numéro de février 2027, DOI `10.1016/j.jup.2026.102366`. La date de mise en ligne reste à confirmer. Source : https://www.sciencedirect.com/science/article/abs/pii/S0957178726002250
- **Detection of 130 pesticide residues in red berries from the North of Morocco** — l'éditeur affiche un numéro de février 2027 et le PDF prépublication précise les dates de réception/révision/acceptation en 2026 ; la date de mise en ligne définitive reste à confirmer. Sources : https://www.sciencedirect.com/science/article/pii/S0956713526005682 et https://www.sciencedirect.com/science/article/pii/S0956713526005682/pdfft
- **Corrigendum ... rectal cancer** — PubMed indique le 19 novembre 2026 et le type *Published Erratum*, DOI `10.1016/j.suronc.2026.102613`, malgré le numéro 2027 retenu dans l'index. Source : https://pubmed.ncbi.nlm.nih.gov/43057057/
- **Green Finance in the Mediterranean** — Springer indique que l'eBook du volume a été publié le 11 novembre 2026, tandis que le copyright du volume porte 2027 ; la page du chapitre est incluse dans le sommaire. Source : https://link.springer.com/book/10.1007/978-3-032-32865-6?page=1
- **Chapter 2. Between Portuguese Expansionism and Muslim Morocco** — la page de l'éditeur confirme le chapitre et le livre prévus pour 2027. Source : https://www.degruyterbrill.com/de/document/doi/10.9783/9781512830644-004/html
- **National Implementation of International Economic Law: Morocco** — une notice bibliographique consultée indique 2026 pour le chapitre, ce qui contredit la date 2027-01-28 actuellement inscrite. Source : https://www.researchgate.net/publication/401368571_V47_National_Implementation_of_International_Economic_Law_Morocco_Elgar_Encyclopedia_of_International_Economic_Law_Cheltenham_UK_Edward_Elgar_Publishing_Limited_2026

### 10.2 Décision de qualité

Ces vérifications montrent que les 22 alertes ne doivent pas être traitées comme 22 fausses publications. Au moins plusieurs cas correspondent à des dates de numéro futur alors que la version électronique est déjà publiée ; certains autres ont une date bibliographique à réconcilier ; quelques notices n'ont pas encore une date de première publication indépendante confirmée.

**Aucune date n'est modifiée dans cet addendum.** Il faut conserver la date de numéro/édition lorsqu'elle est attestée, et ajouter ou privilégier une date de première mise en ligne uniquement si le schéma de données permet de distinguer explicitement `date_publication_en_ligne` et `date_numero`. Ne pas effacer les alertes tant que cette distinction n'est pas implémentée et testée.

### 10.3 Suite de l'audit

- Terminer la vérification individuelle des 22 notices avec une fiche de preuve par notice.
- Examiner séparément les dates des jeux de données DataCite et des dépôts HAL.
- Ne pas confondre date de mise en ligne, date de numéro, date de copyright et date de dépôt.
- Les 131 PDF scientifiques restent à vérifier individuellement ; les pages de métadonnées ci-dessus ne constituent pas une vérification de leurs fichiers PDF.

La Phase 3 reste en cours. Cet addendum documente une première vérification ciblée et ne clôt pas la revue des 22 notices.


## 11. Premier audit automatique des 131 URL PDF scientifiques — 9 décembre 2026

Le workflow en lecture seule `KITN Scientific PDF Link Audit` a été fusionné via la PR #76 et exécuté avec succès sur `main`.

- Exécution GitHub Actions : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/48200026084
- Rapport JSON : artefact `kitn-scientific-pdf-link-audit` (rétention annoncée de 14 jours).
- Date du rapport : 2026-12-09T00:54:10Z.
- Horodatage de l'index contrôlé : 2026-12-09T00:49:22Z.
- URL scientifiques testées : 131.
- Durée du contrôle : 42,7 secondes.

### 11.1 Résultats

| Classification technique | Nombre | Interprétation |
|---|---:|---|
| `reachable_pdf` | 87 | Réponse HTTP positive et signature binaire PDF `%PDF-` détectée dans les premiers octets |
| `http_error` | 30 | Réponse HTTP non réussie |
| `reachable_non_pdf` | 8 | URL accessible, mais réponse HTML / page non-PDF |
| `network_error` | 6 | Échec réseau ou délai dépassé ; résultat non concluant |

Dans les 30 erreurs HTTP, les codes observés sont : 14 réponses 403, 8 réponses 405, 7 réponses 404 et 1 réponse 401.

### 11.2 Interprétation prudente

- Les **87** liens sont techniquement accessibles comme PDF au moment du contrôle. Cela ne vérifie ni l'intégralité du téléchargement, ni la qualité scientifique, ni la pertinence éditoriale du document.
- Les **14 réponses 403**, la réponse 401 et les **8 réponses 405** ne prouvent pas que les fichiers ont disparu : elles peuvent refléter des restrictions d'accès ou de méthode HTTP. Elles nécessitent une vérification alternative.
- Les **7 réponses 404** sont prioritaires pour rechercher une nouvelle URL officielle ou confirmer la disparition du document.
- Les **8 réponses HTML** nécessitent de corriger le champ `pdf_direct` vers le vrai fichier PDF, ou de le laisser non renseigné si aucun PDF direct n'est proposé.
- Les **6 erreurs réseau** doivent être retestées avant toute conclusion.

### 11.3 Décision de traitement

Aucune notice et aucune URL n'ont été modifiées automatiquement à partir de ce seul test. Aucun statut éditorial n'a été promu ou dégradé. Le rapport est une photographie technique horodatée, pas une validation documentaire.

Ordre de reprise recommandé :
1. examiner les 7 erreurs 404 et les 8 réponses HTML ;
2. retester les 6 erreurs réseau ;
3. traiter les réponses 401/403/405 par recherche d'une URL alternative officielle ou d'un accès ouvert ;
4. conserver `reachable_pdf` comme preuve de disponibilité technique datée, pas comme validation scientifique.

Le contrôle automatique est désormais intégré à GitHub Actions, en exécution hebdomadaire et à chaque mise à jour de l'index. La Phase 3 reste ouverte jusqu'à la résolution ou la qualification explicite des cas en anomalie, à la revue des notices à vérifier et à la protection de `main`.


## 12. Reprise ciblée des 7 réponses HTTP 404 — 9 décembre 2026

À partir de l'artefact `kitn-scientific-pdf-link-audit` (exécution 48200026084), les sept notices initialement classées `http_error` avec HTTP 404 ont été rapprochées de leurs pages éditeur, dépôts et copies PDF disponibles.

### 12.1 Cinq URL corrigées dans les deux index

| ID notice | Document | Nouvelle URL PDF | Motif |
|---|---|---|---|
| `kitn_ccfb01a5d95ff1a5` | Supporter Typologies… | https://oj.uit.ac.ma/index.php/jips/article/view/102/46 | Galley officiel « BOUALAM » lié depuis la page de l'article |
| `kitn_8cc5db2ce0dad00f` | External public debt and economic growth in Morocco | https://ijes-journal.org/journal/article/download/106/104/333 | Nouveau site officiel IJES ; PDF correspondant au titre, aux auteurs et au DOI |
| `kitn_a52dd32234f5b780` | Budget Profile and Fiscal Policy in Morocco | https://www.scholink.org/ojs/index.php/jepf/article/download/2466/2551 | Même endpoint Scholink en HTTPS ; PDF retrouvé et identifié |
| `kitn_06d55e3e731f00b1` | The Future of Nuclear Security in Moroccan Territory… | https://pdfs.semanticscholar.org/d952/f5f747cada0e10239a197ff1719d16b03cf0.pdf | Copie PDF complète retrouvée ; titre, auteurs, revue et DOI concordent |
| `kitn_26dff15ce5b62926` | A new strategy for agriculture in Morocco… | https://newmedit.iamb.it/share/img_new_medit_articoli/441_12_akesbi.pdf | Hôte actuel de New Medit ; PDF de 12 pages identifié |

Les champs `url_publication` et `pdf_direct` de la notice Akesbi ont été alignés sur le nouvel hôte New Medit. Pour les quatre autres notices, le lien de publication/DOI est conservé et seul `pdf_direct` est remplacé.

Sources de rapprochement :
- Supporter Typologies : page officielle https://oj.uit.ac.ma/index.php/jips/article/view/102 et galley « BOUALAM ».
- Dette extérieure : PDF IJES https://ijes-journal.org/journal/article/download/106/104/333 ; première page : DOI 10.20472/ES.2019.8.2.006.
- Budget Profile : PDF Scholink https://www.scholink.org/ojs/index.php/jepf/article/download/2466/2551.
- Nuclear Security : PDF Semantic Scholar https://pdfs.semanticscholar.org/d952/f5f747cada0e10239a197ff1719d16b03cf0.pdf.
- Plan Maroc Vert : PDF New Medit https://newmedit.iamb.it/share/img_new_medit_articoli/441_12_akesbi.pdf.

### 12.2 Deux notices maintenues en attente

| ID notice | Document | Décision |
|---|---|---|
| `kitn_0393a3a4a1144419` | Urban Geopolitics and the Decentring of Migration Diplomacy in EU-Moroccan Affairs | Pas de remplacement : la copie PDF QMUL a également été retrouvée et lue sous la même URL par l'index de recherche, malgré le 404 du test automatisé. Retester avant de conclure à une panne persistante. |
| `kitn_9df18b229ed7e725` | Migration diplomacy in a de facto destination country… | L'ancien bitstream Exeter répond 404. La page éditeur Taylor & Francis et son entrée PDF sont identifiées, mais aucune copie alternative libre et directement vérifiée n'a été retenue. Ne pas substituer un lien potentiellement payant sans qualification explicite. |

### 12.3 Contrôles et limites

- Les cinq corrections sont appliquées de manière identique dans `data/index/search-index.json` et `public/data/index/search-index.json`.
- Aucune notice n'a été supprimée, archivée, promue ou rétrogradée.
- Aucune correction automatique n'a été faite pour les réponses 403, 401, 405 ou les erreurs réseau.
- La confirmation finale des cinq URL corrigées dépend du prochain audit automatique déclenché par la mise à jour des index après fusion.
- Un hébergeur peut encore limiter les requêtes automatisées ; le prochain audit reste le contrôle technique de référence.

La revue des 404 est en cours : cinq liens corrigés dans la branche de travail, deux cas laissés volontairement en attente de preuve supplémentaire.


## 13. Résultat du contrôle après PR #78 et seconde reprise — 9 décembre 2026

L'audit automatique déclenché après la fusion de la PR #78 a terminé avec succès (exécution GitHub Actions 48214281424).

- Index contrôlé : 405 notices ; 131 URL PDF scientifiques sélectionnées.
- Résultats : 90 `reachable_pdf`, 29 `http_error`, 8 `reachable_non_pdf`, 4 `network_error`.
- Comparaison au premier audit : +3 PDF confirmés, -1 erreur HTTP, -2 erreurs réseau.
- Parmi les cinq URL modifiées dans la PR #78, deux sont confirmées PDF par le test live : l'article IJES sur la dette extérieure (HTTP 200, `application/pdf`) et l'article sur la sécurité nucléaire (HTTP 206, `application/pdf`).
- Trois URL restent en 404 : galley JIPS « BOUALAM », Scholink « Budget Profile » et le nouvel hôte New Medit.

### 13.1 Seconde reprise préparée

| ID notice | Décision dans cette branche |
|---|---|
| `kitn_ccfb01a5d95ff1a5` | Retrait du champ `pdf_direct` non fonctionnel. Le lien de publication officiel reste présent comme point d'entrée ; aucun lien HTML n'est présenté comme un PDF. Le statut de la notice n'est pas modifié. |
| `kitn_a52dd32234f5b780` | Remplacement par le lien de fichier PDF direct ResearchGate, dont la page de dépôt identifie le texte intégral public et la licence CC BY 4.0 : https://www.researchgate.net/publication/publication/337606574_Budget_Profile_and_Fiscal_Policy_in_Morocco/fulltext/5de0060e92851c836451c2a0/Budget-Profile-and-Fiscal-Policy-in-Morocco.pdf |
| `kitn_26dff15ce5b62926` | Remplacement par le PDF du dépôt documentaire CIHEAM/Sebina : https://sebina.iamb.it/sebina/repository/catalogazione/immagini/pdf/12_Akesbi.pdf ; le document identifié correspond à Najib Akesbi, New Medit 2/2012, pages 12–23. |

Sources de contrôle :
- Rapport live après PR #78 : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/48214281424
- IJES, PDF et DOI confirmés : https://ijes-journal.org/journal/article/download/106/104/333
- Nuclear Security, PDF confirmé : https://pdfs.semanticscholar.org/d952/f5f747cada0e10239a197ff1719d16b03cf0.pdf
- ResearchGate, notice et texte intégral de Budget Profile : https://www.researchgate.net/publication/337606574_Budget_Profile_and_Fiscal_Policy_in_Morocco
- CIHEAM/Sebina, PDF d'Akesbi : https://sebina.iamb.it/sebina/repository/catalogazione/immagini/pdf/12_Akesbi.pdf

La seconde reprise reste soumise au prochain audit live après fusion. Les deux autres 404 initiaux (QMUL et Exeter) demeurent inchangés en attente d'une solution vérifiée. Aucun statut éditorial n'a été changé et aucune notice n'a été supprimée.


## 14. Rectification après collecte automatique — 9 décembre 2026

Une collecte automatique a été exécutée après la PR #79. Elle a régénéré l'index et réintroduit l'ancienne URL PDF directe de la notice `kitn_ccfb01a5d95ff1a5` (JIPS / Supporter Typologies), car le mécanisme de fusion considère une chaîne vide comme une absence de nouvelle valeur et reprend la valeur issue de la collecte.

Conséquences :
- La suppression de `pdf_direct` effectuée dans la PR #79 n'est pas persistante après collecte.
- Le lien JIPS reste dans l'index et le contrôle automatisé l'a classé HTTP 404.
- La page de publication JIPS reste accessible et présente une galley « BOUALAM », mais aucune URL PDF alternative n'a été confirmée par le contrôle live.
- Ne pas déclarer ce lien corrigé. Une correction durable nécessiterait une règle explicite de suppression/override du champ au niveau du pipeline, et non une simple chaîne vide dans l'index.

## 15. État consolidé du deuxième audit — 9 décembre 2026

L'audit post-PR #79 (exécution 48214723249) a contrôlé 130 URL PDF directes et s'est terminé avec succès.

| Classification | Nombre |
|---|---:|
| `reachable_pdf` | 86 |
| `http_error` | 26 |
| `reachable_non_pdf` | 8 |
| `network_error` | 10 |

Résultats individuels vérifiés :
- `kitn_8cc5db2ce0dad00f` — article IJES sur la dette extérieure : HTTP 200, `application/pdf`.
- `kitn_06d55e3e731f00b1` — article sur la sécurité nucléaire : HTTP 206, `application/pdf`.
- `kitn_26dff15ce5b62926` — article d'Akesbi sur le Plan Maroc Vert, via CIHEAM/Sebina : HTTP 200, `application/pdf`.
- `kitn_a52dd32234f5b780` — Budget Profile via ResearchGate : HTTP 403. La page de dépôt identifie le texte intégral et une licence CC BY 4.0, mais le fichier direct n'est pas confirmé par le test automatisé ; conserver ce résultat comme accès restreint/anti-robot à vérifier, pas comme PDF accessible confirmé.

Les deux 404 persistants à traiter :
- `kitn_0393a3a4a1144419` — Urban Geopolitics… (dépôt QMUL).
- `kitn_9df18b229ed7e725` — Migration diplomacy… (dépôt Exeter).

Artefact et logs : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/48214723249.

Cette mise à jour est documentaire uniquement : aucun index, lien, statut éditorial ou notice n'est modifié. Les deux index restent à 405 notices. Les 404 QMUL/Exeter et les cas HTTP 403/405 restent ouverts pour vérification humaine ou nouvelle source fiable.


## 16. Remplacement des deux dépôts institutionnels 404 par les endpoints PDF éditeur — 9 décembre 2026

Les deux dépôts institutionnels (QMUL et Exeter) répondent toujours HTTP 404 au contrôle automatisé. Les pages de l'éditeur Taylor & Francis confirment que les deux articles possèdent un fichier PDF associé dans leurs numéros respectifs :
- *Urban Geopolitics and the Decentring of Migration Diplomacy in EU-Moroccan Affairs* — Geopolitics, 27(3), pages 703–728, DOI 10.1080/14650045.2020.1843438 ; PDF éditeur annoncé à 389,9 KB.
- *Migration diplomacy in a de facto destination country* — Mediterranean Politics, 27(2), pages 212–235, DOI 10.1080/13629395.2020.1758449 ; PDF éditeur annoncé à 1,8 MB.

Les champs `pdf_direct` des deux notices pointent maintenant vers les endpoints PDF officiels Taylor & Francis. Ces URL sont des routes de téléchargement éditeur, pas une garantie d'accès libre : une authentification ou un abonnement peut être requis. Ne pas présenter ces deux documents comme open access sans preuve distincte.

Sources éditeur :
- Geopolitics, numéro 27(3) : https://www.tandfonline.com/toc/fgeo20/27/3
- Article Urban Geopolitics : https://doi.org/10.1080/14650045.2020.1843438
- Mediterranean Politics, numéro 27(2) : https://www.tandfonline.com/toc/fmed20/27/2
- Article Migration diplomacy : https://doi.org/10.1080/13629395.2020.1758449

La prochaine exécution automatique déterminera si les endpoints répondent comme PDF, renvoient une erreur d'accès (par exemple 403) ou redirigent vers une page HTML. Aucun statut éditorial n'est modifié.


## 17. Nouvelle galley identifiée pour Supporter Typologies — 9 décembre 2026

La revue de la page courante du Journal of International and Prospective Studies a permis d'identifier une nouvelle galley pour la notice `kitn_ccfb01a5d95ff1a5` :
- Page officielle de l'article : https://oj.uit.ac.ma/index.php/jips/article/view/102
- Page galley référencée : https://oj.uit.ac.ma/index.php/jips/article/view/102/42
- Endpoint PDF direct retenu pour le prochain test : https://oj.uit.ac.ma/index.php/jips/article/download/102/42

La page de l'éditeur confirme le titre, l'auteur Mohamed Boualam, le DOI 10.5281/tvhx9q02 et la licence. Une page de dépôt secondaire référence également la galley `/article/view/102/42`. L'ancien endpoint `/article/download/102/46` reste celui qui échoue au test automatisé.

Le nouvel endpoint est une correction candidate fondée sur la galley actuelle ; il ne sera déclaré accessible qu'après confirmation de la signature PDF par le prochain audit GitHub Actions. Aucun statut éditorial n'est modifié.


## 18. Résultat du troisième audit PDF et état des corrections — 9 décembre 2026

L'audit automatique déclenché après la PR #82 a terminé avec succès : exécution 48216757061, index horodaté 2026-12-09T02:48:26Z, rapport généré à 02:55:16Z, durée 49,46 secondes. Il a contrôlé 131 URL PDF scientifiques.

| Classification | Nombre |
|---|---:|
| `reachable_pdf` | 88 |
| `http_error` | 28 |
| `reachable_non_pdf` | 8 |
| `network_error` | 7 |

Détail des 28 erreurs HTTP : 18 réponses 403, 8 réponses 405, 1 réponse 401 et 1 réponse 404.

### 18.1 Liens PDF confirmés après correction

- Dette publique extérieure — IJES : HTTP 200, signature PDF confirmée.
- Sécurité nucléaire — Semantic Scholar : HTTP 206, signature PDF confirmée.
- Plan Maroc Vert — dépôt CIHEAM/Sebina : HTTP 200, signature PDF confirmée.

Ces trois liens sont confirmés techniquement au moment de l'audit. Cela ne constitue pas une validation scientifique ou éditoriale du contenu.

### 18.2 Liens encore non confirmés

- Supporter Typologies — JIPS : le nouvel endpoint `/article/download/102/42` répond encore HTTP 404. La page de l'article et la galley `/article/view/102/42` sont identifiées, mais le fichier direct reste à retrouver. Ne pas déclarer cette correction réussie.
- Urban Geopolitics… et Migration diplomacy… — Taylor & Francis : les endpoints PDF officiels répondent HTTP 403 au robot. Les numéros éditeurs listent bien les PDF correspondants, mais l'accès direct peut être soumis à authentification ou abonnement. Ces documents ne sont pas classés open access.
- Budget Profile and Fiscal Policy in Morocco — ResearchGate : HTTP 403 ; l'accès direct reste non confirmé par le robot.
- Huit autres liens renvoient une page HTML plutôt qu'un PDF ; ils doivent être examinés individuellement.
- Sept erreurs réseau restent non concluantes et doivent être retestées.
- Les réponses 405/401 ne prouvent pas que les fichiers sont supprimés.

### 18.3 Bilan de la reprise des sept 404 initiaux

- Trois liens sont maintenant confirmés comme PDF accessibles : IJES, Nuclear Security et Akesbi/CIHEAM-Sebina.
- Deux liens ont été remplacés par des endpoints PDF éditeur, mais répondent 403 ; ils sont désormais qualifiés comme accès restreint/non confirmé plutôt que 404.
- Le lien JIPS reste en 404 malgré l'identification d'une nouvelle galley.
- Le dernier des sept cas (Budget Profile) n'est plus en 404, mais son endpoint ResearchGate répond 403.

Artefact du troisième audit : https://github.com/KINGINTHENORTH988888/KITN/actions/runs/48216757061.

La revue des PDF scientifiques n'est pas close : les 8 réponses HTML, 18 erreurs 403, 8 erreurs 405, 1 erreur 401 et 7 erreurs réseau nécessitent une qualification humaine ou un nouveau test. Aucun statut éditorial n'est modifié sur la base de la seule disponibilité HTTP.
