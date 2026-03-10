# Example Queries - Schemes & Prices

## 1. GOVERNMENT SCHEMES QUERIES

### Query 1: Basic Scheme Request
**Your Query:**
```
Tell me about government schemes for rice farming
```

**Expected Response:**
```
📋 **Government Schemes for Rice**

---
1. **PM-Kisan Samman Nidhi**
   - **Type:** Income Support
   - **Details:** Direct income support to all landholding families
   - **Eligibility:** All states, all farm sizes
   - **Benefit:** ₹6,000 per year in 3 installments
   - **Link:** [View Details](scheme-link)

2. **Pradhan Mantri Fasal Bima Yojana**
   - **Type:** Crop Insurance
   - **Details:** Comprehensive crop insurance coverage
   - **Eligibility:** Rice farmers in all states
   - **Benefit:** Insurance coverage up to crop value
   - **Link:** [View Details](scheme-link)

---

Would you like more details about any specific scheme?
```

### Query 2: Scheme with Location Filter
**Your Query:**
```
What schemes are available for wheat farming in Maharashtra?
```

**Expected Response:**
```
📋 **Government Schemes for Wheat - Maharashtra**

---
1. **PM-Kisan Samman Nidhi**
   - **Type:** Income Support
   - **Status:** Available in Maharashtra
   - **Benefit:** ₹6,000 per year

2. **Mukhyamantri Samman Nidhi Yojana**
   - **Type:** State Income Support
   - **Status:** Available in Maharashtra
   - **Benefit:** ₹6,000 per year

---

💡 Tip: You can apply for multiple schemes. Contact your local agriculture office for application details.
```

### Query 3: Subsidy/Financial Help
**Your Query:**
```
I need subsidy for buying farming equipment
```

**Expected Response:**
```
📋 **Equipment Subsidy Schemes**

---
1. **Sub-Mission on Agricultural Mechanization**
   - **Type:** Equipment Subsidy
   - **Eligibility:** Farmers with 0.5-5 hectares
   - **Benefit:** 40-50% subsidy on machinery
   - **Categories:** Pumps, Tractors, Harvesters
   - **Irrigation Support:** Yes

2. **ATMA - Agricultural Technology Management**
   - **Type:** Machinery Support
   - **Benefit:** Low-cost equipment access
   - **Categories:** Tools, Sprayers, Harvesters

---

Would you like details on any specific equipment?
```

---

## 2. MANDI PRICE QUERIES

### Query 1: Price for Available State
**Your Query:**
```
What is the current price of wheat in Karnataka?
```

**Expected Response:**
```
📊 **Today's Mandi Prices - Wheat**

---
🌾 **Crop:** Wheat
📍 **State:** Karnataka
💹 **Modal Price:** ₹2425 per quintal
📊 **Price Range:** ₹2408 - ₹2408
📅 **Date:** 19-02-2026
📈 **Trend:** 📉 Down
🚚 **Arrival (MT):** 81.6

---

💡 **Tip:** Prices vary by market and season. Check with your local mandi for the most accurate rates.

Would you like prices for another crop?
```

### Query 2: Price for Unavailable State (Fallback)
**Your Query:**
```
What is wheat price in Punjab today?
```

**Expected Response:**
```
📊 **Today's Mandi Prices - Wheat**

⚠️ **Note:** We don't have data for Punjab, but here are prices from nearby states.

---
🌾 **Crop:** Wheat
📍 **State:** Goa
💹 **Modal Price:** ₹2425 per quintal
📊 **Price Range:** ₹2455 - ₹2455
📅 **Date:** 19-02-2026
📈 **Trend:** 📈 Up
🚚 **Arrival (MT):** 710.2

---
🌾 **Crop:** Wheat
📍 **State:** Karnataka
💹 **Modal Price:** ₹2425 per quintal
📊 **Price Range:** ₹2408 - ₹2408
📅 **Date:** 19-02-2026
📈 **Trend:** 📉 Down
🚚 **Arrival (MT):** 81.6

---
🌾 **Crop:** Wheat
📍 **State:** Telangana
💹 **Modal Price:** ₹2425 per quintal
📊 **Price Range:** ₹3004 - ₹3004
📅 **Date:** 19-02-2026
📈 **Trend:** 📈 Up
🚚 **Arrival (MT):** 5.0

---

💡 **Tip:** Prices vary by market and season. Check with your local mandi for the most accurate rates.
```

### Query 3: Common Crops Price Check
**Your Query:**
```
Tell me the mandi price of onion in Telangana
```

**Expected Response:**
```
📊 **Today's Mandi Prices - Onion**

---
🌾 **Crop:** Onion
📍 **State:** Telangana
💹 **Modal Price:** ₹XXXX per quintal
📊 **Price Range:** ₹XXXX - ₹XXXX
📅 **Date:** 19-02-2026
📈 **Trend:** [Up/Down/Stable]
🚚 **Arrival (MT):** XXX

---

💡 **Tip:** Prices vary by market and season. Check with your local mandi for the most accurate rates.
```

### Query 4: Price in Hindi
**Your Query (in Hindi):**
```
गेहूं की कीमत क्या है?
```

**Expected Response:**
```
📊 **Today's Mandi Prices - Wheat**

[Same as Query 1-2 format]
```

---

## 3. AVAILABLE CROPS & STATES

### **Available Crops for Price:**
- Wheat
- Rice (Paddy)
- Maize
- Onion
- Potato
- Tomato
- Cotton
- Sugarcane
- Groundnut
- Mustard
- Sunflower
- Bajra
- Jowar
- And more...

### **Available States for Price:**
- Arunachal Pradesh
- Delhi
- Goa
- Himachal Pradesh
- Jharkhand
- Karnataka
- Maharashtra
- Tamil Nadu
- Telangana

---

## 4. TESTING THE FEATURES

### Test Scheme Query:
```bash
Query: "Which government schemes are available for cotton farming in Karnataka?"
Expected: Shows cotton schemes filtered for Karnataka
```

### Test Price Query with Wrong State:
```bash
Query: "What is potato price in Punjab?"
Expected: Shows potato prices from available states with warning
```

### Test Price Query with Exact State:
```bash
Query: "Onion price in Maharashtra today"
Expected: Shows onion price exactly for Maharashtra
```

### Test Combined Intent (should use Scheme first):
```bash
Query: "I want information about subsidy and rice prices"
Expected: Shows scheme information first, then can ask for price
```

---

## 5. QUICK TEST COMMAND

You can test directly via API:

```python
import requests

BASE_URL = "http://localhost:8000"

# Create session
session = requests.post(f"{BASE_URL}/api/chat/new", json={"crop": "wheat"})
session_id = session.json()['session_id']

# Send scheme query
response = requests.post(
    f"{BASE_URL}/api/chat/send",
    json={
        "session_id": session_id,
        "message": "Tell me about government schemes for rice",
        "language": "en",
        "use_voice": False
    }
)
print(response.json()['response'])

# Send price query
response = requests.post(
    f"{BASE_URL}/api/chat/send",
    json={
        "session_id": session_id,
        "message": "What is wheat price in Karnataka?",
        "language": "en",
        "use_voice": False
    }
)
print(response.json()['response'])
```
