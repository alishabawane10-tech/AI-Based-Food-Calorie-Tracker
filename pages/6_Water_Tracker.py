import streamlit as st
from database import get_user, get_water_today, update_water_today, get_today_meals

st.set_page_config(page_title=" Water Tracker", page_icon="💧", layout="wide")

if "user" not in st.session_state or st.session_state["user"] is None:
    st.warning("Please LOGIN first.")
    st.stop()

user = get_user(st.session_state["user"]["email"])
st.title("💧 Smart Water Tracker ")

weight = float(user["weight_kg"])
base_water_l = round(weight * 0.035, 2)

# Suggest extra water based on logged meals today
today_meals = get_today_meals(user["email"])
food_water_bonus_l = round(len(today_meals) * 0.25, 2)  # +250 ml per meal for digestion
total_suggested_l = round(base_water_l + food_water_bonus_l, 2)
total_suggested_glasses = int(round(total_suggested_l / 0.25))  # 1 Glass = 250 ml

latest_food = st.session_state.get("latest_analyzed_food", None)
if latest_food:
    st.info(f"🍽️ Based on your logged food (**{latest_food}**) and body weight (**{weight} kg**), drink at least **1–2 extra glasses (250–500 ml)** of water to aid digestion and sodium balance.")

c1, c2, c3 = st.columns(3)
c1.metric("Base Hydration Need", f"{base_water_l} Litres", f"{int(round(base_water_l / 0.25))} Glasses")
c2.metric("Meal Digestion Bonus", f"+{food_water_bonus_l} Litres", f"+{len(today_meals)} Glasses")
c3.metric("Total Suggested Intake", f"{total_suggested_l} Litres", f"{total_suggested_glasses} Glasses (250ml)")

st.markdown("---")
water_status = get_water_today(user["email"])
consumed_l = water_status["liters_total"]
consumed_g = water_status["glasses_count"]

st.subheader("🥤 Track Your Daily Water Intake")
st.metric("Water Consumed Today", f"{consumed_l} L / {total_suggested_l} L", f"{consumed_g} / {total_suggested_glasses} Glasses")
st.progress(min(1.0, consumed_l / max(0.1, total_suggested_l)))

b1, b2 = st.columns(2)
if b1.button("➕ Drink 1 Glass (250 ml / 0.25 L)", use_container_width=True, type="primary"):
    update_water_today(user["email"], 1)
    st.rerun()

if b2.button("➖ Remove 1 Glass", use_container_width=True):
    update_water_today(user["email"], -1)
    st.rerun()

if consumed_l >= total_suggested_l:
    st.success("🎉 Congratulations! You have met your daily hydration goal.")
    
st.markdown("---")
if st.button("🥗View Healthy Food Swaps", type="primary", use_container_width=True):
    st.switch_page("pages/7_Healthy_Swaps.py")