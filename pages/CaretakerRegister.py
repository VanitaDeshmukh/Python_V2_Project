import streamlit as st
import re
from utils.database import db
from utils.helpers import hash_password, is_valid_password


def add_custom_css():
    st.markdown("""
    <style>
        :root {
            --primary-color: #1A2A6C;
            --accent-color: #D4AF37;
            --bg-color: #F5F5DC;
            --text-color: #333;
            --shadow: 0 4px 24px rgba(26,42,108,0.09);
        }
        .stApp {
            background: #A7C7E7;
            font-family: 'Poppins', sans-serif;
            color: var(--text-color);
            padding: 1.5rem 1rem 2rem 1rem;
        }
        h1 {
            font-family: 'Merriweather', serif;
            font-weight: 700;
            color: var(--primary-color);
            text-align: center;
            margin: 0.5rem 0 1.5rem 0;
            letter-spacing: 0.5px;
        }
        label {
            font-weight: 600;
            color: var(--primary-color);
        }
        .stTextInput>div>div>input, 
        .stNumberInput>div>input,
        .stTextArea>div>textarea {
            border-radius: 12px;
            border: 1.5px solid var(--primary-color);
            padding: 8px 12px;
            font-size: 1rem;
            font-family: 'Poppins', sans-serif;
            transition: border-color 0.3s ease;
        }
        .stTextInput>div>div>input:focus,
        .stNumberInput>div>input:focus,
        .stTextArea>div>textarea:focus {
            border-color: var(--accent-color);
            outline: none;
            box-shadow: 0 0 10px var(--accent-color);
        }
        div.stMultiSelect > div > div > div > div {
            border-radius: 12px !important;
            border: 1.5px solid var(--primary-color) !important;
        }
        form > div > div > button {
            background-color: var(--primary-color);
            color: white;
            font-weight: 600;
            border-radius: 15px;
            padding: 10px 24px;
            border: none;
            box-shadow: 2px 4px 8px rgba(26, 42, 108, 0.3);
            font-family: 'Poppins', sans-serif;
            font-size: 1rem;
            cursor: pointer;
            width: 100%;
            transition: background-color 0.3s ease;
        }
        form > div > div > button:hover {
            background-color: #284a8a;
        }
        div.stButton > button {
            background: var(--primary-color);
            color: white;
            border-radius: 12px;
            padding: 8px 20px;
            font-weight: 600;
            box-shadow: 2px 4px 10px rgba(26,42,108,0.25);
            transition: background-color 0.3s, box-shadow 0.3s;
            cursor: pointer;
            font-family: 'Poppins', sans-serif;
            font-size: 1rem;
            width: 100%;
            margin-top: 1rem;
        }
        div.stButton > button:hover {
            background: #1b4f72;
            box-shadow: 4px 8px 20px rgba(27,79,114,0.6);
        }
        hr {
            margin: 2rem 0;
            border-top: 1.5px solid #aaccee;
        }
        .stColumns > div {
            padding-right: 1.5rem;
        }
    </style>
    """, unsafe_allow_html=True)


def centered_header(func):
    def wrapper(*args, **kwargs):
        content = func(*args, **kwargs)
        st.markdown(f"<h1>{content}</h1>", unsafe_allow_html=True)
    return wrapper


class CaretakerRegistrationPage:
    def __init__(self):
        st.set_page_config(page_title="Caretaker Registration", layout="centered")
        add_custom_css()
        self.db_manager = db
        if "contact_input" not in st.session_state:
            st.session_state["contact_input"] = ""

    @centered_header
    def page_title(self):
        return "📝 Caretaker Registration"

    @staticmethod
    def clean_digits(text):
        return "".join(filter(str.isdigit, text))

    def render_form(self):
        with st.form(key="registration_form"):
            left_col, right_col = st.columns(2)

            with left_col:
                username = st.text_input("🧑 Username", max_chars=20, placeholder="Create a unique username")
                password = st.text_input("🔒 Password", type="password",
                                         placeholder="Min 8 chars, uppercase, lowercase & digit")
                location = st.text_input("📍 Location", max_chars=50, placeholder="Your city or area")

            with right_col:
                name = st.text_input("📛 Full Name", max_chars=50)
                age = st.number_input("🎂 Age", min_value=18, max_value=120, help="Must be 18 or older")
                contact_raw = st.text_input(
                    "📞 Contact Number (10 digits)",
                    value=st.session_state["contact_input"],
                    max_chars=15,
                    placeholder="Enter 10-digit number"
                )
                cleaned_contact = self.clean_digits(contact_raw)
                if cleaned_contact != contact_raw:
                    st.session_state["contact_input"] = cleaned_contact

            submitted = st.form_submit_button("✅ Register")
            return {
                "submitted": submitted,
                "username": username.strip(),
                "password": password,
                "location": location.strip(),
                "name": name.strip(),
                "age": age,
                "cleaned_contact": cleaned_contact,
                "raw_contact": contact_raw,
            }

    def handle_submission(self, data):
        errors = []
        if self.db_manager.username_exists(data["username"]):
            errors.append("🚫 Username already exists.")
        if not data["username"] or not data["password"] or not data["name"] or not data["cleaned_contact"]:
            errors.append("⚠️ Please fill in all required fields.")
        if data["password"] and not is_valid_password(data["password"]):
            errors.append("⚠️ Password must be at least 8 characters long and include uppercase, lowercase and digit.")
        if data["cleaned_contact"] != self.clean_digits(data["raw_contact"]):
            errors.append("⚠️ Contact number should contain digits only.")
        if len(data["cleaned_contact"]) != 10:
            errors.append("⚠️ Contact number must be exactly 10 digits.")

        if errors:
            for err in errors:
                st.error(err)
            return False

        pwd_hash = hash_password(data["password"])
        self.db_manager.add_user(
            username=data["username"],
            password_hash=pwd_hash,
            role="Caretaker",
            name=data["name"],
            age=data["age"],
            location=data["location"],
            contact=data["cleaned_contact"],
            skills="",
        )
        st.success("✅ Registration successful! Redirecting to login...")
        st.session_state["preferred_role"] = "Caretaker"
        st.switch_page("pages/Login.py")
        return True

    def navigation_buttons(self):
        st.markdown("---")
        if st.button("🏠 Back to Home"):
            st.switch_page("home.py")

    def run(self):
        self.page_title()
        st.markdown("---")
        data = self.render_form()
        if data["submitted"]:
            self.handle_submission(data)
        self.navigation_buttons()


def main():
    page = CaretakerRegistrationPage()
    page.run()


if __name__ == "__main__":
    main()
