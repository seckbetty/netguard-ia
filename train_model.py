import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score,
                             classification_report)
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/flows_clean.csv")
X, y = df.drop(columns=["Label"]), df["Label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=42)
print("Entraînement :", X_train.shape, "Test :", X_test.shape)

model = RandomForestClassifier(
    n_estimators=100, max_depth=20, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
pred = model.predict(X_test)

report = f"Accuracy : {accuracy_score(y_test, pred):.5f}\n\n"
report += classification_report(y_test, pred, digits=5)
print(report)
with open("reports/metrics.txt", "w") as f:
    f.write(report)

ConfusionMatrixDisplay.from_predictions(y_test, pred, values_format="d")
plt.title("Matrice de confusion (jeu de test)")
plt.tight_layout()
plt.savefig("reports/figures/confusion_matrix.png", dpi=150)
plt.close()

imp = pd.Series(model.feature_importances_, index=X.columns).nlargest(10)
imp.sort_values().plot.barh()
plt.title("10 variables les plus importantes")
plt.tight_layout()
plt.savefig("reports/figures/feature_importance.png", dpi=150)
plt.close()

joblib.dump({"model": model, "features": list(X.columns)},
            "models/random_forest.joblib", compress=3)

# Échantillon du jeu de test pour la démonstration
X_test.sample(500, random_state=42).to_csv("data/sample_test.csv", index=False)
