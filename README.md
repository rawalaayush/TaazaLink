# TaazaLink — Prototype v2

**India AI Fest 2027 · Problem Statement 4: Connect local producers to demand
before perishables lose value**
**Team PunkkX — Aayush Rawal & Rohit Kumar**

TaazaLink matches tomato supply from small farmers/aggregators to nearby
kirana, restaurant and institution demand **before the produce spoils**. Every
proposed match comes with a plain-English explanation, a spoilage-risk
indicator and a confidence level. Scope is deliberately narrow, as the brief
asks: **one perishable (tomatoes), one local market (Greater Noida /
Delhi NCR), synthetic dataset.**

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

Optional: set a `GEMINI_API_KEY` environment variable to enable the optional
Gemini parser for free-text entries. It is **never required** — without a key
the offline rule-based Hindi/Hinglish parser is used, and any Gemini failure
falls back to it automatically.

## What to try (2-minute tour)

0. **Language toggle** — switch the whole UI between **English** and
   **हिन्दी** (Devanagari) from the top of the sidebar. Tabs, buttons, forms,
   tables, messages and match explanations all switch; your data and matches
   stay as they are. Default is English.
1. **Market today** — listed supply/demand, spoilage risk per lot, and stale
   lots flagged in red and excluded from matching.
2. **Map** — supply lots (green), buyer demand (blue) and expired lots
   (grey, excluded) as points, with proposed match routes in orange and
   confirmed routes in green. Hover/tap a point for quantity, price, grade
   and spoilage risk. Coordinates are **approximate demo locations** for
   named places in Greater Noida / Delhi NCR, not exact addresses.
3. **Add supply / demand** — type a Hindi/Hinglish entry such as
   *"Mere paas 200 kg tamatar hai, Dadri se, kal toda tha, 18 rupay kilo,
   achhi quality"*, check the parsed fields, and confirm before saving.
   Plain forms are also available.
4. **Matches** — click *Find best matches*, read why each match was proposed,
   then **Confirm** or **Decline**. Declining automatically re-matches the lot
   to the next best buyer. Partial quantities are allowed; remainders stay
   listed.
5. **Pickup plan (simulated)** — collection order and time windows for
   confirmed matches, most urgent lots first.
6. **Validation** — TaazaLink vs a nearest-buyer baseline across 6 scenarios.
7. **Offline simulation** — toggle *Simulate offline mode* in the sidebar:
   new entries queue on-device and sync when you reconnect.

## How it works

- **Matching engine (`engine.py`)** — every supply–demand pair is scored
  0–100 on distance (30%), spoilage urgency (25%), price fit (20%), quantity
  fit (15%) and quality fit (10%). Allocation is solved as a **min-cost
  max-flow** problem (pure Python, no scipy): first maximise total matched
  kilograms, then maximise match quality. Hard constraints are never
  violated: expired lots, quality below the buyer's minimum, price above the
  buyer's maximum, arrival after spoilage, or arrival outside the buyer's
  time window.
- **Uncertainty made visible** — each lot shows shelf life left and a
  spoilage-risk score; expired lots are flagged and excluded, never presented
  as completed transactions. Each match shows a confidence level.
- **Mismatch handling** — declined match → automatic re-match excluding that
  pair; quantity change → partial match with the remainder re-listed (also
  editable from the dashboard); stale supply → expired and excluded.
- **Language/accessibility/low-connectivity** — full English / Hindi
  (Devanagari) UI toggle (`i18n.py`, every string in both languages) with
  large text and full-width buttons; Hindi/Hinglish free-text entry with
  human confirmation; simulated offline queue with sync on reconnect.
- **Map (`mapview.py`)** — pydeck scatter + route lines over approximate
  demo coordinates for the named Greater Noida / Delhi NCR places; expired
  lots are grey and never routed. Falls back to a basic `st.map` without
  route lines if pydeck is unavailable.
- **Pickup plan** — simulated single-vehicle route (25 km/h, 30-minute
  stops), clearly labelled as simulation.

## Models, tools and data

| Item | What is used |
|---|---|
| Language | Python 3.12 |
| UI | Streamlit (English/Hindi toggle) |
| Map | pydeck (bundled with Streamlit), approximate demo coordinates |
| Tables/charts | pandas |
| Matching | Custom min-cost max-flow + weighted scoring (no ML model) |
| Free-text parsing | Rule-based Hindi/Hinglish parser (offline default); optional Gemini API if `GEMINI_API_KEY` is set |
| Dataset | Synthetic, generated in `data.py` with fixed seeds; fictional names, no real personal data |

## Validation (real computed numbers, synthetic data)

Baseline, stated clearly: each seller phones buyers nearest-first, 0.75 h per
attempt, lot ageing while negotiating, demand first-come-first-served.
TaazaLink: matches computed at once, confirmed in parallel 1 h after matching
starts. Both respect identical hard constraints and receive the identical
generated market per scenario. Unsold kg includes already-expired lots.

| Scenario | Unsold kg: TaazaLink | Unsold kg: baseline | Matched before spoilage %: TZ / BL | Avg time to match (h): TZ / BL | Avg match quality: TZ / BL |
|---|---|---|---|---|---|
| 1. Normal market day | 1,480 | 1,610 | 59.6 / 55.0 | 1.0 / 1.62 | 66.2 / 59.7 |
| 2. Harvest glut | 4,230 | 4,230 | 29.6 / 29.6 | 1.0 / 1.74 | 56.8 / 39.9 |
| 3. Demand surge | 450 | 690 | 99.1 / 88.1 | 1.0 / 2.4 | 51.2 / 51.8 |
| 4. Many near-expiry lots | 1,080 | 1,170 | 78.9 / 75.9 | 1.0 / 1.61 | 62.6 / 54.8 |
| 5. Price-sensitive buyers | 1,490 | 1,690 | 52.2 / 45.8 | 1.0 / 1.89 | 63.9 / 64.9 |
| 6. Short shelf life (hot day) | 1,750 | 1,780 | 52.9 / 52.0 | 1.0 / 2.1 | 64.9 / 60.1 |

Honest reading: TaazaLink reduces simulated unsold quantity in 5 of 6
scenarios and **ties** in the harvest-glut scenario, where there is simply not
enough demand. Its average match quality is **slightly lower** than the
baseline in scenarios 3 and 5, because maximising matched kilograms sometimes
means accepting a lower-scoring pair. Time-to-match reflects the stated
process assumptions, not field measurements.

## Tests

```bash
python tests/test_engine.py     # plain python, no pytest needed
```

14 tests cover matching/explanations, partial quantities, stale-supply
exclusion, price/quality constraints, decline → re-match, quantity-change
remainder, the Hinglish parser (supply, demand, quintal), the simulated
pickup plan, dataset determinism, the 6-scenario baseline comparison,
coordinate validity for every location, English/Hindi dictionary
completeness, Hindi match explanations, and map points/routes with expired
lots distinct and never routed.

## What is simulated / honest limits

- All data is synthetic; prices, shelf life (72 h default) and locations are
  plausible demo values, not measured market data. Map coordinates are
  approximate points for named places, not exact farm/shop addresses.
- Logistics are simulated: one vehicle, fixed speed, no real transport
  booking, no payments, no real WhatsApp/SMS integration.
- The offline queue is a simulation of low-connectivity behaviour inside one
  browser session, not a real offline-first mobile app.
- The rule-based parser handles common Hinglish patterns; unusual phrasing
  may need the confirmation screen's corrections (by design).
- The optional Gemini parsing path is untested without an API key and always
  falls back to the offline parser on failure.
- No user accounts, persistence, or multi-user concurrency in v2; state lives
  in the Streamlit session.

## Next steps (v3)

1. Real consented pilot data from one mandi/market; calibrate shelf-life and
   price ranges.
2. WhatsApp-based entry and notifications; Hindi voice input.
3. Multi-vehicle route optimisation and real pickup confirmation.
4. Payments/escrow and buyer-seller ratings to build trust.
5. More perishables and markets, with per-crop shelf-life models.
6. Persistent backend with accounts and a true offline-first mobile client.

## Files

```
app.py                  Streamlit UI (6 tabs incl. map, EN/HI toggle, offline simulation)
i18n.py                 English/Hindi UI strings
mapview.py              Map point/route builders (pydeck-ready)
engine.py               Scoring, min-cost max-flow matching, pickup plan, validation
data.py                 Synthetic dataset generator + validation scenarios
parser.py               Hindi/Hinglish free-text parser (+ optional Gemini path)
requirements.txt        streamlit, pandas, pydeck
tests/test_engine.py    14 tests, plain-python runnable
```
