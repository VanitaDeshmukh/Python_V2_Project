import streamlit as st
import pymysql
from utils.database import db
from utils.helpers import verify_password

# GLOBAL STYLES AND THEME
def add_custom_css():
    """Inject custom styling for the Streamlit app with minimal spacing."""
    st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@700&family=Poppins:wght@400;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary-color: #1A2A6C;
            --accent-color: #D4AF37;
            --bg-color: #F5F5DC;
            --text-color: #333;
            --shadow: 0 4px 24px rgba(26,42,108,0.09);
        }

        /* APP */
        .stApp {
            background: #A7C7E7;
            font-family: 'Poppins', sans-serif;
            color: var(--text-color);
            padding: 0.8rem; /* tighter page padding */
        }

        /* HEADER */
        h1 {
            font-family: 'Merriweather', serif;
            margin: 0.2rem 0 !important; /* really small margin top/bottom */
            font-weight: 700;
            color: var(--primary-color);
            text-align: center;
        }

        /* UNIVERSAL WIDGET GAP REDUCER */
        .stTextInput, .stRadio, .stButton, .stForm, .stSelectbox, .stMarkdown {
            margin-bottom: 0.2rem !important; /* was ~1.0rem */
        }

        .stRadio > div { 
            gap: 0.2rem !important; /* less gap between radio buttons */
        }

        /* INPUTS */
        .stTextInput>div>div>input, 
        .stTextInput>div>div>textarea {
            border-radius: 8px;
            border: 1.5px solid var(--primary-color);
            padding: 6px 10px; /* smaller inside padding */
            font-size: 0.95rem;
        }

        /* BUTTONS */
        form > div > div > button, 
        div.stButton > button {
            background-color: var(--primary-color);
            color: white;
            font-weight: 600;
            border-radius: 6px;
            padding: 6px 14px;
            font-size: 0.95rem;
            margin-bottom: 0.2rem !important; /* less spacing below button */
            width: 100%;
        }

        form > div > div > button:hover, 
        div.stButton > button:hover {
            background-color: #284a8a;
        }

        /* REGISTER + BACK buttons styling */
        div.stButton > button[aria-label="📝 Register Here"], 
        div.stButton > button[aria-label="🏠 Back to Home"] {
            width: 100%;
            margin-bottom: 0 !important; /* almost touching */
        }

        /* HR line spacing reduced */
        hr {
            margin: 0.5rem 0 !important;
        }
    </style>
    """, unsafe_allow_html=True)


    # def validate_user(self, username, password, role):
    #     user = self.get_user_by_username(username)
    #     if user and user["role"].lower() == role.lower():
    #         stored_hash = user.get("password")
    #         if verify_password(password, stored_hash):
    #             return user
    #     return None

def centered_header(func):
    """Decorator to center the header text."""
    def wrapper(*args, **kwargs):
        content = func(*args, **kwargs)
        st.markdown(
            f"<h1>{content}</h1>",
            unsafe_allow_html=True
        )
    return wrapper

# LOGIN PAGE CLASS 
class LoginPage:
    def __init__(self):
        st.set_page_config(page_title="Login Portal", layout="centered")
        add_custom_css()
        self.db_manager = db
        
        if "preferred_role" not in st.session_state:
            st.session_state.preferred_role = "Caretaker"

    @centered_header
    def show_title(self):
        return "🔐 Login Portal"

    def role_selector(self):
        """Role selection radio button."""
        default_idx = ["Caretaker", "Caregiver"].index(st.session_state.preferred_role)
        role = st.radio(
            "Select your role:",
            ["Caretaker", "Caregiver"],
            index=default_idx,
            horizontal=True,
            key="role_radio"
        )
        st.session_state.preferred_role = role
        return role

    def login_form(self, role):
        """Display login form for user authentication."""
        with st.form(key="login_form"):
            st.write("### Login Credentials")
            username = st.text_input("🧑 Username", max_chars=30, placeholder="Enter your username")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            login_btn = st.form_submit_button("Login")

            if login_btn:
                matched_user = self.db_manager.validate_user(username, password, role)
                if matched_user:
                    st.success(f"✅ Welcome back, {matched_user.get('name', matched_user['username'])}!")
                    st.session_state["user"] = matched_user
                    st.session_state["logged_in"] = True
                    st.query_params.clear()
                    if role == "Caretaker":
                        st.switch_page("pages/Caretaker_dashboard.py")
                    else:
                        st.switch_page("pages/Caregiver_dashboard.py")
                else:
                    st.error("❌ Invalid credentials or role mismatch.")

    def registration_prompt(self, role):
        st.markdown("---")
        st.write(f"###### Not registered as a {role}?")
        if st.button("📝 Register Here", key="register_button"):
            st.session_state["preferred_role"] = role
            if role == "Caretaker":
                st.switch_page("pages/CaretakerRegister.py")
            else:
                st.switch_page("pages/CaregiverRegister.py")

    def back_to_home_button(self):
        st.markdown("---")
        if st.button("🏠 Back to Home", key="home_button"):
            st.switch_page("home.py")

    def run(self):
        self.show_title()
        role = self.role_selector()
        st.markdown("---")
        self.login_form(role)
        self.registration_prompt(role)
        self.back_to_home_button()


# APP RUNNER
def main():
    LoginPage().run()


if __name__ == "__main__":
    main()
