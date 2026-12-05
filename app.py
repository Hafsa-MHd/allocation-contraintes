"""Démo interactive : on bouge la capacité, le plan se recalcule.

Lancement : streamlit run app.py
"""

import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from optimize import DEFAULT_CAPACITY, run

st.set_page_config(page_title="Allocation sous contraintes", layout="wide")
st.title("Allocation de production sous capacité")
st.caption("Prévision naïve + programme linéaire (PuLP). Projet personnel — Hafsa Mehdaoui, ENSEM.")

capacity = st.slider("Capacité hebdomadaire (heures machine)", 80, 280, int(DEFAULT_CAPACITY), 10)

# Les fichiers de la démo vont dans un dossier temporaire :
# output/ garde les résultats publiés (capacité 150 h).
with tempfile.TemporaryDirectory() as tmp:
    out_dir = Path(tmp)
    summary = run(capacity=float(capacity), out_dir=out_dir)
    c1, c2, c3 = st.columns(3)
    c1.metric("Coût de décision, glouton", f"{summary['cout_glouton']:.0f}")
    c2.metric("Coût de décision, programme linéaire", f"{summary['cout_milp']:.0f}")
    c3.metric("Gain", f"{summary['gain_pct']:.1f} %")
    st.image(str(out_dir / "couts.png"), caption="Coût par semaine")
    plan = pd.read_csv(out_dir / "plan.csv")

st.subheader("Plan du programme linéaire")
st.dataframe(plan[plan["policy"] == "milp"], hide_index=True)

st.markdown(
    "Le glouton produit la demande prévue, borné par la capacité. "
    "Le programme linéaire répartit la production dans le temps pour éviter les ruptures coûteuses."
)
