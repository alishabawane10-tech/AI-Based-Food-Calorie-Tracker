import streamlit as st
from PIL import Image
from cnn_model import predict_food_cnn
from database import get_user

st.set_page_config(page_title="Food Input", page_icon="📸", layout="wide")

if "user" not in st.session_state or st.session_state["user"] is None:
    st.warning("Please LOGIN first.")
    st.stop()

user = get_user(st.session_state["user"]["email"])
st.title("📸 Food Input: Image & Text Description")
st.write(f"Active Daily Calorie Limit: **{user['daily_calorie_goal']} kcal**")

col1, col2 = st.columns(2)

with col1:
    st.subheader("1.Food Image Input")
    img_source = st.radio("Select Image Source:", ["Upload Image File", "Capture with Camera"], horizontal=True)
    food_image = None

    if img_source == "Upload Image File":
        uploaded = st.file_uploader("Choose a meal photo (JPG, JPEG, PNG)", type=["jpg", "jpeg", "png"])
        if uploaded:
            food_image = Image.open(uploaded)
    else:
        cam_img = st.camera_input("Take a photo of your food")
        if cam_img:
            food_image = Image.open(cam_img)

    if food_image:
        st.image(food_image, caption="Uploaded Food Image", width=350)

with col2:
    st.subheader("2. Text Description Input")
    food_text = st.text_area(
        "Describe your food items and quantity:",
        height=180,
        placeholder="Example: 1 ate 2 Masala Dosa with sambar, or 1 bowl Dal Tadka with 2 Roti"
    )

if st.button("➡️ Submit", type="primary", use_container_width=True):
    if food_image is None and not food_text.strip():
        st.warning("Please provide either a food image or a text description.")
    else:
        cnn_label = ""
        cnn_conf = 0.0
        if food_image is not None:
            with st.spinner("Analyzing image..."):
                cnn_label, cnn_conf = predict_food_cnn(food_image)

        st.session_state["pending_food_image"] = food_image
        st.session_state["pending_food_text"] = food_text.strip()
        st.session_state["cnn_predicted_label"] = cnn_label
        st.session_state["cnn_confidence"] = cnn_conf

        st.success("✅ Food input captured successfully!")
        
        st.switch_page("pages/4_Nutrient_Calculator.py")