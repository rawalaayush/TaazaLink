"""TaazaLink tests. Run with plain python or pytest:
    python tests/test_engine.py
    pytest tests/            (if pytest is installed)
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from data import LOCATIONS, SCENARIOS, Demand, SupplyLot, generate_dataset
from engine import pickup_plan, propose_matches, run_validation
from i18n import STRINGS, t
from mapview import EXPIRED_COLOR, build_map_points, build_route_lines
from parser import parse_entry


def lot(lot_id="L1", qty=200, loc="Dadri", age=5, shelf=72, price=18, grade="B"):
    return SupplyLot(lot_id=lot_id, seller=f"Seller {lot_id}", seller_type="Farmer",
                     qty_kg=qty, location=loc, harvested_hours_ago=age,
                     shelf_life_hours=shelf, asking_price_per_kg=price,
                     quality_grade=grade)


def demand(demand_id="D1", qty=150, loc="Pari Chowk", window=24, price=25, grade="B"):
    return Demand(demand_id=demand_id, buyer=f"Buyer {demand_id}",
                  buyer_type="Kirana", qty_kg=qty, location=loc,
                  needed_within_hours=window, max_price_per_kg=price,
                  min_quality_grade=grade)


def test_matching_produces_explained_partial_match():
    matches = propose_matches([lot(qty=200)], [demand(qty=150)])
    assert len(matches) == 1
    assert matches[0].qty_kg == 150  # partial: 50 kg remainder stays listed
    assert "km away" in matches[0].explanation
    assert matches[0].risk_label in ("LOW", "MEDIUM", "HIGH")


def test_stale_supply_excluded_never_matched():
    stale = lot(lot_id="L9", age=80, shelf=72)  # expired
    fresh = lot(lot_id="L8", qty=100)
    matches = propose_matches([stale, fresh], [demand(qty=300)])
    assert all(m.lot_id != "L9" for m in matches)
    assert sum(m.qty_kg for m in matches) == 100


def test_price_and_quality_constraints_respected():
    expensive = lot(lot_id="L1", price=40)          # above buyer max 25
    low_grade = lot(lot_id="L2", grade="C")         # below buyer min B
    matches = propose_matches([expensive, low_grade], [demand()])
    assert matches == []


def test_decline_triggers_rematch_to_next_buyer():
    lots = [lot(qty=100)]
    demands = [demand("D1", qty=100, loc="Dadri"),          # nearest
               demand("D2", qty=100, loc="Pari Chowk")]     # next best
    first = propose_matches(lots, demands)
    assert len(first) == 1
    declined = {(first[0].lot_id, first[0].demand_id)}
    second = propose_matches(lots, demands, excluded_pairs=frozenset(declined))
    assert len(second) == 1
    assert second[0].demand_id != first[0].demand_id
    assert second[0].qty_kg == 100


def test_quantity_change_partial_and_remainder():
    lots = [lot(qty=300)]
    demands = [demand("D1", qty=120), demand("D2", qty=100, loc="Kasna")]
    matches = propose_matches(lots, demands)
    assert sum(m.qty_kg for m in matches) == 220  # 80 kg remainder unmatched


def test_parser_supply_hinglish():
    p = parse_entry("Mere paas 200 kg tamatar hai, Dadri se, kal toda tha, "
                    "18 rupay kilo, achhi quality")
    assert p["kind"] == "supply"
    assert p["qty_kg"] == 200 and p["price_per_kg"] == 18
    assert p["location"] == "Dadri" and p["quality_grade"] == "A"
    assert p["harvested_hours_ago"] == 24 and p["missing"] == []


def test_parser_demand_hinglish_and_quintal():
    p = parse_entry("Mujhe 100 kg tamatar chahiye Pari Chowk par, kal tak, "
                    "25 rupay se zyada nahi, grade B ya upar")
    assert p["kind"] == "demand" and p["qty_kg"] == 100
    assert p["location"] == "Pari Chowk" and p["needed_within_hours"] == 24
    q = parse_entry("2 quintal tamatar bechna hai Kasna mein, aaj toda, "
                    "grade A, 20 rs/kg")
    assert q["qty_kg"] == 200 and q["location"] == "Kasna"


def test_pickup_plan_simulated_windows():
    lots, demands = [lot(qty=100)], [demand(qty=100)]
    matches = propose_matches(lots, demands)
    matches[0].status = "CONFIRMED"
    stops = pickup_plan(matches, lots, demands)
    assert len(stops) == 1
    assert stops[0]["shelf_life_left_at_delivery_h"] > 0
    assert "T+" in stops[0]["pickup_window"]


def test_validation_five_plus_scenarios_both_methods():
    rows = run_validation(SCENARIOS)
    scenarios = {r["scenario"] for r in rows}
    assert len(scenarios) >= 5
    for name in scenarios:
        methods = {r["method"] for r in rows if r["scenario"] == name}
        assert methods == {"TaazaLink", "Nearest-buyer baseline"}
    # TaazaLink maximises matched kg, so it can never leave more unsold
    # than any other feasible allocation, including the baseline.
    for name in scenarios:
        tz = next(r for r in rows if r["scenario"] == name
                  and r["method"] == "TaazaLink")
        bl = next(r for r in rows if r["scenario"] == name
                  and r["method"] == "Nearest-buyer baseline")
        assert tz["unsold_kg"] <= bl["unsold_kg"], name


def test_dataset_deterministic():
    a_lots, a_dem = generate_dataset(seed=42)
    b_lots, b_dem = generate_dataset(seed=42)
    assert [l.qty_kg for l in a_lots] == [l.qty_kg for l in b_lots]
    assert [d.qty_kg for d in a_dem] == [d.qty_kg for d in b_dem]


def test_all_locations_have_valid_coordinates():
    # Every named place has approximate Greater Noida / Delhi NCR coords.
    assert len(LOCATIONS) >= 8
    for name, (lat, lon) in LOCATIONS.items():
        assert 28.0 < lat < 28.9, name
        assert 77.1 < lon < 77.8, name
    lots, demands = generate_dataset(seed=42)
    assert all(l.location in LOCATIONS for l in lots)
    assert all(d.location in LOCATIONS for d in demands)


def test_i18n_dictionary_complete_both_languages():
    assert set(STRINGS) == {"en", "hi"}
    assert set(STRINGS["en"]) == set(STRINGS["hi"])
    for lang in ("en", "hi"):
        for key, value in STRINGS[lang].items():
            assert isinstance(value, str) and value.strip(), (lang, key)
    # Formatting placeholders must match across languages.
    import string
    fmt = string.Formatter()
    for key in STRINGS["en"]:
        en_fields = {f for _, f, _, _ in fmt.parse(STRINGS["en"][key]) if f}
        hi_fields = {f for _, f, _, _ in fmt.parse(STRINGS["hi"][key]) if f}
        assert en_fields == hi_fields, key
    assert t("hi", "tab_map") != t("en", "tab_map")
    assert "जोड़" in t("hi", "tab_matches")


def test_hindi_match_explanation():
    matches = propose_matches([lot(qty=200)], [demand(qty=150)], lang="hi")
    assert len(matches) == 1 and matches[0].qty_kg == 150
    assert "दूरी" in matches[0].explanation
    assert "km away" not in matches[0].explanation


def test_map_points_and_routes_expired_distinct_never_routed():
    stale = lot(lot_id="L9", age=80, shelf=72)
    fresh = lot(lot_id="L8", qty=100)
    lots, demands = [stale, fresh], [demand(qty=300)]
    points = build_map_points(lots, demands, lang="hi")
    assert len(points) == 3
    expired_pts = [p for p in points if p["kind"] == "expired"]
    assert len(expired_pts) == 1
    assert expired_pts[0]["color"] == EXPIRED_COLOR
    assert {p["kind"] for p in points} == {"expired", "supply", "demand"}
    matches = propose_matches(lots, demands)
    lines = build_route_lines(matches, [], lots, demands)
    assert lines and all("L9" not in ln["tooltip"] for ln in lines)
    assert all(ln["kind"] == "proposed" for ln in lines)


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items())
             if n.startswith("test_") and callable(f)]
    failures = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"FAIL {name}: {exc!r}")
    print(f"\n{len(tests) - failures}/{len(tests)} tests passed")
    sys.exit(1 if failures else 0)
