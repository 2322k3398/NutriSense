from flask import Flask, render_template, request
from gtts import gTTS
import random, os, uuid

app = Flask(__name__)

app.secret_key = "nutrisense_secret_key"
UPLOAD_FOLDER = "static/uploads"
VOICE_FOLDER = "static/voice"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(VOICE_FOLDER, exist_ok=True)

# -------------------- LANGUAGE TEXTS --------------------
texts = {
    "en": {
        "title":"NutriSense AI","subtitle":"Smart Leaf Analysis System",
        "btn_start":"ANALYZE NOW","report_title":"Field Report Dashboard",
        "health_score":"Total Health Score","weather_title":"Local Weather Info",
        "soil_lvl":"Nutrient Levels","rec":"Recommended Action",
        "audio_report":"Audio Analysis","chat_title":"AI Farming Assistant",
        "growth_title":"7-Day Growth Prediction","back":"Go Back",
        "pdf_btn":"Download PDF Report",
        "chat_init":"Based on the analysis, you should apply"
    },
    "ta": {
        "title":"நியூட்ரிசென்ஸ் AI","subtitle":"ஸ்மார்ட் இலை ஆய்வு அமைப்பு",
        "btn_start":"ஆய்வு செய்","report_title":"கள ஆய்வு டாஷ்போர்டு",
        "health_score":"மொத்த ஆரோக்கியம்","weather_title":"உள்ளூர் வானிலை",
        "soil_lvl":"ஊட்டச்சத்து அளவுகள்","rec":"பரிந்துரைக்கப்பட்ட நடவடிக்கை",
        "audio_report":"ஒலி ஆய்வு","chat_title":"AI விவசாய உதவியாளர்",
        "growth_title":"7-நாள் வளர்ச்சி கணிப்பு","back":"பின்னால் செல்ல",
        "pdf_btn":"PDF அறிக்கையைப் பதிவிறக்கவும்",
        "chat_init":"ஆய்வின் அடிப்படையில் பயன்படுத்தவும்"
    },
    "hi": {
        "title":"न्यूट्रिसेंस एआई","subtitle":"स्मार्ट लीफ़ विश्लेषण प्रणाली",
        "btn_start":"अभी विश्लेषण करें","report_title":"फील्ड रिपोर्ट डैशबोर्ड",
        "health_score":"कुल स्वास्थ्य स्कोर","weather_title":"स्थानीय मौसम",
        "soil_lvl":"पोषक तत्व स्तर","rec":"अनुशंसित कार्रवाई",
        "audio_report":"ऑडियो विश्लेषण","chat_title":"एआई कृषि सहायक",
        "growth_title":"7-दिवसीय विकास भविष्यवाणी","back":"पीछे जाएं",
        "pdf_btn":"PDF रिपोर्ट डाउनलोड करें",
        "chat_init":"विश्लेषण के अनुसार उपयोग करें"
    }
}

# -------------------- FERTILIZER RECOMMENDATION --------------------
def get_rec(n, p, k, lang):
    rec_map = {
        "en":{"n":"Urea","p":"DAP","k":"Potash","ok":"Balanced Soil"},
        "ta":{"n":"யுரியா","p":"டிஏபி","k":"பொட்டாஷ்","ok":"சீரான மண்"},
        "hi":{"n":"यूरिया","p":"डीएपी","k":"पोटाश","ok":"संतुलित मिट्टी"}
    }
    r = rec_map[lang]
    res = []
    if n < 45: res.append(r["n"])
    if p < 45: res.append(r["p"])
    if k < 45: res.append(r["k"])
    return ", ".join(res) if res else r["ok"]

# -------------------- HOME PAGE --------------------
@app.route("/")
def home():
    return render_template("index.html", t=texts["en"], lang="en")

# -------------------- NUTRIENT ANALYSIS --------------------
@app.route("/analyze", methods=["POST"])
def analyze():
    lang = request.form.get("language", "en")
    file = request.files["leaf"]

    img_name = f"{uuid.uuid4()}.jpg"
    img_path = os.path.join(UPLOAD_FOLDER, img_name)
    file.save(img_path)

    n, p, k = [round(random.uniform(30,85),1) for _ in range(3)]
    health = round((n+p+k)/3,1)
    growth = [random.randint(20,95) for _ in range(7)]
    temp = random.randint(28,35)

    fertilizer = get_rec(n,p,k,lang)

    voice_text = (
        f"Health score is {health} percent. "
        f"Nitrogen {n}, Phosphorus {p}, Potassium {k}. "
        f"Recommended fertilizer is {fertilizer}. "
        f"Temperature is {temp} degree celsius."
    )

    tts_lang = "ta" if lang=="ta" else "hi" if lang=="hi" else "en"
    voice_file = f"{uuid.uuid4()}.mp3"
    voice_path = os.path.join(VOICE_FOLDER, voice_file)
    gTTS(text=voice_text, lang=tts_lang).save(voice_path)

    return render_template(
        "result.html",
        n=n,p=p,k=k,h=health,temp=temp,
        fertilizer=fertilizer,growth=growth,
        t=texts[lang],lang=lang,
        image=img_path,voice=voice_path
    )

# =========================================================
# ================= STEP 1 : DISEASE DETECTION =============
# =========================================================

# ---- DISEASE DATABASE ----
DISEASE_DB = {
    "Bacterial Spot": {
        "symptoms": "Small yellow-green lesions on leaves that turn brown or black.",
        "treatment": "Spray Copper fungicide or Tetracycline Chloride."
    },
    "Leaf Blight": {
        "symptoms": "Brown dry patches spreading from leaf edges.",
        "treatment": "Apply Mancozeb or Chlorothalonil."
    },
    "Powdery Mildew": {
        "symptoms": "White powdery fungal growth on leaf surface.",
        "treatment": "Use Sulfur fungicide or Neem oil spray."
    }
}

# ---- DISEASE PAGE ----
@app.route("/disease")
def disease_page():
    return render_template("disease.html")

# ---- DISEASE DETECTION LOGIC ----
@app.route("/detect-disease", methods=["POST"])
def detect_disease():
    file = request.files["leaf"]

    img_name = f"{uuid.uuid4()}.jpg"
    img_path = os.path.join(UPLOAD_FOLDER, img_name)
    file.save(img_path)

    disease = random.choice(list(DISEASE_DB.keys()))
    info = DISEASE_DB[disease]

    return render_template(
        "disease.html",
        image=img_path,
        disease=disease,
        symptoms=info["symptoms"],
        treatment=info["treatment"]
    )
# =========================================================
# ================= STEP 2 : DISEASE ALERTS ================
# =========================================================

# ---- AREA BASED ALERT DATABASE ----
ALERT_DB = {
    "Tomato": {
        "Chennai": {
            "disease": "Bacterial Spot",
            "risk": "High",
            "prevention": "Avoid overhead irrigation and spray copper fungicide."
        },
        "Coimbatore": {
            "disease": "Leaf Blight",
            "risk": "Medium",
            "prevention": "Ensure proper drainage and use Mancozeb spray."
        }
    },
    "Rice": {
        "Thanjavur": {
            "disease": "Blast Disease",
            "risk": "High",
            "prevention": "Use resistant varieties and balanced nitrogen."
        }
    }
}

# ---- ALERT PAGE ----
@app.route("/alerts")
def alerts_page():
    return render_template("alerts.html")

# ---- CHECK ALERTS ----
@app.route("/check-alerts", methods=["POST"])
def check_alerts():
    crop = request.form.get("crop")
    area = request.form.get("area")

    alert = ALERT_DB.get(crop, {}).get(area)

    return render_template(
        "alerts.html",
        crop=crop,
        area=area,
        alert=alert
    )
# =========================================================
# ============== STEP 3 : AI FARMING ASSISTANT =============
# =========================================================

# ---- SIMPLE AI CHAT LOGIC ----
def ai_chat_response(question):
    q = question.lower()

    if "yellow" in q or "spots" in q:
        return "Yellow spots usually indicate nutrient deficiency or bacterial infection. Apply DAP and monitor irrigation."
    elif "dying" in q or "dry" in q:
        return "Plant drying may be due to water stress or disease. Ensure proper watering and check for leaf diseases."
    elif "pest" in q or "insect" in q:
        return "Pest attack detected. Use neem oil spray or recommended pesticide."
    else:
        return "Please provide more details about the leaf symptoms for accurate advice."

# ---- CHAT PAGE ----
@app.route("/chat")
def chat_page():
    return render_template("chat.html")

# ---- CHAT RESPONSE ----
@app.route("/ask-chat", methods=["POST"])
def ask_chat():
    question = request.form.get("question")

    answer = ai_chat_response(question)

    # Voice generation
    voice_file = f"{uuid.uuid4()}.mp3"
    voice_path = os.path.join(VOICE_FOLDER, voice_file)
    gTTS(text=answer, lang="en").save(voice_path)

    return render_template(
        "chat.html",
        question=question,
        answer=answer,
        voice=voice_path
    )
# =========================================================
# ============== STEP 4 : FERTILIZER CALCULATOR ===========
# =========================================================

# ---- FERTILIZER RATES (kg per acre) ----
FERTILIZER_RATES = {
    "Tomato": {"urea": 50, "dap": 40, "mop": 30},
    "Rice": {"urea": 60, "dap": 30, "mop": 20},
    "Wheat": {"urea": 55, "dap": 35, "mop": 25}
}

@app.route("/fertilizer")
def fertilizer_page():
    return render_template("fertilizer.html")

@app.route("/calculate-fertilizer", methods=["POST"])
def calculate_fertilizer():
    crop = request.form.get("crop")
    area = float(request.form.get("area"))

    rates = FERTILIZER_RATES[crop]

    urea = rates["urea"] * area
    dap = rates["dap"] * area
    mop = rates["mop"] * area

    # 1 bag = 50 kg
    result = {
        "urea": (urea, round(urea / 50, 1)),
        "dap": (dap, round(dap / 50, 1)),
        "mop": (mop, round(mop / 50, 1))
    }

    return render_template(
        "fertilizer.html",
        crop=crop,
        area=area,
        result=result
    )
# =========================================================
# ============== STEP 5 : CULTIVATION TIPS ================
# =========================================================

CULTIVATION_DB = {
    "Tomato": {
        "pre": "Select healthy seeds and prepare soil with organic manure.",
        "week1_2": "Seedling stage. Ensure regular watering and avoid waterlogging.",
        "week3_6": "Vegetative growth stage. Apply nitrogen fertilizer and monitor pests.",
        "pests": ["Aphids", "Whiteflies", "Leaf Miners"]
    },
    "Rice": {
        "pre": "Prepare nursery beds and select certified seeds.",
        "week1_2": "Transplant seedlings and maintain shallow water.",
        "week3_6": "Tillering stage. Apply urea and monitor leaf folder.",
        "pests": ["Stem Borer", "Leaf Folder", "Brown Planthopper"]
    },
    "Wheat": {
        "pre": "Land preparation with proper leveling and seed treatment.",
        "week1_2": "Germination stage. Maintain soil moisture.",
        "week3_6": "Crown root initiation stage. Apply nitrogen fertilizer.",
        "pests": ["Aphids", "Armyworm"]
    }
}

@app.route("/cultivation")
def cultivation_page():
    return render_template("cultivation.html")

@app.route("/cultivation-tips", methods=["POST"])
def cultivation_tips():
    crop = request.form.get("crop")
    tips = CULTIVATION_DB.get(crop)

    return render_template(
        "cultivation.html",
        crop=crop,
        tips=tips
    )
# =========================================================
# ============== STEP 6 : MARKETPLACE =====================
# =========================================================

AGRI_SHOPS = [
    {
        "name": "Patel Krishi Seva Kendra",
        "distance": "9 km",
        "verified": True
    },
    {
        "name": "Sai Ram Agri Shop",
        "distance": "13 km",
        "verified": True
    },
    {
        "name": "Kumar Agri Shop",
        "distance": "19 km",
        "verified": True
    }
]

PRODUCTS = [
    {
        "name": "Urea Fertilizer",
        "price": "₹300 / bag",
        "link": "https://www.amazon.in/"
    },
    {
        "name": "DAP Fertilizer",
        "price": "₹1350 / bag",
        "link": "https://www.amazon.in/"
    },
    {
        "name": "Vegetable Seeds",
        "price": "₹120 / pack",
        "link": "https://www.amazon.in/"
    }
]

@app.route("/marketplace")
def marketplace():
    return render_template(
        "marketplace.html",
        shops=AGRI_SHOPS,
        products=PRODUCTS
    )
# =========================================================
# ============== STEP 7 : PROFIT & EXPENSE TRACKER ========
# =========================================================

CROP_PRICE = {
    "Tomato": 15000,
    "Rice": 12000,
    "Wheat": 10000,
    "Mango": 30000
}

@app.route("/profit")
def profit_page():
    return render_template("profit.html")

@app.route("/calculate-profit", methods=["POST"])
def calculate_profit():
    crop = request.form.get("crop")
    area = float(request.form.get("area"))
    expense = float(request.form.get("expense"))

    income = CROP_PRICE[crop] * area
    profit = income - expense

    chart_labels = ["Income", "Expense", "Profit"]
    chart_data = [income, expense, profit]

    return render_template(
        "profit.html",
        crop=crop,
        area=area,
        expense=expense,
        income=income,
        profit=profit,
        labels=chart_labels,
        data=chart_data
    )
# -------------------- RUN --------------------
if __name__ == "__main__":
    app.run(debug=True)