import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="NetGuard AI", page_icon="🛡️", layout="wide")


@st.cache_resource
def load_model():
    bundle = joblib.load("models/random_forest.joblib")
    return bundle["model"], bundle["features"]


model, features = load_model()

st.title("🛡️ NetGuard AI")
st.caption("Prototype pédagogique de classification de flux réseau (BENIGN / DDoS) "
           "par Random Forest. Il analyse uniquement le fichier importé, "
           "sans capture du trafic en temps réel.")

with st.expander("Limites du prototype"):
    st.write(
        "- Modèle entraîné sur un seul jour de CIC-IDS2017 (trafic normal et DDoS).\n"
        "- Il n'a pas été validé sur un autre réseau ni sur d'autres types d'attaques.\n"
        "- Les prédictions sont des indications statistiques : faux positifs et "
        "faux négatifs sont possibles.\n"
        "- Ce n'est pas un système de détection d'intrusions professionnel."
    )

uploaded = st.file_uploader("Importer un fichier CSV de flux réseau", type="csv")
if uploaded is None:
    st.info("Importez un CSV au format CIC-IDS2017 (par exemple data/sample_test.csv).")
    st.stop()

try:
    df = pd.read_csv(uploaded)
except Exception as exc:
    st.error(f"Fichier illisible ou vide (un CSV avec en-têtes est attendu). Détail : {exc}")
    st.stop()

df.columns = df.columns.str.strip()
missing = [c for c in features if c not in df.columns]
if missing:
    st.error(f"{len(missing)} colonne(s) manquante(s), par exemple : "
             f"{', '.join(missing[:5])}")
    st.stop()

X = df[features].apply(pd.to_numeric, errors="coerce")
X = X.replace([np.inf, -np.inf], np.nan)
valid = X.notna().all(axis=1)
if not valid.any():
    st.error("Aucune ligne exploitable : toutes contiennent des valeurs invalides.")
    st.stop()
if (~valid).sum() > 0:
    st.warning(f"{int((~valid).sum())} ligne(s) ignorée(s) (valeurs manquantes ou infinies).")

res = df.loc[valid].copy()
res["Prediction"] = model.predict(X[valid])
attack_col = list(model.classes_).index("DDoS")
res["Proba_DDoS"] = model.predict_proba(X[valid])[:, attack_col].round(4)

n = len(res)
n_attack = int((res["Prediction"] == "DDoS").sum())
c1, c2, c3 = st.columns(3)
c1.metric("Lignes analysées", n)
c2.metric("Flux classés DDoS", n_attack)
c3.metric("Part suspecte", f"{100 * n_attack / n:.1f} %")

g1, g2 = st.columns(2)
with g1:
    fig, ax = plt.subplots()
    res["Prediction"].value_counts().reindex(["BENIGN", "DDoS"], fill_value=0).plot.bar(ax=ax, color=["#2a9d8f", "#e63946"])
    ax.set_title("Répartition des prédictions")
    ax.set_ylabel("Nombre de flux")
    st.pyplot(fig)
with g2:
    fig, ax = plt.subplots()
    ax.hist(res["Proba_DDoS"], bins=20, color="#457b9d")
    ax.set_title("Probabilité estimée de DDoS")
    ax.set_xlabel("Proba_DDoS")
    ax.set_ylabel("Nombre de flux")
    st.pyplot(fig)

st.subheader("Résultats")
st.dataframe(res[["Prediction", "Proba_DDoS"] + features[:6]].head(200))
st.download_button("Télécharger le CSV avec prédictions",
                   res.to_csv(index=False).encode("utf-8"),
                   file_name="predictions.csv", mime="text/csv")

with st.expander("Évaluation hors ligne du modèle (jeu de test)"):
    try:
        st.code(open("reports/metrics.txt").read())
    except FileNotFoundError:
        st.write("Fichier de métriques introuvable.")
    st.image("reports/figures/confusion_matrix.png")
    st.image("reports/figures/feature_importance.png")
