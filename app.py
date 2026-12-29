"""TaazaLink v1 — India AI Fest 2027, Problem Statement 4.
Team PunkkX: Aayush Rawal + Rohit Kumar.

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


init_state()
ss = st.session_state


def refresh_proposals():
    ss.proposed = propose_matches(ss.lots, ss.demands,
                                 excluded_pairs=frozenset(ss.declined_pairs))


def add_entry(entry):
    """entry is a SupplyLot or Demand; queued instead while 'offline'."""
    if ss.offline:
        ss.queue.append(entry)
        st.warning("You are in simulated offline mode. Entry saved to the "
                   "offline queue and will sync when you reconnect.")
    elif isinstance(entry, SupplyLot):
        ss.lots.append(entry)
        st.success(f"Supply lot {entry.lot_id} added.")
    else:
        ss.demands.append(entry)
        st.success(f"Demand {entry.demand_id} added.")


st.title("🍅 TaazaLink")
st.caption("Fresh tomatoes, matched to nearby demand before they lose value. "
           "India AI Fest 2027 · Problem Statement 4 · Team PunkkX "
           "(Aayush Rawal & Rohit Kumar) · Synthetic demo data, "
           "Greater Noida / Delhi NCR market.")

with st.sidebar:
    st.header("Connectivity (simulation)")
    ss.offline = st.toggle("Simulate offline mode", value=ss.offline,
                           help="Low-connectivity simulation: entries are "
                                "queued on the device and synced later.")
    st.write(f"Queued entries waiting to sync: **{len(ss.queue)}**")
    if ss.queue and not ss.offline:
        if st.button("🔄 Sync queued entries now"):
            for entry in ss.queue:
                (ss.lots if isinstance(entry, SupplyLot)
                 else ss.demands).append(entry)
            st.success(f"Synced {len(ss.queue)} queued entries.")
            ss.queue = []
            st.rerun()
    elif ss.queue:
        st.info("Turn offline mode off to sync the queue.")
    st.divider()
    st.header("Entry parser")
    if gemini_available():
        st.write("Gemini API key detected: free-text entries will try the "
                 "optional Gemini parser first, with offline fallback.")
    else:
        st.write("Using the offline rule-based Hindi/Hinglish parser. "
                 "(Optional: set GEMINI_API_KEY to enable Gemini parsing.)")
    st.divider()
    if st.button("↺ Reset demo data"):
        for key in list(ss.keys()):
            del ss[key]
        st.rerun()

tab_dash, tab_add, tab_match, tab_pickup, tab_valid = st.tabs(
    ["📊 Market today", "➕ Add supply / demand", "🤝 Matches",
     "🚚 Pickup plan (simulated)", "🧪 Validation"])

# ---------------------------------------------------------------- dashboard
with tab_dash:
    total_supply = sum(l.qty_remaining for l in ss.lots)
    total_demand = sum(d.qty_remaining for d in ss.demands)
    expired = [l for l in ss.lots if l.expired]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tomato supply listed", f"{total_supply:.0f} kg")
    c2.metric("Buyer demand listed", f"{total_demand:.0f} kg")
    c3.metric("Confirmed matches", len(ss.confirmed))
    c4.metric("Expired / stale lots", len(expired))
    if expired:
        st.error("⚠️ Stale supply flagged and excluded from matching (never "
                 "shown as a completed transaction): "
                 + ", ".join(f"{l.lot_id} ({l.seller}, {l.qty_remaining:.0f} kg)"
                             for l in expired))

    st.subheader("Supply lots")
    st.dataframe(pd.DataFrame([{
        "Lot": l.lot_id, "Seller": l.seller, "Type": l.seller_type,
        "Qty left (kg)": l.qty_remaining, "Location": l.location,
        "Harvested (h ago)": l.harvested_hours_ago,
        "Shelf life left (h)": round(l.hours_left, 1),
        "Spoilage risk": f"{spoilage_risk(l)[0]} ({spoilage_risk(l)[1]}/100)",
        "Price (Rs/kg)": l.asking_price_per_kg, "Grade": l.quality_grade,
    } for l in ss.lots]), use_container_width=True, hide_index=True)

    st.subheader("Buyer demand")
    st.dataframe(pd.DataFrame([{
        "Demand": d.demand_id, "Buyer": d.buyer, "Type": d.buyer_type,
        "Qty left (kg)": d.qty_remaining, "Location": d.location,
        "Needed within (h)": d.needed_within_hours,
        "Max price (Rs/kg)": d.max_price_per_kg,
        "Min grade": d.min_quality_grade,
    } for d in ss.demands]), use_container_width=True, hide_index=True)

    with st.expander("✏️ Change a lot's quantity (mismatch handling)"):
        st.write("If a farmer's available quantity changes, update it here. "
                 "Any unmatched remainder stays listed for the next match.")
        lot_ids = [l.lot_id for l in ss.lots if not l.expired]
        chosen = st.selectbox("Lot", lot_ids)
        new_qty = st.number_input("New quantity remaining (kg)", min_value=0.0,
                                  step=10.0)
        if st.button("Update quantity"):
            for l in ss.lots:
                if l.lot_id == chosen:
                    l.qty_remaining = new_qty
            st.success(f"Lot {chosen} updated to {new_qty:.0f} kg remaining.")
            st.rerun()

# ---------------------------------------------------------------- add entry
with tab_add:
    st.subheader("Type it the way you speak (Hindi / Hinglish / English)")
    st.write("Examples: “Mere paas 200 kg tamatar hai, Dadri se, kal toda "
             "tha, 18 rupay kilo, achhi quality” · “Mujhe 100 kg tamatar "
             "chahiye Pari Chowk par, kal tak, 25 rupay se zyada nahi, "
             "grade B ya upar”")
    free_text = st.text_area("Your entry", height=90,
                             placeholder="200 kg tamatar bechna hai Kasna mein...")
    if st.button("🔍 Understand my entry"):
        if free_text.strip():
            ss.pending_parse = parse_entry_optional_gemini(free_text)
        else:
            st.warning("Please type an entry first.")

    if ss.pending_parse:
        p = ss.pending_parse
        st.info(f"Parser used: {p['parser']} · Confidence: {p['confidence']}"
                + (f" · Missing: {', '.join(p['missing'])}" if p["missing"] else ""))
        st.write("**Please check these details before saving (human confirmation):**")
        name = st.text_input("Your name / shop name",
                             value="New Farmer" if p["kind"] == "supply" else "New Buyer")
        col1, col2 = st.columns(2)
        qty = col1.number_input("Quantity (kg)", min_value=1.0,
                                value=float(p.get("qty_kg") or 100))
        price = col2.number_input(
            "Price (Rs/kg)" + (" — your asking price" if p["kind"] == "supply"
                               else " — maximum you will pay"),
            min_value=1.0, value=float(p.get("price_per_kg") or 20))
        locations = list(LOCATIONS)
        loc = col1.selectbox("Location", locations,
                             index=locations.index(p["location"])
                             if p.get("location") in locations else 0)
        grade = col2.selectbox("Quality grade", ["A", "B", "C"],
                               index=["A", "B", "C"].index(p["quality_grade"])
                               if p.get("quality_grade") in "ABC" else 1)
        if p["kind"] == "supply":
            age = st.number_input("Harvested how many hours ago?",
                                  min_value=0.0,
                                  value=float(p.get("harvested_hours_ago") or 3))
        else:
            window = st.number_input("Needed within how many hours?",
                                     min_value=1.0,
                                     value=float(p.get("needed_within_hours") or 24))
        ok_col, cancel_col = st.columns(2)
        if ok_col.button("✅ Yes, this is correct — save it"):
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
        if cancel_col.button("✖ Cancel"):
            ss.pending_parse = None
            st.rerun()

    st.divider()
    form_col1, form_col2 = st.columns(2)
    with form_col1:
        st.subheader("Add supply (form)")
        with st.form("supply_form"):
            s_name = st.text_input("Seller name", "New Farmer")
            s_type = st.selectbox("Seller type", ["Farmer", "Aggregator"])
            s_qty = st.number_input("Quantity (kg)", 1.0, 5000.0, 200.0)
            s_loc = st.selectbox("Location", list(LOCATIONS), key="s_loc")
            s_age = st.number_input("Harvested hours ago", 0.0, 200.0, 5.0)
            s_price = st.number_input("Asking price (Rs/kg)", 1.0, 200.0, 18.0)
            s_grade = st.selectbox("Quality grade", ["A", "B", "C"], index=1)
            if st.form_submit_button("Add supply lot"):
                ss.counter += 1
                add_entry(SupplyLot(
                    lot_id=f"L{ss.counter}", seller=f"{s_name} ({s_loc})",
                    seller_type=s_type, qty_kg=s_qty, location=s_loc,
                    harvested_hours_ago=s_age, shelf_life_hours=72,
                    asking_price_per_kg=s_price, quality_grade=s_grade))
                st.rerun()
    with form_col2:
        st.subheader("Add demand (form)")
        with st.form("demand_form"):
            d_name = st.text_input("Buyer name", "New Buyer")
            d_type = st.selectbox("Buyer type",
                                  ["Kirana", "Restaurant", "Institution"])
            d_qty = st.number_input("Quantity needed (kg)", 1.0, 5000.0, 150.0)
            d_loc = st.selectbox("Location", list(LOCATIONS), key="d_loc")
            d_window = st.number_input("Needed within (hours)", 1.0, 96.0, 24.0)
            d_price = st.number_input("Max price (Rs/kg)", 1.0, 200.0, 25.0)
            d_grade = st.selectbox("Minimum grade", ["A", "B", "C"], index=1)
            if st.form_submit_button("Add demand"):
                ss.counter += 1
                add_entry(Demand(
                    demand_id=f"D{ss.counter}", buyer=d_name, buyer_type=d_type,
                    qty_kg=d_qty, location=d_loc,
                    needed_within_hours=d_window, max_price_per_kg=d_price,
                    min_quality_grade=d_grade))
                st.rerun()

# ------------------------------------------------------------------- matches
with tab_match:
    st.write("TaazaLink scores every supply–demand pair on distance, "
             "spoilage urgency, price fit, quantity fit and quality, then "
             "allocates to maximise matched kilograms first and match "
             "quality second (min-cost max-flow). Expired lots are excluded.")
    if st.button("🤝 Find best matches"):
        refresh_proposals()
        st.rerun()

    if ss.proposed:
        st.subheader(f"Proposed matches ({len(ss.proposed)}, "
                     f"{sum(m.qty_kg for m in ss.proposed):.0f} kg)")
        for idx, m in enumerate(ss.proposed):
            with st.container(border=True):
                st.markdown(f"**{m.qty_kg:.0f} kg** · {m.seller} → {m.buyer} · "
                            f"score {m.score:.0f}/100 · confidence {m.confidence} · "
                            f"spoilage risk {m.risk_label} ({m.risk_score}/100)")
                st.write(m.explanation)
                b1, b2 = st.columns(2)
                if b1.button("✅ Confirm this match", key=f"confirm_{idx}"):
                    m.status = "CONFIRMED"
                    ss.confirmed.append(m)
                    for l in ss.lots:
                        if l.lot_id == m.lot_id:
                            l.qty_remaining -= m.qty_kg
                    for d in ss.demands:
                        if d.demand_id == m.demand_id:
                            d.qty_remaining -= m.qty_kg
                    refresh_proposals()
                    st.success("Match confirmed. Remaining quantities updated; "
                               "any remainder is re-listed automatically.")
                    st.rerun()
                if b2.button("✖ Decline (find next best buyer)", key=f"decline_{idx}"):
                    ss.declined_pairs.add((m.lot_id, m.demand_id))
                    refresh_proposals()
                    st.info("Declined. TaazaLink re-matched the lot to the "
                            "next best available buyer below.")
                    st.rerun()
    else:
        st.info("No proposed matches yet. Click “Find best matches”.")

    if ss.confirmed:
        st.subheader("Confirmed matches")
        st.dataframe(pd.DataFrame([{
            "Lot": m.lot_id, "Seller": m.seller, "Buyer": m.buyer,
            "Qty (kg)": m.qty_kg, "Distance (km)": m.distance_km,
            "Score": m.score, "Status": m.status,
        } for m in ss.confirmed]), use_container_width=True, hide_index=True)

# -------------------------------------------------------------------- pickup
with tab_pickup:
    st.write("**Simulated** collection plan for confirmed matches — most "
             "urgent lots first. Times are relative (T+ hours from now) and "
             "assume one vehicle at 25 km/h with 30-minute stops. This is a "
             "simulation, not a real transport booking.")
    if ss.confirmed:
        stops = pickup_plan(ss.confirmed, ss.lots, ss.demands)
        st.dataframe(pd.DataFrame(stops), use_container_width=True,
                     hide_index=True)
    else:
        st.info("Confirm at least one match in the Matches tab to see the "
                "simulated pickup plan.")

# ---------------------------------------------------------------- validation
with tab_valid:
    st.subheader("TaazaLink vs nearest-buyer baseline")
    st.write(
        "**Baseline (stated clearly):** each seller phones buyers nearest-first, "
        "0.75 h per attempt, lot ageing while negotiating; demand taken "
        "first-come-first-served. **TaazaLink:** all matches computed at once, "
        "confirmed in parallel 1 h after matching starts. Both respect the "
        "same hard constraints (expiry, quality, price, time window) and get "
        "the identical generated market in each scenario. Unsold kg includes "
        "already-expired lots. These are simulation results on synthetic "
        "data, not field measurements.")
    rows = run_validation(SCENARIOS)
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
    pivot = df.pivot(index="scenario", columns="method", values="unsold_kg")
    st.write("**Simulated unsold quantity (kg) — lower is better**")
    st.bar_chart(pivot)
    st.caption("Honest reading: TaazaLink reduces unsold quantity in most "
               "scenarios and ties in the harvest-glut scenario, where there "
               "is simply not enough demand. Its average match quality is "
               "slightly lower than the baseline in two scenarios, because "
               "maximising matched kilograms sometimes means accepting a "
               "lower-scoring pair. Time-to-match reflects the stated "
               "process assumptions above.")
