# KITN — sélection des indicateurs essentiels (novembre 2026)

## Décision produit

Le tableau de bord « Maroc en chiffres » présente d'abord un petit ensemble d'indicateurs nationaux de référence. Le catalogue complet reste accessible via « Tout le catalogue ». Les séries spécialisées ne sont ni supprimées ni masquées de la recherche générale.

## Méthode

- Sélection explicite par identifiant stable, pas par mots-clés génériques.
- Vérification contre le snapshot national `data/statistics.json` du 27 novembre 2026 (853 indicateurs).
- Chaque indicateur retenu doit exister, avoir une source déclarée, une dernière valeur numérique et un historique.
- Les composantes des tableaux BAM (créances des sous-secteurs, dépôts spécifiques, ventilation sectorielle ou par objet) ne sont pas promues automatiquement au rang de KPI national.
- La sélection n'est pas une certification de la qualité statistique de la source : unités, périodes, méthodes et comparabilité restent à examiner au cas par cas.

## Les 13 indicateurs mis en avant

| Domaine | Indicateur | Source |
|---|---|---|
| Activité économique | PIB nominal | Banque mondiale — WDI |
| Activité économique | Croissance du PIB réel | Banque mondiale — WDI |
| Prix | Inflation | Banque mondiale — WDI |
| Démographie | Population légale | HCP |
| Emploi | Taux de chômage national | HCP |
| Inégalités | Indice de Gini des dépenses | HCP |
| Finances publiques | Recettes ordinaires du Trésor | Ministère de l'Économie et des Finances |
| Finances publiques | Dette totale de l'administration centrale | Ministère de l'Économie et des Finances |
| Échanges extérieurs | Exportations de biens (FOB) | Ministère de l'Économie et des Finances |
| Échanges extérieurs | Importations de biens (CAF) | Ministère de l'Économie et des Finances |
| Monnaie | Agrégat monétaire M3 | Bank Al-Maghrib |
| Crédit | Crédit bancaire total | Bank Al-Maghrib |
| Réserves | Avoirs officiels de réserve | Bank Al-Maghrib |

## Indicateurs non ajoutés à la sélection principale

- Taux directeur : aucun indicateur national correspondant n'a été identifié dans le snapshot actuel ; ne pas l'inventer.
- Taux de change, compte courant, balance des paiements et recettes touristiques : à intégrer seulement après identification d'une série nationale fiable, non redondante et documentée.
- Éducation : le taux net de scolarisation primaire du snapshot a une observation précédente de 111,6 %, valeur qui mérite une vérification méthodologique avant mise en avant.
- Les détails des agrégats M3, des crédits et des dépôts restent dans le catalogue, mais ne doivent pas polluer la vue d'ensemble.

## Périmètre HCP régional

Le fichier régional distinct contient 342 séries réparties entre 13 familles d'indicateurs. La vue régionale met par défaut en avant quatre repères : chômage strict, taux d'emploi, participation à la main-d'œuvre et pauvreté monétaire. Le bouton « Tout le catalogue » conserve l'accès aux autres familles (sous-emploi, fécondité, pauvreté multidimensionnelle, vulnérabilité, etc.). Ces séries territoriales ne sont pas mélangées aux 13 KPI nationaux. Les séries EMO 2026 portent une rupture méthodologique par rapport à l'ancienne enquête ENE ; les raccordements historiques ne doivent pas être supposés.

## Tests

Le test automatisé vérifie que la liste autorisée correspond exactement à 13 entrées présentes dans le snapshot national, avec identifiants uniques, source, dernière valeur numérique et historique non vide. Il vérifie également que des libellés familiers ou des composantes BAM non autorisées ne suffisent pas à promouvoir une série. Les comparaisons de variation utilisent désormais une formulation neutre (« observation précédente ») lorsque la source ne précise pas la périodicité : cela évite de présenter une comparaison 2014–2022 comme une évolution annuelle.

Dernière vérification du snapshot : 29 novembre 2026.
