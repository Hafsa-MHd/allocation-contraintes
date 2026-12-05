"""Vérifie que optimize.py redonne les chiffres du README (capacité 150 h)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from optimize import (  # noqa: E402
    DEFAULT_CAPACITY,
    greedy_plan,
    load_demand,
    milp_plan,
    moving_average_forecast,
    run,
    total_cost,
)


def test_chiffres_du_readme(tmp_path):
    summary = run(DEFAULT_CAPACITY, out_dir=tmp_path)
    assert round(summary["cout_glouton"]) == 5420
    assert round(summary["cout_milp"]) == 4885
    assert round(summary["rupture_glouton"]) == 221
    assert round(summary["rupture_milp"]) == 189
    assert summary["gain_pct"] == 9.9
    assert (tmp_path / "plan.csv").exists() and (tmp_path / "couts.png").exists()


def test_programme_lineaire_respecte_la_capacite():
    forecast = moving_average_forecast(load_demand())
    plan = milp_plan(forecast, DEFAULT_CAPACITY)
    heures = {"A": 1.0, "B": 0.8, "C": 1.4}
    plan["heures"] = plan["production"] * plan["product"].map(heures)
    assert (plan.groupby("week")["heures"].sum() <= DEFAULT_CAPACITY * (1 + 1e-6)).all()


def test_programme_lineaire_ne_fait_pas_pire_que_le_glouton():
    # Le plan glouton est admissible pour le programme linéaire : son coût total est donc au moins aussi grand.
    forecast = moving_average_forecast(load_demand())
    for capacity in (100.0, 150.0, 200.0):
        assert total_cost(milp_plan(forecast, capacity)) <= total_cost(greedy_plan(forecast, capacity)) * (1 + 1e-6)

