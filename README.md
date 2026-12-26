# Credit Risk Analytics · HMDA 2024–2025

[Comparateur interactif](https://aayloukou.github.io/credit-risk-analytics/#comparison) · [English summary](https://aayloukou.github.io/credit-risk-analytics/en.html) · [Calculs exécutés](analysis.ipynb)

### Prévisions et refus observés

Les 288 017 dossiers du test 2025 sont répartis par score croissant. D10 regroupe les scores les plus élevés. Un écart positif indique une sous-estimation. Contrôler la calibration avant toute analyse des écarts entre groupes. Un bon classement global peut masquer des erreurs locales.

Lancer `python3 render.py` depuis la racine pour régénérer les deux pages à partir des résultats enregistrés. Le module `comparison.py` contrôle les agrégats et calcule les écarts avant publication. Le bouton Imprimer / PDF utilise le navigateur.

**[Lire l’étude interactive en français](https://aayloukou.github.io/credit-risk-analytics/)** · [Notebook](analysis.ipynb) · [Résultats numériques](results.json)

Comment les décisions d’octroi évoluent-elles pour l’achat d’une résidence principale aux États-Unis ? Le projet analyse des décisions historiques. Aucun score de solvabilité individuel n’est fourni.

| Année | Décisions de premier rang | Refus | Taux |
|---|---:|---:|---:|
| 2024 | 3 625 865 | 526 127 | 14,51 % |
| 2025 | 3 651 957 | 512 213 | 14,03 % |

Les taux nationaux portent sur les codes 1, 2 et 3 après filtrage de loan_purpose, occupancy_type et lien_status à 1. Les codes 4 à 8 restent dans les contrôles de flux. Les observations individuelles sont exclues du dépôt. Les dossiers similaires ne sont pas dédoublonnés car aucun identifiant public ne permet de les confondre avec certitude.

## Protocole

- Extraction en blocs de 150 000 lignes. Tirage de Bernoulli à 8 % par millésime avec graine égale à l’année. Les montants sont en dollars et les revenus en milliers de dollars. Les données publiques sont modifiées pour protéger la vie privée.
- Profilage des revenus, montants, types de logements, tranches d’âge et produits. Analyse séparée du premier motif de refus. Cellules descriptives de moins de 100 demandes masquées.
- Après exclusion des montants et revenus non positifs ou inconnus, apprentissage sur 285 476 dossiers de 2024, test sur 288 017 dossiers de 2025. Les données démographiques sont réservées aux analyses descriptives et aux contrôles de disparités.
- AUC ROC sur 2025 de 0,771 pour la régression logistique et 0,792 pour le gradient boosting. Les rangs de score ne doivent pas servir de règle d’octroi. Les décisions antérieures peuvent reproduire des disparités et ne renseignent pas sur le remboursement.

## Reproduction

Dans un environnement virtuel Python 3.12 depuis la racine, prévoir plusieurs Go libres et une connexion aux archives fédérales.

    python -m pip install -r requirements.txt
    python extract.py
    python study.py
    python render.py

Le rendu seul fonctionne avec la bibliothèque standard et les trois fichiers JSON suivis par Git. Charger uniquement les fichiers pickle produits par votre propre extraction. Vérifier les empreintes des archives dans 2024.json et 2025.json. Le rapport livré correspond à ces deux instantanés. Après toute actualisation, réviser les commentaires chiffrés avant diffusion.

## Sources

FFIEC / CFPB • [Instantané 2024](https://ffiec.cfpb.gov/data-publication/snapshot-national-loan-level-dataset/2024) · [Instantané 2025](https://ffiec.cfpb.gov/data-publication/snapshot-national-loan-level-dataset/2025) · [Définition des variables](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/)

Axel Loukou
