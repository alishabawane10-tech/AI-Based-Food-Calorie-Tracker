# 🥗 AI - Based Food Calorie Tracker

A 7-page intelligent dietary and hydration tracking web application built with **Python, Streamlit, TensorFlow/Keras (CNN), Google Gemini API, MongoDB Atlas, and IFCT/USDA Nutrition Datasets**.

---

## 🚀 Application Workflow (7-Page Architecture)
1. **Page 1 — LOGIN and PROFILE:** Secure authentication using `bcrypt` password hashing and MongoDB Atlas / SQLite storage.
2. **Page 2 — User Input:** Collects body parameters (**Weight, Height, Age, Gender, and Exercise Level**).
3. **Page 3 — Daily Calorie Target:** Computes Basal Metabolic Rate (**BMR**) and Total Daily Energy Expenditure (**TDEE**) via the Mifflin-St Jeor equation.
4. **Page 4 — Food Input:** Accepts meal **images** (Camera / File Upload) processed through a **TensorFlow/Keras MobileNetV2 CNN** and **text descriptions**.
5. **Page 5 — Nutrient Calculator:** Computes **Calories, Carbohydrates, Fats, Protein, Calcium, and Vitamins** using **IFCT (Indian Food Composition Tables)**, **USDA FoodData Central**, and **Google Gemini Vision AI**.
6. **Page 6 — Water Tracker:** Suggests and tracks personalized daily water intake in **Litres and Glasses (250 ml)** based on body weight and logged meals.
7. **Page 7 — Healthy Swaps:** Recommends **2 healthier same-category food alternatives** with lower calories and improved nutrient balance.

---

## 🛠️ Tech Stack & Versions
- **Language:** Python `3.10+`
- **Frontend:** Streamlit `1.38+`
- **Deep Learning Backend:** TensorFlow / Keras `2.15+` (`MobileNetV2` CNN)
- **Data Processing:** Pandas `2.2+`, NumPy `1.26+`, Pillow `10.4+`
- **AI Engine:** Google GenAI SDK (`google-genai`, `gemini-2.5-flash`)
- **Database & Datasets:** MongoDB Atlas (`pymongo`), Local `SQLite` fallback, Indian Food (IFCT 2017) & USDA FoodData Central

---

## ⚙️ Installation & Setup

```bash
# 1. Clone the repository
git clone https://github.com<your-username>/AI-Based-Food-Calorie-Tracker.git
cd AI-Based-Food-Calorie-Tracker

# 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate    # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add credentials in .env
# GEMINI_API_KEY="your_api_key"   from Google AI Studio Keys > Generate key and add
# MONGO_URI="your_mongodb_atlas_uri"  from MongoDB Atlas > Create DB/Cluster and add Mongodb URI for python using drivers

# 5. Run the Streamlit app
streamlit run LOGIN_and_PROFILE.py
