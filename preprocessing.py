import numpy as np
import pandas as pd

def clean(df):
    df = df.copy()
    df.columns = df.columns.str.strip()
    df = df.drop(columns=["Destination Port"], errors="ignore")
    for col in df.columns.drop("Label", errors="ignore"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.replace([np.inf, -np.inf], np.nan).dropna()

if __name__ == "__main__":
    raw = pd.read_csv("data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv")
    print("Avant :", raw.shape)
    df = clean(raw)
    print("Après valeurs invalides :", df.shape)
    df = df.drop_duplicates()
    print("Après doublons :", df.shape)
    print(df["Label"].value_counts())
    df.to_csv("data/flows_clean.csv", index=False)
