import streamlit as st
from database import register_user, login_user, USE_MONGO

st.set_page_config(
    page_title="AI-Based Food Calorie Tracker | Login",
    page_icon="🥗",
    layout="wide"
)

st.markdown("""
<style>
    .banner {
        background: linear-gradient(135deg, #0d9488 0%, #059669 100%);
        padding: 1.8rem;
        border-radius: 14px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 6px 18px rgba(13, 148, 136, 0.25);
    }
    .step-box {
        background-color: coral orange;
        border-left: 4px solid #0d9488;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

if "user" not in st.session_state:
    st.session_state["user"] = None

st.markdown("""
<div class="banner">
    <h1>🥗 AI - Based Food Calorie Tracker</h1>
    <p style="margin:0; font-size:1.05rem;">
        WELCOME!!
</div>
""", unsafe_allow_html=True)


if st.session_state["user"] is None:
    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        st.subheader("User Authentication")
        tab_login, tab_reg = st.tabs(["🔐 Login", "📝 Register New User"])

        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email Address", placeholder="student@kdkce.edu.in")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Login", use_container_width=True, type="primary"):
                    user_record = login_user(email.strip().lower(), password)
                    if user_record:
                        st.session_state["user"] = user_record
                        st.success(f"Welcome, {user_record['username']}!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")

        with tab_reg:
            with st.form("register_form"):
                username = st.text_input("Full Name", placeholder="Enter your name")
                new_email = st.text_input("Email Address", placeholder="abc@gmail.com")
                new_pass = st.text_input("Create Password (min 6 chars)", type="password")
                if st.form_submit_button("Create Account", use_container_width=True):
                    if username.strip() and new_email.strip() and len(new_pass) >= 6:
                        ok, msg = register_user(username.strip(), new_email.strip().lower(), new_pass)
                        if ok:
                            st.session_state["user"] = login_user(new_email.strip().lower(), new_pass)
                            st.rerun()
                        else:
                            st.error(msg)
                    else:
                        st.warning("Please enter valid details (password must be at least 6 characters).")

else:
    from database import get_user, update_user_profile
    user = get_user(st.session_state["user"]["email"])
    st.sidebar.success(f"👤 Logged in: **{user['username']}**")
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state["user"] = None
        st.rerun()

    st.subheader("📝 User Body & Exercise Input")
    with st.form("user_body_input_form"):
        col1, col2 = st.columns(2)
        with col1:
            gender = st.radio("Gender", ["Male", "Female"], index=0 if user["gender"] == "Male" else 1, horizontal=True)
            age = st.number_input("Age (Years)", 10, 100, int(user["age"]))
            weight = st.number_input("Weight (kg)", 20.0, 250.0, float(user["weight_kg"]), step=0.5)
        with col2:
            height = st.number_input("Height (cm)", 90.0, 240.0, float(user["height_cm"]), step=0.5)
            exercise_options = [
                "Sedentary (Little or no exercise)",
                "Lightly Active (Exercise 1-3 days/week)",
                "Moderately Active (Exercise 3-5 days/week)",
                "Very Active (Hard exercise 6-7 days/week)"
            ]
            default_idx = exercise_options.index(user["exercise_level"]) if user["exercise_level"] in exercise_options else 2
            exercise_level = st.selectbox("Exercise Level", exercise_options, index=default_idx)

        if st.form_submit_button(" Save ", use_container_width=True, type="primary"):
            updates = {
                "gender": gender,
                "age": age,
                "weight_kg": weight,
                "height_cm": height,
                "exercise_level": exercise_level
            }
            update_user_profile(user["email"], updates)
            st.session_state["user"].update(updates)
            st.switch_page("pages/3_Daily_Calorie_Target.py")