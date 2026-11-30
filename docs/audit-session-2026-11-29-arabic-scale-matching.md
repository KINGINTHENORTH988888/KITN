# KITN — Audit du rapprochement des concours : échelles arabes explicites

Date : 29 novembre 2026  
Branche : `audit/kitn-quality-review-2026-11`  
PR : #22 — ouverte, en brouillon, non fusionnée

## Défaut identifié

Le moteur `pipeline/competition_matching.py` extrayait l'échelle uniquement avec le motif latin `echelle N`. Pour un avis arabe indiquant « متصرف من الدرجة الثانية — السلم 12 », l'échelle n'était donc pas reconnue. Le moteur appliquait alors son hypothèse de repli « deuxième grade = échelle 11 », ce qui pouvait classer à tort un concours hors cible comme concours Administrateur échelle 11.

Le même défaut affectait les chiffres arabo-indiens (par exemple ١٢), et un désaccord entre l'échelle du titre et celle du champ grade n'était pas traité explicitement.

## Correction ajoutée

- Lecture des libellés français `echelle`, arabes `السلم` et `سلم`.
- Conversion des chiffres arabo-indiens et persans en chiffres occidentaux avant comparaison.
- Le deuxième grade n'est assimilé à l'échelle 11 que si aucune échelle explicite n'est présente, ou si toutes les échelles explicites concordent sur 11.
- Des métadonnées d'échelle contradictoires ne sont jamais devinées comme échelle 11.
- Suppression de l'ancienne constante de tokens devenue inutile.

## Tests de non-régression ajoutés

1. Deuxième grade arabe avec السلم 12 : hors profil.
2. Deuxième grade arabe avec السلم ١٢ : hors profil.
3. متصرف avec السلم ١١ sans mention de deuxième grade : échelle 11 reconnue.
4. Titre indiquant échelle 11 et champ grade indiquant échelle 12 : hors profil.

Les tests antérieurs sur l'échelle 11 française/arabe, le premier et troisième grade, et le commissaire judiciaire restent présents.

## Commits

- `052f95387c001cc89f617c72d47a55e2a07b01c4` — parsing des échelles françaises et arabes.
- `c03b24469ef115a652452c2b62a6f86ff917dbc1` — quatre tests de non-régression.
- `c4ee6ab500cccf232a3a1dd8cca086e4fe06d3b9` — suppression de la constante obsolète.

## Validation et limites

- Les fichiers et leurs contenus ont été relus sur la branche après écriture.
- **Aucune exécution locale de la suite Python ni aucun workflow CI associé au SHA de tête n'est confirmé à ce stade.**
- Le statut combiné GitHub du commit contrôlé ne contient aucun status check ; la liste des workflows PR retournée est vide.
- La correction ne certifie jamais l'éligibilité juridique d'un candidat : elle améliore uniquement le classement indicatif des avis à partir des champs extraits.
- Aucun merge, rebase, changement de `main`, déploiement de production ni dépense n'a été effectué.

## Prochaine validation requise

Exécuter `python -m unittest discover -s tests -p 'test_competition_matching.py' -v`, puis la suite Python complète et le workflow `Recruitment and PDF review frontend regression tests` sur le SHA contenant ces changements. Vérifier également que les avis français et arabes de l'échantillon officiel sont classés correctement.
