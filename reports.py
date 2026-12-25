"""The pages that runs leave in the project's results, one for the analysis and one for the sizing.

PERD draws them without a workspace, so they hold what a reader needs to judge a run later,
namely its inputs, the bills, the investment figures and the battery's health.
"""

from __future__ import annotations

import json
from typing import Any

import perdlit as pl

import views


def _investments(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {
            "Investment": row["label"],
            "Cost": views.money(row["capex"]),
            "NPV": views.money(row["npv"]),
            "AROI": views.pct(row["aroi_pct"]),
            "Payback": views.payback(row),
        }
        for row in rows
    ]


def analysis(run: pl.Run) -> None:
    """One year of the battery, the five appraisals and the battery's health."""
    if not run.outputs:
        return
    data = json.loads(run.result)
    s = data["summary"]
    rows = data["cba"]
    if data["system_type"] == "battery_only":
        rows = [row for row in rows if row["label"].startswith("BESS")]
    with pl.cell(1, 1, width=12):
        pl.caption(views.analysis_inputs(data["inputs"]))
    figures = (
        ("Bill with PV and BESS", views.money(s["bill_pv_bess"]), "a year"),
        ("Saving", views.money(s["bill_no_pv_no_bess"] - s["bill_pv_bess"]), "a year, against no PV and no BESS"),
        ("Self-sufficiency", views.pct(s["self_sufficiency_with_bess_pct"]), f"{views.pct(s['self_sufficiency_without_bess_pct'])} without BESS"),
        ("Battery health", views.pct(s["soh_pct"]), "after one year"),
    )
    for i, (label, value, note) in enumerate(figures):
        with pl.cell(1 + 3 * i, 2, width=3, height=2):
            pl.metric(label, value, delta=note)
    with pl.cell(1, 4, width=5, height=6):
        pl.bar_chart(
            [("No PV, no BESS", s["bill_no_pv_no_bess"]), ("PV", s["bill_pv_no_bess"]), ("PV and BESS", s["bill_pv_bess"])],
            labels=["", "Electricity bill, £ a year"],
        )
    with pl.cell(6, 4, width=7, height=6):
        pl.table(_investments(rows))
    series, tau = data["series"], data["tau"]
    health = series["soh_daily"]
    with pl.cell(1, 10, width=6, height=5):
        pl.line_chart(
            {"day": list(range(1, len(health) + 1)), "soh": [round(v, 3) for v in health]},
            x="day",
            y="soh",
            labels=["day of the year", "State of health, %"],
        )
    week = round(7 * 24 * tau / series["stride"])
    middle = len(series["net"]) // 2
    span = range(middle, min(middle + week, len(series["net"])))
    with pl.cell(7, 10, width=6, height=5):
        pl.line_chart(
            [[round(i * series["stride"] / tau / 24, 3), series["net"][i], series["net_with_bess"][i]] for i in span],
            y=[1, 2],
            labels=["day of the year, a week in July", "Power from the grid, kW"],
            legend=["Without BESS", "With BESS"],
        )


def sizing(run: pl.Run) -> None:
    """The sizes of the largest NPV, and the batteries over the project's life."""
    if not run.outputs or run.last[0] != "result":
        return
    data = json.loads(run.last[3])
    units = data["bess_units"]
    with pl.cell(1, 1, width=12):
        pl.caption(views.sizing_inputs(data["inputs"]))
    figures = [
        ("PV size (fixed)" if data["mode"] == "bess" else "Best PV size", f"{data['pv_size_kwp']:.1f} kWp"),
        ("NPV of the PV" if data["mode"] != "pv" else "NPV of PV and BESS", views.money(data["pv_npv"])),
    ]
    if units:
        figures += [
            ("Project NPV, batteries by warranty", views.money(data["project_npv"])),
            ("Project NPV, batteries by their health", views.money(data["project_npv_soh"])),
        ]
    for i, (label, value) in enumerate(figures):
        with pl.cell(1 + 3 * i, 2, width=3, height=2):
            pl.metric(label, value)
    row = 4
    for title, found, years in (
        ("Batteries replaced at the end of their warranty", units, data["install_years"]),
        ("Batteries replaced at the end of their health", data["soh_bess_units"], data["soh_install_years"]),
    ):
        if not found:
            continue
        with pl.cell(1, row, width=12):
            pl.subheader(title)
        with pl.cell(1, row + 1, width=5, height=4):
            pl.bar_chart(
                [(str(year), unit["capacity_kwh"]) for year, unit in zip(years, found)],
                labels=["installed in", "Capacity, kWh"],
            )
        with pl.cell(6, row + 1, width=7, height=4):
            pl.table(
                [
                    {
                        "Installed": str(year),
                        "Capacity, kWh": round(unit["capacity_kwh"], 1),
                        "Power, kW": round(unit["power_kw"], 1),
                        "NPV": views.money(unit["npv"]),
                        "AROI": views.pct(unit["aroi_pct"]),
                    }
                    for year, unit in zip(years, found)
                ]
            )
        row += 5
