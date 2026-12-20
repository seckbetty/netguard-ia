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

seuil = st.slider("Seuil d'alerte (probabilité estimée de DDoS)", 0.05, 0.95, 0.50, 0.05,
                  help="Un flux déclenche une alerte si sa probabilité de DDoS est supérieure ou égale à ce seuil.")

res["Ligne_fichier"] = res.index + 2  # +2 : en-tête + numérotation à partir de 1
res["Alerte"] = res["Proba_DDoS"] >= seuil


def niveau(p):
    if p >= 0.90:
        return "Élevé"
    if p >= 0.70:
        return "Moyen"
    return "Faible"


res["Niveau"] = np.where(res["Alerte"], res["Proba_DDoS"].apply(niveau), "")

n = len(res)
n_attack = int((res["Prediction"] == "DDoS").sum())
n_alert = int(res["Alerte"].sum())
part_alert = 100 * n_alert / n

c1, c2, c3, c4 = st.columns(4)
c1.metric("Lignes analysées", n)
c2.metric("Flux classés DDoS", n_attack)
c3.metric("Alertes (selon le seuil)", n_alert)
c4.metric("Part en alerte", f"{part_alert:.1f} %")

st.subheader("Alertes")
if n_alert == 0:
    st.success("Aucune alerte : aucun flux n'atteint le seuil choisi.")
elif part_alert < 20:
    st.warning(f"Alerte faible : {n_alert} flux suspects sur {n} ({part_alert:.1f} %).")
else:
    st.error(f"ALERTE : {n_alert} flux suspects sur {n} ({part_alert:.1f} %). "
             "Comportement compatible avec une attaque DDoS.")

if n_alert > 0:
    n_high = int((res["Niveau"] == "Élevé").sum())
    n_mid = int((res["Niveau"] == "Moyen").sum())
    n_low = int((res["Niveau"] == "Faible").sum())
    st.write(f"Niveau élevé : {n_high} | Niveau moyen : {n_mid} | Niveau faible : {n_low}")

    alertes = res[res["Alerte"]].sort_values("Proba_DDoS", ascending=False)
    st.write("Flux en alerte (les plus probables d'abord, 200 premiers affichés) :")
    st.dataframe(alertes[["Ligne_fichier", "Niveau", "Proba_DDoS"] + features[:6]].head(200))
    st.download_button("Télécharger uniquement les alertes",
                       alertes.drop(columns=["Alerte"]).to_csv(index=False).encode("utf-8"),
                       file_name="alertes.csv", mime="text/csv")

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

st.subheader("Tous les résultats")
st.dataframe(res[["Ligne_fichier", "Prediction", "Proba_DDoS", "Niveau"] + features[:6]].head(200))
st.download_button("Télécharger le CSV avec prédictions",
                   res.drop(columns=["Alerte"]).to_csv(index=False).encode("utf-8"),
                   file_name="predictions.csv", mime="text/csv")

with st.expander("Évaluation hors ligne du modèle (jeu de test)"):
    try:
        st.code(open("reports/metrics.txt").read())
    except FileNotFoundError:
        st.write("Fichier de métriques introuvable.")
    st.image("reports/figures/confusion_matrix.png")
    st.image("reports/figures/feature_importance.png")
