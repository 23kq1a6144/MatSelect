"""Offline fallback: looks up the local dataset when live APIs return nothing."""
import csv
import re
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "data" / "materials_reference.csv"
NOTE = ("Live sources produced no usable evidence. These are unverified typical values near 25 °C from a local "
        "dataset. They are not literature evidence and do not count as a verified match.")


def load():
    with open(PATH, encoding="utf-8") as f:
        return [{**r, "value": float(r["value"])} for r in csv.DictReader(f)]


def fallback(req, limit=10):
    rows = load()
    prop = req["property"]
    density = {r["material"]: r["value"] for r in rows if r["property"] == "Density"}
    threshold = req.get("threshold") or 0
    max_density = req.get("max_density") or 0
    wanted = {c.lower() for c in req.get("candidates") or []}
    hits = [
        r for r in rows
        if r["property"] == prop
        and (r["value"] <= threshold if prop == "Density" and threshold else r["value"] >= threshold)
        and (not max_density or density.get(r["material"], 1e9) <= max_density)
        and (not wanted or r["material"].lower() in wanted)
    ]
    hits.sort(key=lambda r: r["value"], reverse=prop != "Density")
    return {"note": NOTE, "property": prop, "matches": hits[:limit]}


def answer(question):
    q = question.lower()
    found = [r for r in load()
             if r["property"].lower() in q
             and re.search(rf"(?<![\w-]){re.escape(r['material'].lower())}(?![\w-])", q)]
    if not found:
        return "Not in the offline dataset. Name one material and one property."
    r = max(found, key=lambda x: len(x["material"]))
    return f"{r['material']}: about {r['value']:g} {r['unit']} ({r['property'].lower()}, near 25 °C, unverified)."


if __name__ == "__main__":
    print(answer(input("Question: ")))
