# Quick Reference - Schemes & Prices Queries

## 🚀 QUICK START

```bash
# Start Backend
cd backend
python -m uvicorn main:app --reload --port 8000

# Run Tests (in new terminal)
cd ..
python test_schemes_prices.py

# Interactive Mode
python test_schemes_prices.py interactive
```

---

## 💰 SCHEMES QUERIES - TRY THESE

| Query | Expected Response |
|-------|------------------|
| `Tell me about government schemes for rice` | Top 2-3 matching schemes with details |
| `What schemes are available for wheat in Maharashtra?` | Schemes filtered by crop + state |
| `I need subsidy for buying farming equipment` | Subsidy schemes with categories |
| `Government help for cotton farmers` | Relevant assistance programs |
| `योजना क्या है?` (in Hindi) | Schemes (works in multiple languages) |

**Keywords that trigger Schemes:**
- scheme, yojana, subsidy, loan, grant, assistance, help, योजना, आर्थिक मदद

---

## 💹 PRICE QUERIES - TRY THESE

| Query | Expected Response | Status |
|-------|------------------|--------|
| `What is wheat price in Karnataka?` | ₹2425/quintal with trend | ✓ Exact Match |
| `Wheat price in Punjab today?` | Prices from nearby states | ✓ Fallback Mode |
| `Current onion rate in Telangana` | Onion prices for Telangana | ✓ Works |
| `Tell me cotton prices` | Cotton prices (all available states) | ✓ No state filter |
| `Potato bhav kitni hai?` (Hindi) | Prices (auto-translated) | ✓ Multi-lang |

**Keywords that trigger Prices:**
- price, rate, cost, bhav, mandi, market, दाम, मूल्य, किमत

---

## 📍 AVAILABLE STATES (For Prices)

```
✓ Arunachal Pradesh
✓ Delhi
✓ Goa
✓ Himachal Pradesh
✓ Jharkhand
✓ Karnataka
✓ Maharashtra
✓ Tamil Nadu
✓ Telangana

❌ Punjab, Haryana, UP, etc. (fallback to nearby states)
```

---

## 🌾 AVAILABLE CROPS (For Prices)

```
✓ Wheat                ✓ Maize
✓ Rice (Paddy)         ✓ Onion
✓ Bajra                ✓ Potato
✓ Jowar                ✓ Tomato
✓ Cotton               ✓ Sugarcane
✓ Groundnut            ✓ Mustard
✓ Sunflower            ✓ And more...
```

---

## 📊 RESPONSE FORMATS

### Scheme Response Includes:
- ✓ Scheme Name
- ✓ Type (Income Support, Subsidy, Insurance, etc.)
- ✓ Eligible States/Crops
- ✓ Benefits
- ✓ Application Link

### Price Response Includes:
- ✓ Crop Name
- ✓ State
- ✓ Modal Price (₹/quintal)
- ✓ Price Range (Min-Max)
- ✓ Date
- ✓ Trend (📈 Up / 📉 Down)
- ✓ Arrival Quantity (MT)

---

## 🧪 API TESTING

```python
import requests

# Create Session
session = requests.post(
    "http://localhost:8000/api/chat/new",
    json={"crop": "wheat"}
)
session_id = session.json()['session_id']

# Send Query
response = requests.post(
    "http://localhost:8000/api/chat/send",
    json={
        "session_id": session_id,
        "message": "What is wheat price in Karnataka?",
        "language": "en",
        "use_voice": False
    }
)

print(response.json()['response'])
```

---

## ✅ TESTING CHECKLIST

- [ ] Start backend on port 8000
- [ ] Create session
- [ ] Test scheme query → Returns schemes ✓
- [ ] Test price query (available state) → Returns exact prices ✓
- [ ] Test price query (unavailable state) → Shows fallback + warning ✓
- [ ] Test combined queries → Routes to correct service ✓
- [ ] Test in Hindi/other languages → Auto-translates ✓

---

## 🐛 TROUBLESHOOTING

| Issue | Solution |
|-------|----------|
| "Session not found" | Make sure to create session with `/api/chat/new` first |
| "No price data found" | Check if crop is available (see list above) |
| Shows RAG response instead of prices | Clear cache, restart backend |
| Wrong crop detected | Use full crop names: "wheat" not "wht" |
| State fallback not showing | Ensure crop exists in other states |

---

## 📝 DETAILED EXAMPLES

See **EXAMPLE_QUERIES.md** for full examples with expected outputs.

---

**Last Updated:** February 22, 2026  
**Status:** ✓ All features working
