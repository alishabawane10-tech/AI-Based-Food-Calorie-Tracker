import streamlit as st
from ai_engine import get_two_healthy_swaps
from database import get_user, get_today_meals

st.set_page_config(page_title=" Healthy Swaps", page_icon="🥗", layout="wide")

if "user" not in st.session_state or st.session_state["user"] is None:
    st.warning("Please LOGIN first.")
    st.stop()

user = get_user(st.session_state["user"]["email"])
today_meals = get_today_meals(user["email"])

st.title("🥗 Healthy Swaps (2 Healthier Food Alternatives)")
st.write("Get **two lower-calorie, nutrient-rich alternatives** from the same food category.")

default_food = st.session_state.get(
    "latest_analyzed_food",
    today_meals[-1]["food_name"] if today_meals else "Chole Bhature"
)

target_food = st.text_input("Food Item to Replace:", value=default_food)

if st.button("✨ Suggest Healthier Alternatives", type="primary"):
    if target_food.strip():
        with st.spinner("Generating 2 healthier alternatives."):
            try:
                swaps = get_two_healthy_swaps(target_food.strip(), user["daily_calorie_goal"])
                st.session_state["healthy_swaps_data"] = swaps
                st.session_state["healthy_swaps_query"] = target_food.strip()
            except Exception as e:
                st.error(f"Error generating swaps: {e}")

if "healthy_swaps_data" in st.session_state:
    data = st.session_state["healthy_swaps_data"]
    orig_cal = data.get("original_calories", 450)
    st.markdown("---")
    st.subheader(f"Healthier Alternatives for: {st.session_state['healthy_swaps_query']} (~{orig_cal} kcal)")

    col1, col2 = st.columns(2)
    for idx, key in enumerate(["swap_1", "swap_2"], start=1):
        item = data[key]
        saved = max(0, orig_cal - item["calories"])
        with (col1 if idx == 1 else col2):
            st.success(f"### Alternative {idx}: {item['dish_name']}")
            st.metric("Calories", f"{item['calories']} kcal", f"Saves ~{saved} kcal")
            st.write(
                f"**Nutrients:** Carbs: `{item['carbs_g']}g` | Fats: `{item['fat_g']}g` | "
                f"Protein: `{item['protein_g']}g` | Calcium: `{item['calcium_mg']}mg`"
            )
            st.write(f"**Vitamins:** {item['vitamins']}")
            st.info(f"**Why it is healthier:** {item['benefit']}")
            
            
            st.markdown("---")
if st.button("Log Another Meal", use_container_width=True):
    st.switch_page("pages/4_Food_Input.py")