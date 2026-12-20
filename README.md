# NetGuard AI

**Système intelligent de détection d'intrusions réseau** : prototype pédagogique de niveau Licence.

- Auteure : Betty Seck, LRSI3-1, UCAO (Réseaux et Systèmes Informatiques)
- Encadrant : Mr Keita
- Application en ligne : https://netguard-ia.streamlit.app

## 1. Présentation

NetGuard AI utilise le Machine Learning (Random Forest) pour classer des enregistrements de trafic réseau en **BENIGN** (trafic normal) ou **DDoS** (trafic suspect). Le modèle est entraîné hors ligne sur CIC-IDS2017. Une interface Streamlit permet d'importer un CSV et de visualiser les prédictions.

**Problématique :** comment exploiter l'intelligence artificielle pour aider à repérer des comportements réseau potentiellement malveillants dans des données de trafic ?

## 2. Périmètre et limites

- Prototype pédagogique, **pas un IDS professionnel**. Il n'analyse que les fichiers importés et ne capture aucun trafic en temps réel.
- Modèle entraîné sur **un seul jour** (vendredi après-midi) et **deux classes** (BENIGN et DDoS).
- Aucune validation sur un autre réseau ni sur d'autres types d'attaques. Les scores très élevés ne garantissent pas les mêmes performances en conditions réelles : le trafic d'attaque de CIC-IDS2017 est généré en laboratoire et très régulier.
- Les prédictions sont des indications statistiques : faux positifs et faux négatifs sont possibles.
- Hyperparamètres du modèle non optimisés.

## 3. Données

- Jeu de données : CIC-IDS2017 (Canadian Institute for Cybersecurity, UNB), https://www.unb.ca/cic/datasets/ids-2017.html
- Archive utilisée : `MachineLearningCSV.zip`, fichier `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`
- Les données brutes ne sont pas dans le dépôt (voir `data/README.md`). Seul un échantillon de 500 flux issus du jeu de test (`data/sample_test.csv`) est fourni pour la démonstration.

| Étape de nettoyage | Lignes | Colonnes |
|---|---|---|
| Fichier brut | 225 745 | 79 |
| Après suppression des valeurs manquantes ou infinies | 225 711 | 78 |
| Après suppression des doublons | 221 264 | 78 |

Répartition après nettoyage : DDoS 128 014 (57,9 %), BENIGN 93 250 (42,1 %). Le modèle utilise 77 variables numériques de flux (liste dans `data/columns.txt`).

## 4. Méthodologie

1. **Prétraitement** (`preprocessing.py`) : suppression des espaces dans les noms de colonnes, conversion en numérique, suppression des valeurs manquantes ou infinies et des doublons. La variable `Destination Port` est retirée pour éviter que le modèle reconnaisse l'attaque grâce au port ciblé.
2. **Séparation** (`train_model.py`) : 70 % entraînement (154 884 lignes), 30 % test (66 380 lignes), stratifiée, `random_state=42`. Les doublons ayant été supprimés avant la séparation, les fuites de données sont limitées.
3. **Modèle** : Random Forest (scikit-learn), `n_estimators=100`, `max_depth=20`, `random_state=42`.
4. **Sauvegarde** : `models/random_forest.joblib` (modèle et liste des variables). L'application ne réentraîne jamais le modèle.

## 5. Résultats (jeu de test, 66 380 flux)

Accuracy : **0,99980**

| Classe | Precision | Recall | F1-score | Support |
|---|---|---|---|---|
| BENIGN | 0,99961 | 0,99993 | 0,99977 | 27 975 |
| DDoS | 0,99995 | 0,99971 | 0,99983 | 38 405 |

Matrice de confusion : 27 973 BENIGN bien classés, 38 394 DDoS bien classés, **2 faux positifs** (trafic normal classé DDoS) et **11 faux négatifs** (DDoS non détectés).

![Matrice de confusion](reports/figures/confusion_matrix.png)

Les variables les plus importantes concernent surtout la taille des paquets dans le sens aller (`Fwd Packet Length Mean`, `Fwd Packet Length Max`, `Avg Fwd Segment Size`).

![Importance des variables](reports/figures/feature_importance.png)

## 6. Application

Application publiée : https://netguard-ia.streamlit.app
**Tester rapidement :** [télécharger le fichier d'exemple sample_test.csv](https://github.com/seckbetty/netguard-ia/raw/main/data/sample_test.csv), ouvrir l'application, cliquer sur « Upload » et sélectionner ce fichier. Des fichiers de test (cas valides et erreurs) sont disponibles dans [tests/files](https://github.com/seckbetty/netguard-ia/tree/main/tests/files).
![Page d'accueil](docs/captures/etape4_accueil.png)
![Résultats après import](docs/captures/etape4_resultats.png)
![Tableau et export](docs/captures/etape4_tableau.png)
![Limites du prototype](docs/captures/etape4_limites.png)
![Application publiée](docs/captures/etape6_app_publique.png)

Fonctions : import d'un CSV, vérification des colonnes, traitement des lignes invalides, prédiction BENIGN/DDoS avec probabilité, **système d'alertes** (seuil réglable, bandeau vert / orange / rouge, niveaux Faible / Moyen / Élevé, tableau des flux en alerte, export `alertes.csv`), graphiques, tableau, export CSV des prédictions, rappel des métriques hors ligne.

**Règles d'alerte :** un flux est en alerte si sa probabilité de DDoS est supérieure ou égale au seuil (0,50 par défaut). Niveau Élevé : probabilité ≥ 0,90 ; Moyen : ≥ 0,70 ; Faible : en dessous. Bandeau global : vert (aucune alerte), orange (moins de 20 % des flux en alerte), rouge (20 % ou plus).

## 7. Tests

Les fichiers de test sont dans `tests/files/` (générés par `tests/make_test_files.py`).

| Fichier | Cas | Résultat |
|---|---|---|
| 01_valide.csv | fichier conforme | 100 lignes analysées, 58 DDoS (58,0 %) |
| 02_valide_noms_avec_espaces.csv | noms de colonnes avec espaces | analysé normalement |
| 03_valide_colonnes_en_plus.csv | colonnes supplémentaires | colonnes ignorées |
| 04_colonnes_manquantes.csv | 3 colonnes absentes | message d'erreur explicite |
| 05_lignes_invalides.csv | 18 lignes invalides | avertissement, 82 lignes analysées |
| 06_toutes_lignes_invalides.csv | aucune ligne exploitable | message d'erreur |
| 07_sans_lignes.csv | en-têtes seulement | message d'erreur |
| 08_vide.csv | fichier vide | message « Fichier illisible ou vide » |
| 09_pas_un_csv_de_flux.csv | contenu sans rapport | 77 colonnes manquantes signalées |
| 10_aucune_alerte.csv | 60 flux normaux | bandeau vert, 0 alerte |
| 11_alerte_faible.csv | 95 BENIGN + 5 DDoS | bandeau orange, 5 alertes (5,0 %) |

![Cas valide](docs/captures/etape5_01_valide.png)
![Colonnes manquantes](docs/captures/etape5_04_colonnes_manquantes.png)
![Lignes invalides](docs/captures/etape5_05_lignes_invalides.png)
![Aucune ligne exploitable](docs/captures/etape5_06_toutes_lignes_invalides.png)
![Fichier vide](docs/captures/etape5_08_vide.png)
![Fichier sans rapport](docs/captures/etape5_09_pas_un_csv_de_flux.png)

## 8. Installation et utilisation

    git clone https://github.com/seckbetty/netguard-ia.git
    cd netguard-ia
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    streamlit run app.py

Pour reproduire l'entraînement : télécharger `MachineLearningCSV.zip` sur la page officielle, extraire le fichier DDoS dans `data/`, puis :

    python preprocessing.py
    python train_model.py

## 9. Déploiement

Streamlit Community Cloud, relié à ce dépôt : branche `main`, fichier `app.py`, Python 3.12. Le modèle est versionné dans le dépôt (environ 411 Ko).

## 10. Structure du dépôt

    app.py                interface Streamlit
    preprocessing.py      nettoyage des données
    train_model.py        entraînement et évaluation
    requirements.txt      dépendances (versions figées)
    models/               modèle entraîné
    data/                 documentation et échantillon de démonstration
    reports/              métriques et graphiques
    tests/                jeux de tests
    docs/captures/        captures d'écran

## 11. Environnement

Python 3.12, numpy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, seaborn 0.13.2, streamlit 1.68.0 (voir `requirements.txt` pour la liste complète).

## 12. Références

- I. Sharafaldin, A. Habibi Lashkari, A. A. Ghorbani, « Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization », ICISSP, 2018.
- Canadian Institute for Cybersecurity : https://www.unb.ca/cic/datasets/ids-2017.html
- Documentation Streamlit : https://docs.streamlit.io/
- Documentation scikit-learn : https://scikit-learn.org/stable/
