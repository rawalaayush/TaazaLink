"""TaazaLink v2 — India AI Fest 2027, Problem Statement 4.
Team PunkkX: Aayush Rawal + Rohit Kumar.

v2 adds a market map (supply/demand points + match routes, approximate demo
coordinates) and an English / Hindi (Devanagari) UI toggle.

Run:  pip install -r requirements.txt
      streamlit run app.py
"""

import os

import pandas as pd
import streamlit as st

# On Streamlit Community Cloud the optional Gemini key lives in app secrets;
# bridge it to the environment variable the parser checks. Locally, a plain
# GEMINI_API_KEY environment variable works too. Never required.
try:
    if not os.environ.get("GEMINI_API_KEY") and "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = str(st.secrets["GEMINI_API_KEY"])
except Exception:
    pass

from data import LOCATIONS, SCENARIOS, Demand, SupplyLot, generate_dataset
from engine import pickup_plan, propose_matches, run_validation, spoilage_risk
from i18n import t
from mapview import build_map_points, build_route_lines
from parser import gemini_available, parse_entry_optional_gemini

st.set_page_config(page_title="TaazaLink", page_icon="🍅", layout="wide")

# Accessibility: larger text and full-width, easy-to-tap buttons.
st.markdown(
    """<style>
    html, body, [class*="css"] { font-size: 18px; }
    .stButton > button { width: 100%; padding: 0.7em 1em; font-size: 1.05rem;
                         border-radius: 10px; }
    </style>""",
    unsafe_allow_html=True)


def init_state():
    if "lots" not in st.session_state:
        lots, demands = generate_dataset(seed=42)
        st.session_state.lots = lots
        st.session_state.demands = demands
        st.session_state.confirmed = []
        st.session_state.declined_pairs = set()
        st.session_state.proposed = []
        st.session_state.offline = False
        st.session_state.queue = []
        st.session_state.pending_parse = None
        st.session_state.counter = 100
    if "lang" not in st.session_state:
        st.session_state.lang = "en"


init_state()
ss = st.session_state

# Language toggle at the very top of the sidebar; persists in session state
# and never resets data or matches.
with st.sidebar:
    choice = st.radio("🌐 " + t(ss.lang, "language"),
                      ["English", "हिन्दी"],
                      index=0 if ss.lang == "en" else 1,
                      horizontal=True, key="lang_radio")
    new_lang = "en" if choice == "English" else "hi"
    if new_lang != ss.lang:
        ss.lang = new_lang
        if ss.proposed:  # same allocation, explanations in the new language
            ss.proposed = propose_matches(
                ss.lots, ss.demands,
                excluded_pairs=frozenset(ss.declined_pairs), lang=ss.lang)
        st.rerun()

LANG = ss.lang


def T(key, **kwargs):
    return t(LANG, key, **kwargs)


def refresh_proposals():
    ss.proposed = propose_matches(ss.lots, ss.demands,
                                 excluded_pairs=frozenset(ss.declined_pairs),
                                 lang=LANG)


def add_entry(entry):
    """entry is a SupplyLot or Demand; queued instead while 'offline'."""
    if ss.offline:
        ss.queue.append(entry)
        st.warning(T("offline_queued"))
    elif isinstance(entry, SupplyLot):
        ss.lots.append(entry)
        st.success(T("supply_added", id=entry.lot_id))
    else:
        ss.demands.append(entry)
        st.success(T("demand_added", id=entry.demand_id))


st.title("🍅 TaazaLink")
st.caption(T("caption"))

with st.sidebar:
    st.header(T("connectivity"))
    ss.offline = st.toggle(T("offline_toggle"), value=ss.offline,
                           help=T("offline_help"))
    st.write(T("queued", n=len(ss.queue)))
    if ss.queue and not ss.offline:
        if st.button(T("sync_now")):
            for entry in ss.queue:
                (ss.lots if isinstance(entry, SupplyLot)
                 else ss.demands).append(entry)
            st.success(T("synced", n=len(ss.queue)))
            ss.queue = []
            st.rerun()
    elif ss.queue:
        st.info(T("sync_hint"))
    st.divider()
    st.header(T("parser_header"))
    st.write(T("parser_gemini") if gemini_available() else T("parser_offline"))
    st.divider()
    if st.button(T("reset")):
        lang = ss.lang
        for key in list(ss.keys()):
            del ss[key]
        ss.lang = lang
        st.rerun()

tab_dash, tab_map, tab_add, tab_match, tab_pickup, tab_valid = st.tabs(
    [T("tab_market"), T("tab_map"), T("tab_add"), T("tab_matches"),
     T("tab_pickup"), T("tab_validation")])

# ---------------------------------------------------------------- dashboard
with tab_dash:
    total_supply = sum(l.qty_remaining for l in ss.lots)
    total_demand = sum(d.qty_remaining for d in ss.demands)
    expired = [l for l in ss.lots if l.expired]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(T("metric_supply"), f"{total_supply:.0f} kg")
    c2.metric(T("metric_demand"), f"{total_demand:.0f} kg")
    c3.metric(T("metric_confirmed"), len(ss.confirmed))
    c4.metric(T("metric_expired"), len(expired))
    if expired:
        st.error(T("stale_flagged")
                 + ", ".join(f"{l.lot_id} ({l.seller}, {l.qty_remaining:.0f} kg)"
                             for l in expired))

    st.subheader(T("supply_lots"))
    st.dataframe(pd.DataFrame([{
        T("col_lot"): l.lot_id, T("col_seller"): l.seller,
        T("col_type"): T("type_" + l.seller_type),
        T("col_qty_left"): l.qty_remaining, T("col_location"): l.location,
        T("col_harvested"): l.harvested_hours_ago,
        T("col_shelf_left"): round(l.hours_left, 1),
        T("col_risk"): f"{T('risk_' + spoilage_risk(l)[0])} "
                       f"({spoilage_risk(l)[1]}/100)",
        T("col_price"): l.asking_price_per_kg, T("col_grade"): l.quality_grade,
    } for l in ss.lots]), use_container_width=True, hide_index=True)

    st.subheader(T("buyer_demand"))
    st.dataframe(pd.DataFrame([{
        T("col_demand"): d.demand_id, T("col_buyer"): d.buyer,
        T("col_type"): T("type_" + d.buyer_type),
        T("col_qty_left"): d.qty_remaining, T("col_location"): d.location,
        T("col_needed_within"): d.needed_within_hours,
        T("col_max_price"): d.max_price_per_kg,
        T("col_min_grade"): d.min_quality_grade,
    } for d in ss.demands]), use_container_width=True, hide_index=True)

    with st.expander(T("change_qty")):
        st.write(T("change_qty_help"))
        lot_ids = [l.lot_id for l in ss.lots if not l.expired]
        chosen = st.selectbox(T("lot_label"), lot_ids)
        new_qty = st.number_input(T("new_qty"), min_value=0.0, step=10.0)
        if st.button(T("update_qty")):
            for l in ss.lots:
                if l.lot_id == chosen:
                    l.qty_remaining = new_qty
            st.success(T("qty_updated", lot=chosen, qty=new_qty))
            st.rerun()

# ---------------------------------------------------------------------- map
with tab_map:
    st.subheader(T("map_title"))
    st.write(T("map_help"))
    points = build_map_points(ss.lots, ss.demands, lang=LANG)
    lines = build_route_lines(ss.proposed, ss.confirmed, ss.lots, ss.demands,
                              lang=LANG)
    try:
        import pydeck as pdk

        layers = []
        if lines:
            layers.append(pdk.Layer(
                "LineLayer", pd.DataFrame(lines),
                get_source_position="source", get_target_position="target",
                get_color="color", get_width=4, width_min_pixels=2,
                pickable=True))
        layers.append(pdk.Layer(
            "ScatterplotLayer", pd.DataFrame(points),
            get_position=["lon", "lat"], get_fill_color="color",
            get_radius="radius", radius_min_pixels=6, pickable=True,
            stroked=True, get_line_color=[255, 255, 255, 220],
            line_width_min_pixels=1))
        centre_lat = sum(p["lat"] for p in points) / len(points)
        centre_lon = sum(p["lon"] for p in points) / len(points)
        deck = pdk.Deck(
            layers=layers,
            initial_view_state=pdk.ViewState(
                latitude=centre_lat, longitude=centre_lon, zoom=10),
            tooltip={"text": "{tooltip}"},
            map_provider="carto", map_style="light")
        st.pydeck_chart(deck, use_container_width=True)
    except Exception:
        st.warning(T("map_fallback"))
        st.map(pd.DataFrame(points)[["lat", "lon"]])
    st.caption("🟢 " + T("map_supply") + " · 🔵 " + T("map_demand")
               + " · ⚪ " + T("map_expired")
               + " · 🟠 " + T("map_proposed_route")
               + " · 🟩 " + T("map_confirmed_route"))
    if not lines:
        st.info(T("map_no_routes"))

# ---------------------------------------------------------------- add entry
with tab_add:
    st.subheader(T("add_title"))
    st.write(T("add_examples"))
    free_text = st.text_area(T("your_entry"), height=90,
                             placeholder=T("entry_placeholder"))
    if st.button(T("understand")):
        if free_text.strip():
            ss.pending_parse = parse_entry_optional_gemini(free_text)
        else:
            st.warning(T("type_first"))

    if ss.pending_parse:
        p = ss.pending_parse
        confidence = (T("conf_" + p["confidence"])
                      if p["confidence"] in ("High", "Medium", "Low")
                      else p["confidence"])
        st.info(T("parser_used", parser=p["parser"], confidence=confidence)
                + (T("missing", fields=", ".join(p["missing"]))
                   if p["missing"] else ""))
        st.write(T("check_details"))
        name = st.text_input(
            T("your_name"),
            value=T("new_farmer") if p["kind"] == "supply" else T("new_buyer"))
        col1, col2 = st.columns(2)
        qty = col1.number_input(T("quantity_kg"), min_value=1.0,
                                value=float(p.get("qty_kg") or 100))
        price = col2.number_input(
            T("price_asking") if p["kind"] == "supply" else T("price_max"),
            min_value=1.0, value=float(p.get("price_per_kg") or 20))
        locations = list(LOCATIONS)
        loc = col1.selectbox(T("location"), locations,
                             index=locations.index(p["location"])
                             if p.get("location") in locations else 0)
        grade = col2.selectbox(T("quality_grade"), ["A", "B", "C"],
                               index=["A", "B", "C"].index(p["quality_grade"])
                               if p.get("quality_grade") in "ABC" else 1)
        if p["kind"] == "supply":
            age = st.number_input(T("harvested_hours"), min_value=0.0,
                                  value=float(p.get("harvested_hours_ago") or 3))
        else:
            window = st.number_input(T("needed_hours"), min_value=1.0,
                                     value=float(p.get("needed_within_hours") or 24))
        ok_col, cancel_col = st.columns(2)
        if ok_col.button(T("save_correct")):
            ss.counter += 1
            if p["kind"] == "supply":
                add_entry(SupplyLot(
                    lot_id=f"L{ss.counter}", seller=f"{name} ({loc})",
                    seller_type="Farmer", qty_kg=qty, location=loc,
                    harvested_hours_ago=age, shelf_life_hours=72,
                    asking_price_per_kg=price, quality_grade=grade))
            else:
                add_entry(Demand(
                    demand_id=f"D{ss.counter}", buyer=name, buyer_type="Kirana",
                    qty_kg=qty, location=loc, needed_within_hours=window,
                    max_price_per_kg=price, min_quality_grade=grade))
            ss.pending_parse = None
            st.rerun()
        if cancel_col.button(T("cancel")):
            ss.pending_parse = None
            st.rerun()

    st.divider()
    form_col1, form_col2 = st.columns(2)
    with form_col1:
        st.subheader(T("add_supply_form"))
        with st.form("supply_form"):
            s_name = st.text_input(T("seller_name"), T("new_farmer"))
            s_type = st.selectbox(T("seller_type"), ["Farmer", "Aggregator"],
                                  format_func=lambda v: T("type_" + v))
            s_qty = st.number_input(T("quantity_kg"), 1.0, 5000.0, 200.0)
            s_loc = st.selectbox(T("location"), list(LOCATIONS), key="s_loc")
            s_age = st.number_input(T("harvested_ago"), 0.0, 200.0, 5.0)
            s_price = st.number_input(T("asking_price"), 1.0, 200.0, 18.0)
            s_grade = st.selectbox(T("quality_grade"), ["A", "B", "C"], index=1)
            if st.form_submit_button(T("add_supply_btn")):
                ss.counter += 1
                add_entry(SupplyLot(
                    lot_id=f"L{ss.counter}", seller=f"{s_name} ({s_loc})",
                    seller_type=s_type, qty_kg=s_qty, location=s_loc,
                    harvested_hours_ago=s_age, shelf_life_hours=72,
                    asking_price_per_kg=s_price, quality_grade=s_grade))
                st.rerun()
    with form_col2:
        st.subheader(T("add_demand_form"))
        with st.form("demand_form"):
            d_name = st.text_input(T("buyer_name"), T("new_buyer"))
            d_type = st.selectbox(T("buyer_type"),
                                  ["Kirana", "Restaurant", "Institution"],
                                  format_func=lambda v: T("type_" + v))
            d_qty = st.number_input(T("qty_needed"), 1.0, 5000.0, 150.0)
            d_loc = st.selectbox(T("location"), list(LOCATIONS), key="d_loc")
            d_window = st.number_input(T("needed_hours"), 1.0, 96.0, 24.0)
            d_price = st.number_input(T("max_price"), 1.0, 200.0, 25.0)
            d_grade = st.selectbox(T("minimum_grade"), ["A", "B", "C"], index=1)
            if st.form_submit_button(T("add_demand_btn")):
                ss.counter += 1
                add_entry(Demand(
                    demand_id=f"D{ss.counter}", buyer=d_name, buyer_type=d_type,
                    qty_kg=d_qty, location=d_loc,
                    needed_within_hours=d_window, max_price_per_kg=d_price,
                    min_quality_grade=d_grade))
                st.rerun()

# ------------------------------------------------------------------- matches
with tab_match:
    st.write(T("matches_help"))
    if st.button(T("find_matches")):
        refresh_proposals()
        st.rerun()

    if ss.proposed:
        st.subheader(T("proposed_matches", n=len(ss.proposed),
                       qty=sum(m.qty_kg for m in ss.proposed)))
        for idx, m in enumerate(ss.proposed):
            with st.container(border=True):
                st.markdown(T("match_line", qty=m.qty_kg, seller=m.seller,
                              buyer=m.buyer, score=m.score,
                              confidence=T("conf_" + m.confidence),
                              risk=T("risk_" + m.risk_label),
                              risk_score=m.risk_score))
                st.write(m.explanation)
                b1, b2 = st.columns(2)
                if b1.button(T("confirm_match"), key=f"confirm_{idx}"):
                    m.status = "CONFIRMED"
                    ss.confirmed.append(m)
                    for l in ss.lots:
                        if l.lot_id == m.lot_id:
                            l.qty_remaining -= m.qty_kg
                    for d in ss.demands:
                        if d.demand_id == m.demand_id:
                            d.qty_remaining -= m.qty_kg
                    refresh_proposals()
                    st.success(T("confirmed_msg"))
                    st.rerun()
                if b2.button(T("decline_match"), key=f"decline_{idx}"):
                    ss.declined_pairs.add((m.lot_id, m.demand_id))
                    refresh_proposals()
                    st.info(T("declined_msg"))
                    st.rerun()
    else:
        st.info(T("no_matches"))

    if ss.confirmed:
        st.subheader(T("confirmed_matches"))
        st.dataframe(pd.DataFrame([{
            T("col_lot"): m.lot_id, T("col_seller"): m.seller,
            T("col_buyer"): m.buyer, T("col_qty"): m.qty_kg,
            T("col_distance"): m.distance_km, T("col_score"): m.score,
            T("col_status"): T("status_" + m.status),
        } for m in ss.confirmed]), use_container_width=True, hide_index=True)

# -------------------------------------------------------------------- pickup
with tab_pickup:
    st.write(T("pickup_help"))
    if ss.confirmed:
        stops = pickup_plan(ss.confirmed, ss.lots, ss.demands)
        pickup_cols = {
            "stop": T("pcol_stop"), "lot": T("pcol_lot"),
            "pickup_from": T("pcol_pickup_from"),
            "deliver_to": T("pcol_deliver_to"), "qty_kg": T("pcol_qty"),
            "distance_km": T("pcol_distance"),
            "pickup_window": T("pcol_pickup_window"),
            "delivery_by": T("pcol_delivery_by"),
            "shelf_life_left_at_delivery_h": T("pcol_shelf_at_delivery"),
        }
        st.dataframe(pd.DataFrame(stops).rename(columns=pickup_cols),
                     use_container_width=True, hide_index=True)
    else:
        st.info(T("pickup_empty"))

# ---------------------------------------------------------------- validation
with tab_valid:
    st.subheader(T("validation_title"))
    st.write(T("validation_help"))
    rows = run_validation(SCENARIOS)
    scenario_keys = {sc["name"]: f"scenario_{i + 1}"
                     for i, sc in enumerate(SCENARIOS)}
    display_rows = []
    for r in rows:
        display_rows.append({
            T("vcol_scenario"): T(scenario_keys[r["scenario"]]),
            T("vcol_method"): ("TaazaLink" if r["method"] == "TaazaLink"
                               else T("method_baseline")),
            T("vcol_supply"): r["total_supply_kg"],
            T("vcol_unsold"): r["unsold_kg"],
            T("vcol_matched_pct"): r["matched_before_spoilage_pct"],
            T("vcol_time"): r["avg_time_to_match_h"],
            T("vcol_quality"): r["avg_match_quality"],
            T("vcol_matches"): r["matches"],
        })
    df = pd.DataFrame(display_rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
    pivot = df.pivot(index=T("vcol_scenario"), columns=T("vcol_method"),
                     values=T("vcol_unsold"))
    st.write(T("unsold_chart"))
    st.bar_chart(pivot)
    st.caption(T("validation_caption"))
