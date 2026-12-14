import streamlit as st
import pandas as pd
from ai_engine import analyze_nutrients_with_gemini
from database import get_user, save_meal_log, get_today_meals, search_dataset_food

st.set_page_config(page_title="Nutrient Calculator", page_icon="🧪", layout="wide")

if "user" not in st.session_state or st.session_state["user"] is None:
    st.warning("Please LOGIN first.")
    st.stop()

user = get_user(st.session_state["user"]["email"])
st.title("🧪 Food Nutrient Calculator & Daily Log")

food_image = st.session_state.get("pending_food_image", None)
food_text = st.session_state.get("pending_food_text", "")
cnn_label = st.session_state.get("cnn_predicted_label", "")
cnn_conf = st.session_state.get("cnn_confidence", 0.0)

if food_image is None and not food_text:
    st.info("No new food input found. Please submit a food image or text description first.")
else:
    st.subheader("📸 Submitted Food Input")
    col1, col2 = st.columns(2)

    if st.button("🔬 Calculate Nutrients & Save", type="primary"):
        with st.spinner("Analyzing Calories, Carbohydrates, Fats, Calcium, and Vitamins..."):
            try:
                # Check local IFCT/USDA dataset first for reference
                dataset_match = search_dataset_food(food_text if food_text else cnn_label)
                result = analyze_nutrients_with_gemini(food_image, food_text, cnn_label)

                if dataset_match and not food_image:
                    result["calcium_mg"] = dataset_match["calcium_mg"]
                    result["vitamins"] = dataset_match["vitamins"]

                st.session_state["calculated_nutrients"] = result
                st.session_state["latest_analyzed_food"] = result["food_name"]
                st.session_state["latest_extra_water_ml"] = result.get("extra_water_ml", 250)

                save_meal_log(
                    user["email"],
                    result["food_name"],
                    result["serving_desc"],
                    result["calories"],
                    result["protein_g"],
                    result["carbs_g"],
                    result["fat_g"],
                    result["calcium_mg"],
                    result["vitamins"]
                )
                st.success(f"✅ **{result['food_name']}** saved to your daily nutrition log!")
            except Exception as e:
                st.error(f"Error calculating nutrients: {e}")

if "calculated_nutrients" in st.session_state:
    res = st.session_state["calculated_nutrients"]
    st.markdown("---")
    st.subheader(f"📊 Detailed Nutrient Profile: {res['food_name']} ({res['serving_desc']})")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Calories", f"{res['calories']} kcal")
    m2.metric("Carbohydrates", f"{res['carbs_g']} g")
    m3.metric("Fats", f"{res['fat_g']} g")
    m4.metric("Protein", f"{res['protein_g']} g")
    m5.metric("Calcium", f"{res['calcium_mg']} mg")

    st.info(f"💊 **Vitamins Present:** {res['vitamins']}")
    st.write(res.get("nutrition_notes", ""))

# Today's Cumulative Log
st.markdown("---")
st.subheader("📅 Today's Logged Meals Summary")
meals = get_today_meals(user["email"])
if meals:
    df = pd.DataFrame(meals)[["food_name", "serving_desc", "calories", "carbs_g", "fat_g", "calcium_mg", "vitamins"]]
    df.columns = ["Food Item", "Portion", "Calories (kcal)", "Carbs (g)", "Fats (g)", "Calcium (mg)", "Vitamins"]
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.write("No meals logged today yet.")
    
st.markdown("---")
if st.button("💧Go to Water Tracker", type="primary", use_container_width=True):
    st.switch_page("pages/5_Water_Tracker.py")