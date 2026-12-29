"""Map data builders for TaazaLink v2.

Pure functions (no Streamlit import) so they are unit-testable. Coordinates
come from data.LOCATIONS and are approximate demo points for named places in
Greater Noida / Delhi NCR, not exact addresses. Points sharing a location
get a small deterministic offset so they do not hide each other.
"""

from __future__ import annotations

import math

from data import LOCATIONS
from engine import spoilage_risk
from i18n import t

# RGBA colours
SUPPLY_COLOR = [34, 160, 60, 200]      # green
DEMAND_COLOR = [40, 100, 220, 200]     # blue
EXPIRED_COLOR = [130, 130, 130, 200]   # grey
PROPOSED_COLOR = [240, 140, 20, 200]   # orange
CONFIRMED_COLOR = [20, 160, 90, 230]   # strong green


def _offset(index, total):
    """Small ring offset (degrees) so same-place points stay visible."""
    if total <= 1:
        return 0.0, 0.0
    angle = 2 * math.pi * index / total
    return 0.004 * math.sin(angle), 0.004 * math.cos(angle)


def _positions(items):
    """items: list of objects with .location -> list of (lat, lon)."""
    counts = {}
    for it in items:
        counts[it.location] = counts.get(it.location, 0) + 1
    seen = {}
    out = []
    for it in items:
        lat, lon = LOCATIONS[it.location]
        i = seen.get(it.location, 0)
        seen[it.location] = i + 1
        dlat, dlon = _offset(i, counts[it.location])
        out.append((lat + dlat, lon + dlon))
    return out


def build_map_points(lots, demands, lang="en"):
    """One dict per supply lot / demand, ready for pydeck or st.map."""
    points = []
    for lot, (lat, lon) in zip(lots, _positions(lots)):
        label, risk = spoilage_risk(lot)
        kind = "expired" if lot.expired else "supply"
        points.append({
            "lat": lat, "lon": lon, "kind": kind,
            "color": EXPIRED_COLOR if lot.expired else SUPPLY_COLOR,
            "radius": 260,
            "tooltip": (
                f"{t(lang, 'map_expired') if lot.expired else t(lang, 'map_supply')}"
                f" {lot.lot_id}: {lot.seller} · {lot.location} · "
                f"{lot.qty_remaining:.0f} kg · "
                f"Rs {lot.asking_price_per_kg:.0f}/kg · "
                f"{t(lang, 'col_grade')} {lot.quality_grade} · "
                f"{t(lang, 'col_risk')}: {t(lang, 'risk_' + label)} "
                f"({risk}/100)"),
        })
    for dem, (lat, lon) in zip(demands, _positions(demands)):
        points.append({
            "lat": lat, "lon": lon, "kind": "demand",
            "color": DEMAND_COLOR, "radius": 260,
            "tooltip": (
                f"{t(lang, 'map_demand')} {dem.demand_id}: {dem.buyer} · "
                f"{dem.location} · {dem.qty_remaining:.0f} kg · "
                f"max Rs {dem.max_price_per_kg:.0f}/kg · "
                f"{t(lang, 'col_min_grade')} {dem.min_quality_grade} · "
                f"{t(lang, 'col_needed_within')}: "
                f"{dem.needed_within_hours:.0f} h"),
        })
    return points


def build_route_lines(proposed, confirmed, lots, demands, lang="en"):
    """One dict per match route. Expired lots never get a route."""
    lot_by_id = {l.lot_id: l for l in lots}
    dem_by_id = {d.demand_id: d for d in demands}
    lines = []
    for matches, kind, color, key in (
            (proposed, "proposed", PROPOSED_COLOR, "map_proposed_route"),
            (confirmed, "confirmed", CONFIRMED_COLOR, "map_confirmed_route")):
        for m in matches:
            lot = lot_by_id.get(m.lot_id)
            dem = dem_by_id.get(m.demand_id)
            if lot is None or dem is None or lot.expired:
                continue
            slat, slon = LOCATIONS[lot.location]
            dlat, dlon = LOCATIONS[dem.location]
            lines.append({
                "kind": kind, "color": color,
                "source": [slon, slat], "target": [dlon, dlat],
                "tooltip": (f"{t(lang, key)}: {m.qty_kg:.0f} kg · "
                            f"{m.seller} → {m.buyer} · "
                            f"{m.distance_km} km"),
            })
    return lines
