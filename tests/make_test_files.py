from pathlib import Path
import numpy as np
import pandas as pd

out = Path("tests/files")
out.mkdir(parents=True, exist_ok=True)
base = pd.read_csv("data/sample_test.csv").head(100)

# 01 : fichier conforme
base.to_csv(out / "01_valide.csv", index=False)

# 02 : noms de colonnes avec espaces (comme dans le CSV brut CIC-IDS2017)
sp = base.copy()
sp.columns = [" " + c for c in sp.columns]
sp.to_csv(out / "02_valide_noms_avec_espaces.csv", index=False)

# 03 : colonnes supplémentaires (ignorées)
extra = base.copy()
extra["Label"] = "inconnu"
extra["Commentaire"] = "test"
extra.to_csv(out / "03_valide_colonnes_en_plus.csv", index=False)

# 04 : 3 colonnes manquantes
base.drop(columns=base.columns[:3]).to_csv(out / "04_colonnes_manquantes.csv", index=False)

# 05 : 18 lignes invalides (10 infinis, 5 vides, 3 textes)
bad = base.copy().astype(object)
bad.iloc[0:10, 0] = np.inf
bad.iloc[10:15, 1] = np.nan
bad.iloc[15:18, 2] = "abc"
bad.to_csv(out / "05_lignes_invalides.csv", index=False)

# 06 : toutes les lignes invalides
allbad = base.copy().astype(float)
allbad.iloc[:, 0] = np.nan
allbad.to_csv(out / "06_toutes_lignes_invalides.csv", index=False)

# 07 : en-têtes seulement, aucune ligne
base.head(0).to_csv(out / "07_sans_lignes.csv", index=False)

# 08 : fichier vide
(out / "08_vide.csv").write_text("")

# 09 : contenu qui n'est pas un CSV de flux
(out / "09_pas_un_csv_de_flux.csv").write_text("Ceci n'est pas un fichier de flux reseau\n")

print(sorted(p.name for p in out.iterdir()))
