# Références scientifiques et techniques

Consultation documentaire : 12 décembre 2026. Aucun dataset téléchargé. Les liens externes servent à vérifier les concepts et la provenance; les chiffres expérimentaux proviennent des fichiers locaux indexés, et non de ces publications. Titres et identifiants conservés pour retrouver une référence si un site change.

| ID | Référence vérifiable | Usage dans ce dossier |
| --- | --- | --- |
| R1 | F. T. Liu, K. M. Ting et Z.-H. Zhou, *Isolation Forest*, ICDM, 2008. [DOI 10.1109/ICDM.2008.17](https://doi.org/10.1109/ICDM.2008.17); [notice DBLP](https://dblp.dagstuhl.de/rec/conf/icdm/LiuTZ08.html) | Origine de l’isolation aléatoire, longueur de chemin |
| R2 | L. Breiman, *Random Forests*, Machine Learning 45, 2001. [DOI 10.1023/A:1010933404324](https://link.springer.com/article/10.1023/A:1010933404324) | Agrégation d’arbres aléatoires |
| R3 | J. H. Friedman, *Greedy Function Approximation: A Gradient Boosting Machine*, Annals of Statistics, 2001. [DOI 10.1214/aos/1013203451](https://doi.org/10.1214/aos/1013203451) | Boosting par optimisation successive |
| R4 | T. Chen et C. Guestrin, *XGBoost: A Scalable Tree Boosting System*, 2016. [Article arXiv 1603.02754](https://arxiv.org/abs/1603.02754), [DOI 10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785) | Boosting régularisé et implémentation efficace |
| R5 | Scikit-learn 1.8, [Decision Trees](https://scikit-learn.org/1.8/modules/tree.html) | Gini, décisions, importance et risques de surapprentissage |
| R6 | Scikit-learn 1.8, [IsolationForest](https://scikit-learn.org/1.8/modules/generated/sklearn.ensemble.IsolationForest.html) | Convention score_samples / decision_function / offset |
| R7 | Scikit-learn 1.8, [average_precision_score](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.average_precision_score.html) | AP et différence avec intégration trapézoïdale PR |
| R8 | S. Wiefling, P. R. Jørgensen, S. Thunem et L. Lo Iacono, *Login Data Set for Risk-Based Authentication*, version 1.0.0, Zenodo, 30 juin 2022. [Notice officielle](https://zenodo.org/records/6782156), DOI [10.5281/zenodo.6782156](https://doi.org/10.5281/zenodo.6782156) | Provenance des données RBA resynthétisées; le volume annoncé dans la notice n’est pas substitué au comptage observé |
| R9 | Équipe DAS, [rba-dataset](https://github.com/das-group/rba-dataset); [licence CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Publication associée DOI [10.1145/3546069](https://doi.org/10.1145/3546069) | Documentation des colonnes et conditions d’utilisation/attribution des données publiques |
| R10 | Microsoft, [Identify advanced threats with UEBA](https://learn.microsoft.com/en-us/azure/sentinel/identify-threats-with-entity-behavior-analytics) | Illustration technique du concept UEBA : comportements d’utilisateurs et d’entités; aucune intégration de ce produit dans PHS-DIA |

Les explications mathématiques de ce dossier sont une synthèse pédagogique. Aucune comparaison de performance de PHS-DIA n’est attribuée aux auteurs de ces références. Les résultats des six études restent liés à leurs jeux, labels, seuils et versions propres.
