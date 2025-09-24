from typing import Dict

import matplotlib.pyplot as plt
import streamlit as st


def _pretty_name(indic: str) -> str:
    #gdp_monthly_growth -> Gdp monthly growth
    return indic.replace("_", " ").capitalize()


def plot_indicator_comparison(
    indicator_name: str, sim_value: float | int, real_value: float | int
) -> None:
    fig, ax = plt.subplots(figsize=(4, 4))

    ax.bar(
        ["Simulation", "Réalité"],
        [sim_value, real_value],
        width=0.55,
        color=["#1f77b4", "#ff7f0e"],
    )

    ax.set_title(_pretty_name(indicator_name))
    ax.set_ylabel("") 

    for x, v in enumerate([sim_value, real_value]):
        ax.text(x, v, f"{v:.2f}", ha="center", va="bottom", fontsize=8)

    st.pyplot(fig, clear_figure=True)
