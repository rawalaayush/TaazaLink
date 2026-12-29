"""TaazaLink matching engine.

Scores every supply-demand pair on distance, spoilage urgency, price fit,
quantity fit and quality, then allocates greedily from the best score down
(partial quantities allowed). A nearest-buyer baseline is included for the
validation comparison.

Simulation assumptions (stated openly, used only for the comparison):
- Average local transport speed 25 km/h plus 1 hour handling.
- Baseline process: each seller works their own lot in parallel, trying
  buyers nearest-first; each buyer tried takes 0.75 h of phone negotiation
  and that lot keeps ageing while its seller negotiates, so a lot can expire
  mid-process. Demand is taken first-come-first-served in listed lot order.
- TaazaLink process: all matches are computed at once and confirmed in
  parallel; a match is confirmed 1 hour after matching starts.
These are modelling assumptions for a prototype, not measured field data.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass

from data import LOCATIONS, QUALITY_GRADES, generate_dataset

TRANSPORT_KMH = 25.0
HANDLING_HOURS = 1.0
BASELINE_ATTEMPT_HOURS = 0.75
TAAZALINK_CONFIRM_HOURS = 1.0


def distance_km(loc_a: str, loc_b: str) -> float:
    lat1, lon1 = LOCATIONS[loc_a]
    lat2, lon2 = LOCATIONS[loc_b]
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def travel_hours(dist_km: float) -> float:
    return dist_km / TRANSPORT_KMH + HANDLING_HOURS


def spoilage_risk(lot) -> tuple:
    """Returns (label, 0-100 risk score). Higher = closer to spoiling."""
    left = lot.hours_left
    if left <= 0:
        return "EXPIRED", 100
    risk = max(0, min(99, round(100 - left * 1.6)))
    if left < 12:
        return "HIGH", risk
    if left < 30:
        return "MEDIUM", risk
    return "LOW", risk


def compatible(lot, demand, extra_age_hours=0.0) -> tuple:
    """Hard constraints. Returns (ok, reason_if_not)."""
    hours_left = lot.hours_left - extra_age_hours
    if hours_left <= 0:
        return False, "lot is expired/stale"
    if QUALITY_GRADES[lot.quality_grade] < QUALITY_GRADES[demand.min_quality_grade]:
        return False, "quality below buyer minimum"
    if lot.asking_price_per_kg > demand.max_price_per_kg:
        return False, "asking price above buyer maximum"
    eta = travel_hours(distance_km(lot.location, demand.location))
    if eta >= hours_left:
        return False, "cannot arrive before spoilage"
    if eta > demand.needed_within_hours:
        return False, "cannot arrive within buyer time window"
    return True, ""


def score_pair(lot, demand) -> dict:
    """0-100 component scores and weighted total for one pair."""
    dist = distance_km(lot.location, demand.location)
    distance_score = max(0.0, 100 - dist * 3.5)
    # Urgency: lots close to spoiling should be allocated first.
    urgency_score = max(0.0, min(100.0, 100 - lot.hours_left * 1.6))
    price_score = max(0.0, 100 * (1 - lot.asking_price_per_kg
                                  / (demand.max_price_per_kg * 1.25)))
    q_small = min(lot.qty_remaining, demand.qty_remaining)
    q_big = max(lot.qty_remaining, demand.qty_remaining) or 1
    quantity_score = 100 * q_small / q_big
    quality_gap = (QUALITY_GRADES[lot.quality_grade]
                   - QUALITY_GRADES[demand.min_quality_grade])
    quality_score = 100 - quality_gap * 20  # exact grade fit is most efficient
    total = (0.30 * distance_score + 0.25 * urgency_score
             + 0.20 * price_score + 0.15 * quantity_score
             + 0.10 * quality_score)
    return {"distance_km": round(dist, 1), "distance": round(distance_score),
            "urgency": round(urgency_score), "price": round(price_score),
            "quantity": round(quantity_score), "quality": round(quality_score),
            "total": round(total, 1)}


@dataclass
class Match:
    lot_id: str
    demand_id: str
    seller: str
    buyer: str
    qty_kg: float
    score: float
    distance_km: float
    risk_label: str
    risk_score: int
    confidence: str
    explanation: str
    status: str = "PROPOSED"   # PROPOSED / CONFIRMED / DECLINED


def _explain(lot, demand, qty, s, lang="en") -> str:
    if lang == "hi":
        return (f"{lot.seller} से {demand.buyer} ({demand.location}) को "
                f"{qty:.0f} kg: दूरी {s['distance_km']} km है, माल "
                f"{lot.hours_left:.0f} घंटे और चलेगा, दाम "
                f"रु. {lot.asking_price_per_kg:.0f}/kg खरीदार की "
                f"रु. {demand.max_price_per_kg:.0f}/kg सीमा के अंदर है, "
                f"गुणवत्ता {lot.quality_grade} माँगी गई कम से कम "
                f"{demand.min_quality_grade} को पूरा करती है, माल करीब "
                f"{travel_hours(s['distance_km']):.1f} घंटे में पहुँचेगा, "
                f"खरीदार के {demand.needed_within_hours:.0f} घंटे के समय "
                f"के अंदर।")
    return (f"{qty:.0f} kg from {lot.seller} to {demand.buyer} "
            f"({demand.buyer_type}, {demand.location}): {s['distance_km']} km away, "
            f"lot has {lot.hours_left:.0f} h of shelf life left, "
            f"price Rs {lot.asking_price_per_kg:.0f}/kg within buyer's "
            f"Rs {demand.max_price_per_kg:.0f}/kg limit, "
            f"grade {lot.quality_grade} meets minimum {demand.min_quality_grade}, "
            f"arrival in about {travel_hours(s['distance_km']):.1f} h, inside the "
            f"buyer's {demand.needed_within_hours:.0f} h window.")


def _min_cost_max_flow(lots, demands, excluded_pairs):
    """Max-flow allocation: first maximise total matched kg, then maximise
    total match score among maximum allocations. Pure-Python successive
    shortest augmenting paths (Bellman-Ford); the graph is tiny.
    Returns {(lot_id, demand_id): qty_kg}."""
    active_lots = [l for l in lots if not l.expired and l.qty_remaining > 0]
    active_dem = [d for d in demands if d.qty_remaining > 0]
    # node indexing: 0=source, 1..L lots, L+1..L+D demands, last=sink
    L, D = len(active_lots), len(active_dem)
    SRC, SNK = 0, L + D + 1
    graph = [[] for _ in range(SNK + 1)]  # edge: [to, capacity, cost, rev_index]

    def add_edge(u, v, cap, cost):
        graph[u].append([v, cap, cost, len(graph[v])])
        graph[v].append([u, 0.0, -cost, len(graph[u]) - 1])

    for i, lot in enumerate(active_lots):
        add_edge(SRC, 1 + i, lot.qty_remaining, 0)
    for j, dem in enumerate(active_dem):
        add_edge(1 + L + j, SNK, dem.qty_remaining, 0)
    pair_edges = {}
    for i, lot in enumerate(active_lots):
        for j, dem in enumerate(active_dem):
            if (lot.lot_id, dem.demand_id) in excluded_pairs:
                continue
            ok, _ = compatible(lot, dem)
            if not ok:
                continue
            cost = -int(round(score_pair(lot, dem)["total"] * 10))
            pair_edges[(i, j)] = (1 + i, len(graph[1 + i]))
            add_edge(1 + i, 1 + L + j, float("inf"), cost)

    while True:
        dist = [float("inf")] * (SNK + 1)
        prev = [None] * (SNK + 1)
        dist[SRC] = 0
        for _ in range(SNK + 1):
            updated = False
            for u in range(SNK + 1):
                if dist[u] == float("inf"):
                    continue
                for ei, e in enumerate(graph[u]):
                    if e[1] > 1e-9 and dist[u] + e[2] < dist[e[0]]:
                        dist[e[0]] = dist[u] + e[2]
                        prev[e[0]] = (u, ei)
                        updated = True
            if not updated:
                break
        if prev[SNK] is None:
            break
        bottleneck, node = float("inf"), SNK
        while node != SRC:
            u, ei = prev[node]
            bottleneck = min(bottleneck, graph[u][ei][1])
            node = u
        node = SNK
        while node != SRC:
            u, ei = prev[node]
            graph[u][ei][1] -= bottleneck
            rev = graph[u][ei][3]
            graph[node][rev][1] += bottleneck
            node = u

    flows = {}
    for (i, j), (u, ei) in pair_edges.items():
        # flow sent = capacity added on the reverse edge
        rev = graph[u][ei][3]
        sent = graph[graph[u][ei][0]][rev][1]
        if sent > 1e-9:
            flows[(active_lots[i].lot_id, active_dem[j].demand_id)] = sent
    return flows


def propose_matches(lots, demands, excluded_pairs=frozenset(), lang="en"):
    """Optimal allocation via min-cost max-flow. Does not mutate remaining
    quantities; the caller deducts quantities when a match is confirmed.
    `lang` ('en'/'hi') only changes the explanation wording."""
    lot_by_id = {l.lot_id: l for l in lots}
    dem_by_id = {d.demand_id: d for d in demands}
    flows = _min_cost_max_flow(lots, demands, excluded_pairs)
    ordered = sorted(flows.items(),
                     key=lambda kv: -score_pair(lot_by_id[kv[0][0]],
                                                dem_by_id[kv[0][1]])["total"])
    matches = []
    for (lot_id, demand_id), qty in ordered:
        lot, demand = lot_by_id[lot_id], dem_by_id[demand_id]
        s = score_pair(lot, demand)
        label, risk = spoilage_risk(lot)
        confidence = "High" if s["total"] >= 65 else "Medium" if s["total"] >= 50 else "Low"
        matches.append(Match(
            lot_id=lot.lot_id, demand_id=demand.demand_id,
            seller=lot.seller, buyer=demand.buyer, qty_kg=qty,
            score=s["total"], distance_km=s["distance_km"],
            risk_label=label, risk_score=risk, confidence=confidence,
            explanation=_explain(lot, demand, qty, s, lang=lang)))
    return matches


def pickup_plan(confirmed_matches, lots, demands):
    """Simulated collection plan: most urgent lots first, then nearest.
    Returns list of stop dicts with simulated time windows."""
    lot_by_id = {l.lot_id: l for l in lots}
    dem_by_id = {d.demand_id: d for d in demands}
    ordered = sorted(confirmed_matches,
                     key=lambda m: (lot_by_id[m.lot_id].hours_left, m.distance_km))
    stops, clock = [], 1.0  # start 1 h from now (loading/confirmation)
    for i, m in enumerate(ordered, 1):
        lot, dem = lot_by_id[m.lot_id], dem_by_id[m.demand_id]
        drive = m.distance_km / TRANSPORT_KMH
        stops.append({
            "stop": i, "lot": m.lot_id, "pickup_from": f"{lot.seller} ({lot.location})",
            "deliver_to": f"{dem.buyer} ({dem.location})", "qty_kg": m.qty_kg,
            "distance_km": m.distance_km,
            "pickup_window": f"T+{clock:.1f}h to T+{clock + 0.5:.1f}h",
            "delivery_by": f"T+{clock + 0.5 + drive:.1f}h",
            "shelf_life_left_at_delivery_h": round(
                lot.hours_left - (clock + 0.5 + drive), 1),
        })
        clock += 0.5 + drive  # 30 min stop + drive; single simulated vehicle
    return stops


# ---------------------------------------------------------------- validation
def _run_taazalink(lots, demands):
    matches = propose_matches(lots, demands)
    matched = sum(m.qty_kg for m in matches)
    quality = (sum(m.score * m.qty_kg for m in matches) / matched) if matched else 0
    return {"matched_kg": matched, "avg_match_quality": round(quality, 1),
            "avg_time_to_match_h": TAAZALINK_CONFIRM_HOURS if matches else None,
            "matches": len(matches)}


def _run_baseline(lots, demands):
    """Nearest-buyer baseline: lots in listed order, buyers tried nearest
    first, 0.75 h per attempt while the lot ages. Same hard constraints."""
    demand_left = {d.demand_id: d.qty_remaining for d in demands}
    matched, quality_sum, confirm_times = 0.0, 0.0, []
    for lot in lots:
        if lot.expired:
            continue
        clock = 0.0  # each seller negotiates their own lot in parallel
        supply_left = lot.qty_remaining
        buyers = sorted(demands,
                        key=lambda d: distance_km(lot.location, d.location))
        for demand in buyers:
            if supply_left <= 0:
                break
            if demand_left[demand.demand_id] <= 0:
                continue
            clock += BASELINE_ATTEMPT_HOURS
            ok, _ = compatible(lot, demand, extra_age_hours=clock)
            if not ok:
                continue
            qty = min(supply_left, demand_left[demand.demand_id])
            matched += qty
            quality_sum += score_pair(lot, demand)["total"] * qty
            confirm_times.append((clock, qty))
            supply_left -= qty
            demand_left[demand.demand_id] -= qty
    avg_time = (sum(t * q for t, q in confirm_times) / matched) if matched else None
    return {"matched_kg": matched,
            "avg_match_quality": round(quality_sum / matched, 1) if matched else 0,
            "avg_time_to_match_h": round(avg_time, 2) if avg_time else None,
            "matches": len(confirm_times)}


def run_validation(scenarios):
    """Runs both methods on identical generated markets. Honest numbers:
    whatever comes out is what gets reported."""
    rows = []
    for sc in scenarios:
        lots, demands = generate_dataset(seed=sc["seed"], **sc["kwargs"])
        total_supply = sum(l.qty_kg for l in lots)
        sellable = sum(l.qty_kg for l in lots if not l.expired)
        tz = _run_taazalink(copy.deepcopy(lots), copy.deepcopy(demands))
        bl = _run_baseline(copy.deepcopy(lots), copy.deepcopy(demands))
        for method, res in (("TaazaLink", tz), ("Nearest-buyer baseline", bl)):
            rows.append({
                "scenario": sc["name"], "method": method,
                "total_supply_kg": total_supply,
                "unsold_kg": round(total_supply - res["matched_kg"]),
                "matched_before_spoilage_pct": round(
                    100 * res["matched_kg"] / sellable, 1) if sellable else 0,
                "avg_time_to_match_h": res["avg_time_to_match_h"],
                "avg_match_quality": res["avg_match_quality"],
                "matches": res["matches"],
            })
    return rows
