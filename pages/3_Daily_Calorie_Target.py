import streamlit as st
from database import get_user, update_user_profile

st.set_page_config(page_title="Page 3: Daily Calorie Target", page_icon="🎯", layout="wide")

if "user" not in st.session_state or st.session_state["user"] is None:
    st.warning("Please LOGIN first.")
    st.stop()

user = get_user(st.session_state["user"]["email"])
st.title("🎯Calculate Daily Calorie Target")

weight = float(user["weight_kg"])
height = float(user["height_cm"])
age = int(user["age"])
gender = user["gender"]
exercise = user["exercise_level"]

# Mifflin-St Jeor Equation
if gender == "Male":
    bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
else:
    bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

multipliers = {
    "Sedentary (Little or no exercise)": 1.2,
    "Lightly Active (Exercise 1-3 days/week)": 1.375,
    "Moderately Active (Exercise 3-5 days/week)": 1.55,
    "Very Active (Hard exercise 6-7 days/week)": 1.725
}
tdee = int(bmr * multipliers[exercise])

# Base Daily Water Goal (Litres)
water_goal_l = round(weight * 0.035, 2)

update_user_profile(user["email"], {
    "daily_calorie_goal": tdee,
    "daily_water_goal_l": water_goal_l
})
st.session_state["user"]["daily_calorie_goal"] = tdee
st.session_state["user"]["daily_water_goal_l"] = water_goal_l

st.subheader("📋 Saved User Parameters")
p1, p2, p3, p4 = st.columns(4)
p1.metric("Weight", f"{weight} kg")
p2.metric("Height", f"{height} cm")
p3.metric("Age / Gender", f"{age} yrs ({gender})")
p4.metric("Activity Multiplier", f"{multipliers[exercise]}x")

st.markdown("---")
st.subheader("🔥 Calculated Energy Requirements")
c1, c2, c3 = st.columns(3)
c1.metric("Basal Metabolic Rate (BMR)", f"{int(bmr)} kcal/day")
c2.metric("Daily Calorie Target (TDEE)", f"{tdee} kcal/day")
c3.metric("Weight Loss Target (-400 kcal)", f"{max(1200, tdee - 400)} kcal/day")

st.success("✅ Your daily calorie target has been calculated and stored. ")
if st.button(" Add Food Image", type="primary", use_container_width=True):
    st.switch_page("pages/4_Food_Input.py")