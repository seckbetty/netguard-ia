# Données

- Dataset : CIC-IDS2017 (Canadian Institute for Cybersecurity, UNB)
- Page officielle : https://www.unb.ca/cic/datasets/ids-2017.html
- Archive utilisée : MachineLearningCSV.zip
- Fichier retenu : Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv (trafic BENIGN et DDoS)
- Conditions : citer l'article Sharafaldin, Lashkari, Ghorbani, ICISSP 2018
  (vérifier les conditions sur la page officielle).
- Les fichiers CSV ne sont pas versionnés (voir .gitignore).

## Reproduire
1. Télécharger MachineLearningCSV.zip depuis la page officielle.
2. Extraire le fichier ci-dessus dans ce dossier.
3. Lancer `python preprocessing.py` : produit data/flows_clean.csv.

## Variables
Voir columns.txt (77 variables numériques de flux + Label).
