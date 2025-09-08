import streamlit as st
import pymysql
from contextlib import contextmanager

# Decorator for styled markdown headers
def styled_header(color="#1A2A6C", font_size="20px"):
    def decorator(func):
        def wrapper(*args, **kwargs):
            content = func(*args, **kwargs)
            st.markdown(
                f"<h3 style='color:{color}; font-size:{font_size}; font-family: Merriweather, serif; letter-spacing:0.5px;'>{content}</h3>",
                unsafe_allow_html=True
            )
        return wrapper
    return decorator


# Service generator (fallback list)
def service_generator():
    services = [
        ("🛁 Bathing Assistance", "Gentle support with privacy and dignity."),
        ("💇 Grooming Help", "Hair care, nail trimming, and neat presentation."),
        ("🦷 Oral Hygiene", "Regular dental routines and comfort checks."),
        ("💊 Medication Reminders", "Timely reminders and care tracking."),
        ("🛏️ Bed Hygiene", "Support with cleanliness and comfort."),
        ("🧼 Dressing & Mobility", "Gentle aid with clothing and movement."),
    ]
    for title, desc in services:
        yield title, desc

# Main App 
class SeniorHygieneApp:
    def __init__(self):
        st.set_page_config(page_title="Senior Hygiene Caretaker", layout="wide")
        self.add_custom_css()

    def add_custom_css(self):
        st.markdown("""
        <link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@700&family=Poppins:wght@400;600&display=swap" rel="stylesheet">
        <style>
            /* Hide the white top bar (decoration area) */
            [data-testid="stDecoration"] {
                display: none;
            }
                    
            # /* Hide Streamlit default elements */
            # #MainMenu {display: none;}
            # footer {display: none;}
            # header {display: none;}
            # .stDeployButton {display: none;}
                    
            :root {
                --primary-color: #1A2A6C; /* Dark Blue Theme */
                --accent-color: #D4AF37;
                --bg-color: #F5F5DC;
                --card-bg: #fff;
                --text-color: #333;
                --shadow: 0 4px 24px rgba(26,42,108,0.09);
            }
                    
            /* Hide Streamlit default elements */
            #MainMenu {display: none;}
                footer {display: none;}
                header {display: none;}
                .stDeployButton {display: none;}


            .stApp {
                background: #A7C7E7;
                font-family: 'Poppins', sans-serif;
                color: var(--text-color);
            }
            h1,h2,h3,h4 {
                font-family: 'Merriweather', serif;
                color: var(--primary-color);
                font-weight: 700;
                letter-spacing: 0.5px;
            }
            /* Login Button */
            div.stButton > button {
                background-color: #002B5B !important; /* Dark Blue */
                color: white !important;
                font-weight: 600;
                border-radius: 8px;
                padding: 10px 20px;
                border: none;
                box-shadow: var(--shadow);
                transition: all 0.3s ease;
                font-size: 1rem;
            }
            div.stButton > button:hover {
                background-color: #1A3A8C !important; /* lighter dark blue on hover */
                color: #e6e9f0 !important;
                box-shadow: 0 7px 30px rgba(26,42,108,0.23);
            }
            /* Service Cards */
            .service-card {
                
                background-color: var(--card-bg);
                padding: 1.3rem 1.2rem;
                border-radius: 12px;
                box-shadow: var(--shadow);
                margin-bottom: 1.5rem;
                border: 1.5px solid #dde7fb;
                transition: box-shadow 0.3s, border-color 0.2s, transform 0.25s;
                min-height: 200px;
                display: flex;
                flex-direction: column;
                justify-content: space-between; /* Optional: keeps spacing tidy */
            }
            }
            .service-card:hover {
                border-color: var(--accent-color);
                box-shadow: 0 8px 24px rgba(26,42,108,0.18);
                transform: translateY(-4px) scale(1.03);
            }
            .services-title {
                text-align: center;
                font-size: 27px;
                font-weight: 700;
                color: var(--primary-color);
                font-family: 'Merriweather', serif;
                margin-bottom: 24px;
                letter-spacing: 0.5px;
            }
            .banner-text p {
                font-size: 17px;
                color: #444;
                font-style: italic;
            }
            section[data-testid="stSidebar"] {
                background: #fff;
                border-radius: 13px;
                padding: 1.7rem 1.1rem 1rem 1.1rem;
                box-shadow: 0 4px 24px rgba(26,42,108,0.07);
            }
        </style>
        """, unsafe_allow_html=True)

    def run(self):
        self.render_header()
        st.markdown("---")
        self.render_compassion_message()
        self.render_why_choose_us()
        self.render_services()

    def render_header(self):
        header_cols = st.columns([8, 40, 6])
        with header_cols[0]:
            st.image("assets/logo.png", width=150)
        with header_cols[1]:
            self.render_centered_title_and_banner()
        with header_cols[2]:
            if st.button("🔐 Login"):
                st.switch_page("pages/Login.py")

    def render_centered_title_and_banner(self):
        st.markdown("""
        <div class="banner-text" style="text-align: center; line-height: 1.3;">
            <h2>👵🛁 Senior Hygiene Caretaker</h2>
            <p>Your trusted partner for hygiene, dignity,<br> and coordinated elder care at home.</p>
        </div>
        """, unsafe_allow_html=True)
        st.image("assets/banner3.jpg", use_container_width=True)

    @styled_header()
    def render_compassion_message(self):
        return "💙 Care with Compassion for Our Elderly"

    def render_why_choose_us(self):
        st.subheader("🌟 Why Choose Us?")
        st.write("""
        - 🧼 Trusted daily hygiene management  
        - 👩‍⚕️ Verified caregivers with skill and empathy  
        - 📊 Smart contracts and payment tracking  
        - 📅 Flexible care periods and options  
        """)

    def render_services(self):
        st.markdown("### 🧰 Types of Services We Offer for Elderly Care")

        row1 = st.columns(3)
        with row1[0]:
            st.markdown("#### 🛁 Bathing Assistance")
            st.write("Gentle support with privacy and dignity.")
        with row1[1]:
            st.markdown("#### 💇 Grooming Help")
            st.write("Hair care, nail trimming, and neat presentation.")
        with row1[2]:
            st.markdown("#### 🦷 Oral Hygiene")
            st.write("Regular dental routines and comfort checks.")

        row2 = st.columns(3)
        with row2[0]:
            st.markdown("#### 💊 Medication Reminders")
            st.write("Timely reminders and care tracking.")
        with row2[1]:
            st.markdown("#### 🛏️ Bed Hygiene")
            st.write("Support with cleanliness and comfort.")
        with row2[2]:
            st.markdown("#### 🧼 Dressing & Mobility")
            st.write("Gentle aid with clothing and movement.")
# Main function
def main():
    app = SeniorHygieneApp()
    app.run()


if __name__ == "__main__":
    main()
