# Phase 3 — Revue documentaire des 47 notices à vérifier

Date de contrôle : 9 décembre 2026  
Branche de référence : `main`  
Commit contrôlé : `634f4000059892e7ad9a0ba94fb8d0fbbdb1d2b3`  
Index : `data/index/search-index.json`  
Génération de l'index : `2026-12-09T03:24:23Z`

## 1. Périmètre et méthode

Contrôle en lecture seule de l'index publié sur `main`, puis comparaison de ses métadonnées avec les pages de référence disponibles. La copie `public/data/index/search-index.json` a le même SHA Git que la copie `data/index/search-index.json` au moment du contrôle.

Aucun statut éditorial, aucune date et aucun lien n'ont été modifiés pendant cet audit. Les constats ci-dessous servent de file de travail ; ils ne valent pas validation automatique des notices.

## 2. État chiffré

- Notices indexées : **405**
- Notices `a_verifier` : **47**
- Classification : **34 faible**, **10 moyenne**, **3 élevée**
- Dates : **22 futures à vérifier**, **23 confirmées**, **2 partielles**

Lacunes de métadonnées dans les 47 notices :

| Champ | Notices concernées |
|---|---:|
| Résumé original absent | 17 |
| Résumé français absent | 47 |
| Auteurs absents | 9 |
| Revue / institution absente | 7 |
| Mots-clés absents | 45 |
| DOI absent | 22 |
| PDF direct absent | 29 |

Une métadonnée absente ne prouve pas qu'une notice est erronée. De même, un PDF direct absent ne signifie pas que la page officielle ou le DOI est indisponible.

## 3. Les 22 dates futures à examiner

| ID | Date indexée | Notice | DOI / référence |
|---|---|---|---|
| `kitn_1f4e7211af24b298` | 2027-12-31 | Chapter 2. Between Portuguese Expansionism and Muslim Morocco: Abravanel's Response to the Conquest of Arzila and Tangier | [10.9783/9781512830644-004](https://doi.org/10.9783/9781512830644-004) |
| `kitn_abe0401f4c9c3bfa` | 2027-10-12 | Data on rare earth element leaching from Moroccan phosphate tailings using citric and malic acids | [10.17632/yn282n5kr9](https://doi.org/10.17632/yn282n5kr9) |
| `kitn_a07bf9ea8631e9ff` | 2027-09-07 | Eating habits, weight, stress and pain among Moroccan nursing students: dataset | [10.17632/d2zjdkhbg6](https://doi.org/10.17632/d2zjdkhbg6) |
| `kitn_6781e69e5a1cb6c1` | 2027-04 | Multi-objective optimization and decision-making for renewable energy production and enhancement of wind turbine selection in Morocco | [10.1016/j.epsr.2026.114269](https://doi.org/10.1016/j.epsr.2026.114269) |
| `kitn_4fbd87339d91afa5` | 2027-03 | Lower Cretaceous belemnites from the western External Rif | [10.1016/j.cretres.2026.106502](https://doi.org/10.1016/j.cretres.2026.106502) |
| `kitn_14a588891d984fae` | 2027-03 | Evolution of geriatric oncology care in Morocco | [10.1016/j.jgo.2026.104681](https://doi.org/10.1016/j.jgo.2026.104681) |
| `kitn_fb05b5753cd5e7d7` | 2027-03 | The double burden of malnutrition at the household level in Morocco | [10.1016/j.hnm.2026.200393](https://doi.org/10.1016/j.hnm.2026.200393) |
| `kitn_7f99c3295c5cc84c` | 2027-03 | Energy management and robust power control for a standalone PV-battery system in Morocco | [10.1016/j.epsr.2026.113682](https://doi.org/10.1016/j.epsr.2026.113682) |
| `kitn_643b77341b694350` | 2027-03 | A geospatial framework for forest conservation and restoration in Northern Morocco | [10.1016/j.jnc.2026.127505](https://doi.org/10.1016/j.jnc.2026.127505) |
| `kitn_3eea47cf75e66827` | 2027-02-02 | Green Finance in the Mediterranean: ESG criteria and Morocco | [10.1007/978-3-032-32865-6_9](https://doi.org/10.1007/978-3-032-32865-6_9) |
| `kitn_596955e4514d6561` | 2027-02 | Cutaneous Leishmaniasis in Errachidia Province | [10.1016/j.parint.2026.103363](https://doi.org/10.1016/j.parint.2026.103363) |
| `kitn_d930c50d8def075c` | 2027-02 | Acute Upper Limb Ischemia: a Northern Morocco experience | [10.1016/j.avsg.2026.10.026](https://doi.org/10.1016/j.avsg.2026.10.026) |
| `kitn_0731eb34672109f4` | 2027-02 | The chanterelle in the Maâmora Forest | [10.1016/j.funbio.2026.101893](https://doi.org/10.1016/j.funbio.2026.101893) |
| `kitn_01050376a76f0b6b` | 2027-02 | Prioritizing sustainable water technologies in Morocco | [10.1016/j.jup.2026.102366](https://doi.org/10.1016/j.jup.2026.102366) |
| `kitn_57cdbe68937dd5cd` | 2027-02 | Detection of pesticide residues in red berries from Northern Morocco | [10.1016/j.foodcont.2026.112523](https://doi.org/10.1016/j.foodcont.2026.112523) |
| `kitn_f09b56973133c464` | 2027-02 | Corrigendum on low rectal cancer reconstruction in France and Morocco | [10.1016/j.suronc.2026.102613](https://doi.org/10.1016/j.suronc.2026.102613) |
| `kitn_70e625cb0043f439` | 2027-01-28 | National Implementation of International Economic Law: Morocco | [10.4337/9781800882324.morocco](https://doi.org/10.4337/9781800882324.morocco) |
| `kitn_fa3d5814a66506ab` | 2027-01-08 | Military Exercises as Cultural Diplomacy and Their Social Impacts on Defense Cooperation in Africa | [10.52909/aslpi.v2i1.440](https://doi.org/10.52909/aslpi.v2i1.440) |
| `kitn_598ae2de3ffa64aa` | 2027-01-01 | Contesting European Border Violence: Legal Interventions against Pushbacks in the Mediterranean | [Birkbeck repository](https://eprints.bbk.ac.uk/id/eprint/56685/1/Azizi%20N%2C%20final%20thesis%20for%20library.pdf) |
| `kitn_b36c48fb0a9b351c` | 2027 | Recension de l'ouvrage « Maroc : le défi de la puissance » | [HAL](https://hal.science/hal-05806135v1) |
| `kitn_64e18d7a65e03c24` | 2027 | Recension de l'ouvrage « Mille histoires diraient la mienne » | [HAL](https://hal.science/hal-05769879v1) |
| `kitn_d892d1fff882faba` | 2027 | Recension de l'ouvrage « Rome pour ou contre l'Empire ? » | [HAL](https://hal.science/hal-05806258v1) |

### Contrôles ponctuels des dates

- **Écart en ligne / numéro imprimé à investiguer :** la notice « Evolution of geriatric oncology care in Morocco » porte 2027-03 dans l'index. PubMed indique un article publié le **2 novembre 2026**, avec statut `ahead of print` ([notice PubMed](https://pubmed.ncbi.nlm.nih.gov/42971002/)). Ne pas écraser l'information de numéro/volume : la correction propre doit distinguer la première publication en ligne de la date du numéro.
- **Autre candidat à distinguer :** l'étude sur la sélection d'éoliennes est référencée dans un index bibliographique avec une date du 29 septembre 2026, alors que son volume de revue est annoncé pour 2027 ([notice Scilit](https://www.scilit.com/scholars/019f27a9fe8373198e3c61ff61f61fda)). Cette source secondaire ne suffit pas, à elle seule, à modifier la date dans KITN ; confirmer sur l'éditeur.
- **Exemple de date future qui peut être légitime :** l'article sur les bélemnites du Rif est répertorié dans *Cretaceous Research*, volume 191, année 2027 ([notice bibliographique](https://37fce36c-6300-4c37-8c54-ac8cd2998d95.eurekamag.com/research/111/761/111761811.php)). Conserver le signalement tant que la date de mise en ligne n'est pas vérifiée séparément.
- **Date future confirmée par l'éditeur :** le chapitre « Green Finance in the Mediterranean » est annoncé par Springer comme *First Online: 02 February 2027* ([page officielle du chapitre](https://link.springer.com/chapter/10.1007/978-3-032-32865-6_9)). Conserver le statut futur ; le fait que le volume porte un copyright 2027 n'est pas une anomalie.
- **Candidat à une date erronée à confirmer auprès de l'éditeur :** « National Implementation of International Economic Law: Morocco » est indexé au 28 janvier 2027, alors qu'un profil bibliographique d'auteur indique février 2026 ([notice ResearchGate](https://www.researchgate.net/publication/401368571_V47_National_Implementation_of_International_Economic_Law_Morocco_Elgar_Encyclopedia_of_International_Economic_Law_Cheltenham_UK_Edward_Elgar_Publishing_Limited_2026)). Cette source secondaire justifie une vérification, pas une correction automatique.

Les dates futures ne doivent donc pas être converties en erreurs ni validées automatiquement. Le pipeline devrait idéalement distinguer date de publication en ligne, date de publication imprimée / numéro, et date de dépôt dans un répertoire.

## 4. Les deux dates partielles

- `kitn_511633a25bb71c8c` — publication scientifique sur les diatomées de la côte atlantique marocaine : date `2026-12`, à compléter uniquement si la page éditeur fournit le jour exact.
- `kitn_fc964579495b1134` — page Hespress « résultats des élections 2026 » : date `2026`, contenu de type page thématique / résultats, pas nécessairement un article daté. Vérifier si elle doit rester dans l'index documentaire ou être traitée comme page de référence.

## 5. Priorisation éditoriale proposée

1. **P0 — dates :** examiner les 22 dates futures et les 2 dates partielles, en distinguant publication en ligne, numéro imprimé et date de dépôt.
2. **P1 — pertinence :** revoir les 34 notices à confiance faible. Le score de pertinence ne doit pas être confondu avec la validité bibliographique ; vérifier notamment les articles de presse dont le lien avec les thèmes KITN est faible ou périphérique.
3. **P1 — résumés :** les 47 notices n'ont pas de `resume_fr`. Traduire / résumer uniquement à partir d'un résumé source disponible ; ne pas fabriquer de résumé à partir du seul titre.
4. **P2 — métadonnées :** compléter auteurs, revue/institution, mots-clés, DOI et PDF direct uniquement à partir des pages éditeur, DOI ou institutions.
5. **P2 — accès :** un PDF direct absent n'est pas une raison de supprimer une notice si la page officielle ou le DOI reste disponible.

## 6. Décision de clôture

**Les 47 notices restent à vérifier.** Cet audit affine leur ordre de traitement mais ne justifie aucune promotion automatique vers `valide`. Aucun enregistrement de données n'a été modifié dans cette branche documentaire. La prochaine correction de données devra être isolée, synchroniser les deux index, passer les tests et être vérifiée sur prévisualisation avant toute fusion.
