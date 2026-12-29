"""English / Hindi (Devanagari) UI strings for TaazaLink.

Every key exists in both languages (enforced by tests). Place names, person
names and numbers stay as-is in both languages. Hindi wording is kept simple
and farmer-friendly.
"""

STRINGS = {
    "en": {
        "caption": ("Fresh tomatoes, matched to nearby demand before they lose "
                    "value. India AI Fest 2027 · Problem Statement 4 · Team "
                    "PunkkX (Aayush Rawal & Rohit Kumar) · Synthetic demo "
                    "data, Greater Noida / Delhi NCR market."),
        "language": "Language / भाषा",
        "connectivity": "Connectivity (simulation)",
        "offline_toggle": "Simulate offline mode",
        "offline_help": ("Low-connectivity simulation: entries are queued on "
                         "the device and synced later."),
        "queued": "Queued entries waiting to sync: **{n}**",
        "sync_now": "🔄 Sync queued entries now",
        "synced": "Synced {n} queued entries.",
        "sync_hint": "Turn offline mode off to sync the queue.",
        "parser_header": "Entry parser",
        "parser_gemini": ("Gemini API key detected: free-text entries will try "
                          "the optional Gemini parser first, with offline "
                          "fallback."),
        "parser_offline": ("Using the offline rule-based Hindi/Hinglish "
                           "parser. (Optional: set GEMINI_API_KEY to enable "
                           "Gemini parsing.)"),
        "reset": "↺ Reset demo data",
        "tab_market": "📊 Market today",
        "tab_map": "🗺️ Map",
        "tab_add": "➕ Add supply / demand",
        "tab_matches": "🤝 Matches",
        "tab_pickup": "🚚 Pickup plan (simulated)",
        "tab_validation": "🧪 Validation",
        "metric_supply": "Tomato supply listed",
        "metric_demand": "Buyer demand listed",
        "metric_confirmed": "Confirmed matches",
        "metric_expired": "Expired / stale lots",
        "stale_flagged": ("⚠️ Stale supply flagged and excluded from matching "
                          "(never shown as a completed transaction): "),
        "supply_lots": "Supply lots",
        "buyer_demand": "Buyer demand",
        "col_lot": "Lot", "col_seller": "Seller", "col_type": "Type",
        "col_qty_left": "Qty left (kg)", "col_location": "Location",
        "col_harvested": "Harvested (h ago)",
        "col_shelf_left": "Shelf life left (h)",
        "col_risk": "Spoilage risk", "col_price": "Price (Rs/kg)",
        "col_grade": "Grade", "col_demand": "Demand", "col_buyer": "Buyer",
        "col_needed_within": "Needed within (h)",
        "col_max_price": "Max price (Rs/kg)", "col_min_grade": "Min grade",
        "col_qty": "Qty (kg)", "col_distance": "Distance (km)",
        "col_score": "Score", "col_status": "Status",
        "change_qty": "✏️ Change a lot's quantity (mismatch handling)",
        "change_qty_help": ("If a farmer's available quantity changes, update "
                            "it here. Any unmatched remainder stays listed "
                            "for the next match."),
        "lot_label": "Lot",
        "new_qty": "New quantity remaining (kg)",
        "update_qty": "Update quantity",
        "qty_updated": "Lot {lot} updated to {qty:.0f} kg remaining.",
        "map_title": "Market map (approximate demo locations)",
        "map_help": ("Green points are tomato supply lots, blue points are "
                     "buyer demand, and grey points are expired/stale lots "
                     "(excluded from matching, never matched). Orange lines "
                     "are proposed matches and green lines are confirmed "
                     "matches. Hover or tap a point for details. Locations "
                     "are approximate demo coordinates for named places in "
                     "Greater Noida / Delhi NCR, not exact addresses."),
        "map_fallback": ("Map library (pydeck) is not available, so a basic "
                         "map is shown without match route lines."),
        "map_no_routes": ("No match routes yet — click “Find best matches” in "
                          "the Matches tab and the routes will appear here."),
        "map_supply": "Supply", "map_demand": "Demand",
        "map_expired": "Expired / stale (excluded)",
        "map_proposed_route": "Proposed match",
        "map_confirmed_route": "Confirmed match",
        "add_title": "Type it the way you speak (Hindi / Hinglish / English)",
        "add_examples": ("Examples: “Mere paas 200 kg tamatar hai, Dadri se, "
                         "kal toda tha, 18 rupay kilo, achhi quality” · "
                         "“Mujhe 100 kg tamatar chahiye Pari Chowk par, kal "
                         "tak, 25 rupay se zyada nahi, grade B ya upar”"),
        "your_entry": "Your entry",
        "entry_placeholder": "200 kg tamatar bechna hai Kasna mein...",
        "understand": "🔍 Understand my entry",
        "type_first": "Please type an entry first.",
        "parser_used": "Parser used: {parser} · Confidence: {confidence}",
        "missing": " · Missing: {fields}",
        "check_details": ("**Please check these details before saving (human "
                          "confirmation):**"),
        "your_name": "Your name / shop name",
        "new_farmer": "New Farmer", "new_buyer": "New Buyer",
        "quantity_kg": "Quantity (kg)",
        "price_asking": "Price (Rs/kg) — your asking price",
        "price_max": "Price (Rs/kg) — maximum you will pay",
        "location": "Location", "quality_grade": "Quality grade",
        "harvested_hours": "Harvested how many hours ago?",
        "needed_hours": "Needed within how many hours?",
        "save_correct": "✅ Yes, this is correct — save it",
        "cancel": "✖ Cancel",
        "add_supply_form": "Add supply (form)",
        "add_demand_form": "Add demand (form)",
        "seller_name": "Seller name", "seller_type": "Seller type",
        "buyer_name": "Buyer name", "buyer_type": "Buyer type",
        "qty_needed": "Quantity needed (kg)",
        "harvested_ago": "Harvested hours ago",
        "asking_price": "Asking price (Rs/kg)",
        "max_price": "Max price (Rs/kg)",
        "minimum_grade": "Minimum grade",
        "add_supply_btn": "Add supply lot",
        "add_demand_btn": "Add demand",
        "supply_added": "Supply lot {id} added.",
        "demand_added": "Demand {id} added.",
        "offline_queued": ("You are in simulated offline mode. Entry saved to "
                           "the offline queue and will sync when you "
                           "reconnect."),
        "matches_help": ("TaazaLink scores every supply–demand pair on "
                         "distance, spoilage urgency, price fit, quantity "
                         "fit and quality, then allocates to maximise "
                         "matched kilograms first and match quality second "
                         "(min-cost max-flow). Expired lots are excluded."),
        "find_matches": "🤝 Find best matches",
        "proposed_matches": "Proposed matches ({n}, {qty:.0f} kg)",
        "match_line": ("**{qty:.0f} kg** · {seller} → {buyer} · score "
                       "{score:.0f}/100 · confidence {confidence} · "
                       "spoilage risk {risk} ({risk_score}/100)"),
        "confirm_match": "✅ Confirm this match",
        "decline_match": "✖ Decline (find next best buyer)",
        "confirmed_msg": ("Match confirmed. Remaining quantities updated; any "
                          "remainder is re-listed automatically."),
        "declined_msg": ("Declined. TaazaLink re-matched the lot to the next "
                         "best available buyer below."),
        "no_matches": "No proposed matches yet. Click “Find best matches”.",
        "confirmed_matches": "Confirmed matches",
        "pickup_help": ("**Simulated** collection plan for confirmed matches "
                        "— most urgent lots first. Times are relative (T+ "
                        "hours from now) and assume one vehicle at 25 km/h "
                        "with 30-minute stops. This is a simulation, not a "
                        "real transport booking."),
        "pickup_empty": ("Confirm at least one match in the Matches tab to "
                         "see the simulated pickup plan."),
        "validation_title": "TaazaLink vs nearest-buyer baseline",
        "validation_help": (
            "**Baseline (stated clearly):** each seller phones buyers "
            "nearest-first, 0.75 h per attempt, lot ageing while negotiating; "
            "demand taken first-come-first-served. **TaazaLink:** all matches "
            "computed at once, confirmed in parallel 1 h after matching "
            "starts. Both respect the same hard constraints (expiry, "
            "quality, price, time window) and get the identical generated "
            "market in each scenario. Unsold kg includes already-expired "
            "lots. These are simulation results on synthetic data, not "
            "field measurements."),
        "unsold_chart": ("**Simulated unsold quantity (kg) — lower is "
                         "better**"),
        "validation_caption": (
            "Honest reading: TaazaLink reduces unsold quantity in most "
            "scenarios and ties in the harvest-glut scenario, where there is "
            "simply not enough demand. Its average match quality is slightly "
            "lower than the baseline in two scenarios, because maximising "
            "matched kilograms sometimes means accepting a lower-scoring "
            "pair. Time-to-match reflects the stated process assumptions "
            "above."),
        "vcol_scenario": "Scenario", "vcol_method": "Method",
        "vcol_supply": "Total supply (kg)", "vcol_unsold": "Unsold (kg)",
        "vcol_matched_pct": "Matched before spoilage (%)",
        "vcol_time": "Avg time to match (h)",
        "vcol_quality": "Avg match quality", "vcol_matches": "Matches",
        "pcol_stop": "Stop", "pcol_lot": "Lot",
        "pcol_pickup_from": "Pickup from", "pcol_deliver_to": "Deliver to",
        "pcol_qty": "Qty (kg)", "pcol_distance": "Distance (km)",
        "pcol_pickup_window": "Pickup window",
        "pcol_delivery_by": "Delivery by",
        "pcol_shelf_at_delivery": "Shelf life left at delivery (h)",
        "risk_LOW": "LOW", "risk_MEDIUM": "MEDIUM", "risk_HIGH": "HIGH",
        "risk_EXPIRED": "EXPIRED",
        "conf_High": "High", "conf_Medium": "Medium", "conf_Low": "Low",
        "type_Farmer": "Farmer", "type_Aggregator": "Aggregator",
        "type_Kirana": "Kirana", "type_Restaurant": "Restaurant",
        "type_Institution": "Institution",
        "status_PROPOSED": "PROPOSED", "status_CONFIRMED": "CONFIRMED",
        "method_baseline": "Nearest-buyer baseline",
        "scenario_1": "1. Normal market day",
        "scenario_2": "2. Harvest glut (supply >> demand)",
        "scenario_3": "3. Demand surge (festival week)",
        "scenario_4": "4. Many near-expiry lots",
        "scenario_5": "5. Price-sensitive buyers",
        "scenario_6": "6. Short shelf life (hot day)",
    },
    "hi": {
        "caption": ("ताज़े टमाटर, खराब होने से पहले पास की माँग से जोड़ें। "
                    "India AI Fest 2027 · समस्या 4 · Team PunkkX "
                    "(Aayush Rawal & Rohit Kumar) · नमूना (synthetic) डेटा, "
                    "Greater Noida / Delhi NCR बाज़ार।"),
        "language": "भाषा / Language",
        "connectivity": "इंटरनेट (नमूना)",
        "offline_toggle": "ऑफ़लाइन मोड दिखाएँ",
        "offline_help": ("कम इंटरनेट का नमूना: एंट्री फ़ोन में जमा होगी और "
                         "बाद में जुड़ जाएगी।"),
        "queued": "जुड़ने के लिए रुकी एंट्री: **{n}**",
        "sync_now": "🔄 रुकी एंट्री अभी जोड़ें",
        "synced": "{n} रुकी एंट्री जुड़ गईं।",
        "sync_hint": "एंट्री जोड़ने के लिए ऑफ़लाइन मोड बंद करें।",
        "parser_header": "एंट्री समझने वाला",
        "parser_gemini": ("Gemini API key मिली है: लिखी हुई एंट्री पहले "
                          "Gemini से समझी जाएगी, न चले तो ऑफ़लाइन तरीका "
                          "चलेगा।"),
        "parser_offline": ("ऑफ़लाइन Hindi/Hinglish समझने वाला चल रहा है। "
                           "(चाहें तो GEMINI_API_KEY डालकर Gemini चालू "
                           "कर सकते हैं।)"),
        "reset": "↺ नमूना डेटा फिर से शुरू करें",
        "tab_market": "📊 आज का बाज़ार",
        "tab_map": "🗺️ नक्शा",
        "tab_add": "➕ माल / माँग जोड़ें",
        "tab_matches": "🤝 जोड़ (मैच)",
        "tab_pickup": "🚚 उठान योजना (नमूना)",
        "tab_validation": "🧪 जाँच (Validation)",
        "metric_supply": "बेचने के लिए टमाटर",
        "metric_demand": "खरीदारों की माँग",
        "metric_confirmed": "पक्के हुए जोड़",
        "metric_expired": "खराब / पुराना माल",
        "stale_flagged": ("⚠️ खराब माल अलग कर दिया गया है, यह किसी जोड़ "
                          "में नहीं जाएगा (इसे पक्का सौदा कभी नहीं "
                          "दिखाया जाएगा): "),
        "supply_lots": "बेचने वाला माल",
        "buyer_demand": "खरीदारों की माँग",
        "col_lot": "माल नं.", "col_seller": "बेचने वाला", "col_type": "प्रकार",
        "col_qty_left": "बचा माल (kg)", "col_location": "जगह",
        "col_harvested": "तोड़ने के बाद घंटे",
        "col_shelf_left": "चलने का बचा समय (घंटे)",
        "col_risk": "खराब होने का खतरा", "col_price": "दाम (रु./kg)",
        "col_grade": "गुणवत्ता", "col_demand": "माँग नं.", "col_buyer": "खरीदार",
        "col_needed_within": "कितने घंटे में चाहिए",
        "col_max_price": "सबसे ज़्यादा दाम (रु./kg)",
        "col_min_grade": "कम से कम गुणवत्ता",
        "col_qty": "मात्रा (kg)", "col_distance": "दूरी (km)",
        "col_score": "अंक", "col_status": "स्थिति",
        "change_qty": "✏️ माल की मात्रा बदलें (बदलाव संभालना)",
        "change_qty_help": ("अगर किसान के पास माल कम-ज़्यादा हो जाए तो यहाँ "
                            "बदल दें। बचा हुआ माल अगले जोड़ के लिए रहेगा।"),
        "lot_label": "माल नं.",
        "new_qty": "नई बची मात्रा (kg)",
        "update_qty": "मात्रा बदलें",
        "qty_updated": "माल {lot} अब {qty:.0f} kg बचा है।",
        "map_title": "बाज़ार का नक्शा (अंदाज़न जगहें)",
        "map_help": ("हरे बिंदु बेचने वाला माल हैं, नीले बिंदु खरीदारों की "
                     "माँग हैं, और भूरे बिंदु खराब/पुराना माल हैं (यह किसी "
                     "जोड़ में नहीं जाता)। नारंगी लाइन सुझाया गया जोड़ है "
                     "और हरी लाइन पक्का हुआ जोड़ है। जानकारी के लिए बिंदु "
                     "पर ले जाएँ या छुएँ। जगहें Greater Noida / Delhi NCR "
                     "की जानी-पहचानी जगहों के अंदाज़न बिंदु हैं, पक्के पते "
                     "नहीं।"),
        "map_fallback": ("नक्शे वाली सुविधा (pydeck) नहीं मिली, इसलिए "
                         "बिना रास्ता-लाइन वाला साधारण नक्शा दिख रहा है।"),
        "map_no_routes": ("अभी कोई जोड़-रास्ता नहीं है — “जोड़” वाले हिस्से "
                          "में “सबसे अच्छे जोड़ खोजें” दबाएँ, रास्ते यहाँ "
                          "दिखेंगे।"),
        "map_supply": "बेचने वाला माल", "map_demand": "माँग",
        "map_expired": "खराब / पुराना (अलग किया गया)",
        "map_proposed_route": "सुझाया गया जोड़",
        "map_confirmed_route": "पक्का हुआ जोड़",
        "add_title": "जैसे बोलते हैं वैसे लिखें (हिन्दी / Hinglish / English)",
        "add_examples": ("उदाहरण: “Mere paas 200 kg tamatar hai, Dadri se, "
                         "kal toda tha, 18 rupay kilo, achhi quality” · "
                         "“Mujhe 100 kg tamatar chahiye Pari Chowk par, kal "
                         "tak, 25 rupay se zyada nahi, grade B ya upar”"),
        "your_entry": "आपकी एंट्री",
        "entry_placeholder": "200 kg tamatar bechna hai Kasna mein...",
        "understand": "🔍 मेरी एंट्री समझें",
        "type_first": "पहले कुछ लिखें।",
        "parser_used": "समझने वाला: {parser} · भरोसा: {confidence}",
        "missing": " · छूटा हुआ: {fields}",
        "check_details": ("**सेव करने से पहले ये जानकारी जाँच लें:**"),
        "your_name": "आपका नाम / दुकान का नाम",
        "new_farmer": "नया किसान", "new_buyer": "नया खरीदार",
        "quantity_kg": "मात्रा (kg)",
        "price_asking": "दाम (रु./kg) — आपका माँगा दाम",
        "price_max": "दाम (रु./kg) — सबसे ज़्यादा जो आप देंगे",
        "location": "जगह", "quality_grade": "गुणवत्ता",
        "harvested_hours": "तोड़ने के कितने घंटे हो गए?",
        "needed_hours": "कितने घंटे के अंदर चाहिए?",
        "save_correct": "✅ हाँ, यह सही है — सेव करें",
        "cancel": "✖ रद्द करें",
        "add_supply_form": "माल जोड़ें (फ़ॉर्म)",
        "add_demand_form": "माँग जोड़ें (फ़ॉर्म)",
        "seller_name": "बेचने वाले का नाम", "seller_type": "बेचने वाले का प्रकार",
        "buyer_name": "खरीदार का नाम", "buyer_type": "खरीदार का प्रकार",
        "qty_needed": "चाहिए मात्रा (kg)",
        "harvested_ago": "तोड़ने के बाद घंटे",
        "asking_price": "माँगा दाम (रु./kg)",
        "max_price": "सबसे ज़्यादा दाम (रु./kg)",
        "minimum_grade": "कम से कम गुणवत्ता",
        "add_supply_btn": "माल जोड़ें",
        "add_demand_btn": "माँग जोड़ें",
        "supply_added": "माल {id} जुड़ गया।",
        "demand_added": "माँग {id} जुड़ गई।",
        "offline_queued": ("आप ऑफ़लाइन नमूने में हैं। एंट्री जमा हो गई है, "
                           "इंटरनेट आते ही जुड़ जाएगी।"),
        "matches_help": ("TaazaLink हर माल और माँग की जोड़ी को दूरी, खराब "
                         "होने की जल्दी, दाम, मात्रा और गुणवत्ता पर अंक "
                         "देता है, फिर सबसे ज़्यादा किलो जोड़ने और उसके "
                         "बाद सबसे अच्छा जोड़ चुनने का हिसाब लगाता है। "
                         "खराब माल इसमें नहीं जाता।"),
        "find_matches": "🤝 सबसे अच्छे जोड़ खोजें",
        "proposed_matches": "सुझाए गए जोड़ ({n}, {qty:.0f} kg)",
        "match_line": ("**{qty:.0f} kg** · {seller} → {buyer} · अंक "
                       "{score:.0f}/100 · भरोसा {confidence} · खराब होने "
                       "का खतरा {risk} ({risk_score}/100)"),
        "confirm_match": "✅ यह जोड़ पक्का करें",
        "decline_match": "✖ मना करें (अगला खरीदार खोजें)",
        "confirmed_msg": ("जोड़ पक्का हो गया। बची मात्रा अपने आप ठीक हो "
                          "गई है; बचा माल फिर से सूची में है।"),
        "declined_msg": ("मना कर दिया। TaazaLink ने माल को अगले सबसे "
                         "अच्छे खरीदार से जोड़ दिया है, नीचे देखें।"),
        "no_matches": "अभी कोई सुझाया जोड़ नहीं है। “सबसे अच्छे जोड़ खोजें” दबाएँ।",
        "confirmed_matches": "पक्के हुए जोड़",
        "pickup_help": ("पक्के जोड़ों के लिए **नमूना** उठान योजना — सबसे "
                        "जल्दी खराब होने वाला माल पहले। समय अभी से आगे "
                        "के घंटे (T+) में है, एक गाड़ी 25 km/h और हर "
                        "ठहराव 30 मिनट मानकर। यह नमूना है, असली गाड़ी "
                        "की बुकिंग नहीं।"),
        "pickup_empty": ("नमूना उठान योजना देखने के लिए “जोड़” वाले हिस्से "
                         "में कम से कम एक जोड़ पक्का करें।"),
        "validation_title": "TaazaLink बनाम सबसे पास वाले खरीदार का तरीका",
        "validation_help": (
            "**पुराना तरीका (साफ़ लिखा है):** हर बेचने वाला सबसे पास वाले "
            "खरीदार को पहले फ़ोन करता है, हर कोशिश में 0.75 घंटा लगता है "
            "और माल पुराना होता रहता है; माँग पहले आने वाले को मिलती है। "
            "**TaazaLink:** सारे जोड़ एक साथ निकलते हैं और 1 घंटे में पक्के "
            "हो जाते हैं। दोनों पर एक जैसी शर्तें हैं (खराब माल, गुणवत्ता, "
            "दाम, समय) और दोनों को हर हालत में एक जैसा बाज़ार मिलता है। "
            "बिना बिका किलो में पहले से खराब माल भी गिना है। ये नमूना "
            "डेटा पर किए गए हिसाब हैं, असली खेत के नाप नहीं।"),
        "unsold_chart": ("**बिना बिका माल (kg) — कम होना अच्छा है**"),
        "validation_caption": (
            "सच्ची बात: ज़्यादातर हालतों में TaazaLink से बिना बिका माल कम "
            "होता है, और ज़्यादा फ़सल वाली हालत में बराबर रहता है क्योंकि "
            "माँग ही कम है। दो हालतों में इसके जोड़ों के औसत अंक पुराने "
            "तरीके से थोड़े कम हैं, क्योंकि ज़्यादा किलो जोड़ने के लिए कभी "
            "कम अंक वाली जोड़ी लेनी पड़ती है। जोड़ में लगा समय ऊपर लिखी "
            "मान्यताओं पर है।"),
        "vcol_scenario": "हालत", "vcol_method": "तरीका",
        "vcol_supply": "कुल माल (kg)", "vcol_unsold": "बिना बिका (kg)",
        "vcol_matched_pct": "खराब होने से पहले जुड़ा (%)",
        "vcol_time": "जोड़ में औसत समय (घंटे)",
        "vcol_quality": "जोड़ के औसत अंक", "vcol_matches": "जोड़ों की संख्या",
        "pcol_stop": "ठहराव", "pcol_lot": "माल नं.",
        "pcol_pickup_from": "कहाँ से उठाएँ", "pcol_deliver_to": "कहाँ पहुँचाएँ",
        "pcol_qty": "मात्रा (kg)", "pcol_distance": "दूरी (km)",
        "pcol_pickup_window": "उठान का समय",
        "pcol_delivery_by": "पहुँचाने का समय",
        "pcol_shelf_at_delivery": "पहुँचने पर बचा समय (घंटे)",
        "risk_LOW": "कम", "risk_MEDIUM": "बीच का", "risk_HIGH": "ज़्यादा",
        "risk_EXPIRED": "खराब हो गया",
        "conf_High": "ज़्यादा", "conf_Medium": "बीच का", "conf_Low": "कम",
        "type_Farmer": "किसान", "type_Aggregator": "इकट्ठा करने वाला",
        "type_Kirana": "किराना", "type_Restaurant": "रेस्टोरेंट",
        "type_Institution": "संस्था",
        "status_PROPOSED": "सुझाया गया", "status_CONFIRMED": "पक्का हुआ",
        "method_baseline": "सबसे पास वाला खरीदार (पुराना तरीका)",
        "scenario_1": "1. आम बाज़ार का दिन",
        "scenario_2": "2. फ़सल बहुत ज़्यादा (माल >> माँग)",
        "scenario_3": "3. माँग बहुत ज़्यादा (त्योहार का हफ़्ता)",
        "scenario_4": "4. कई माल खराब होने के पास",
        "scenario_5": "5. दाम पर अड़े खरीदार",
        "scenario_6": "6. कम चलने वाला माल (गर्म दिन)",
    },
}

LANGUAGES = ("en", "hi")


def t(lang, key, **kwargs):
    """Translate `key` into `lang` ('en' or 'hi'), formatting if needed."""
    text = STRINGS.get(lang, STRINGS["en"]).get(key)
    if text is None:
        text = STRINGS["en"][key]
    return text.format(**kwargs) if kwargs else text
