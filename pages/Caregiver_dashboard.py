import streamlit as st
import pymysql
from contextlib import contextmanager
import datetime
from utils.database import db


def add_custom_css():
    """Inject custom styling to match the login page UI."""
    st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@700&family=Poppins:wght@400;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary-color: #1A2A6C;
            --bg-color: #F5F5DC;
            --text-color: #333;
            --shadow: 0 4px 24px rgba(26,42,108,0.09);
        }
        .stApp {
            background: #A7C7E7;
            font-family: 'Poppins', sans-serif;
            color: var(--text-color);
            padding: 0.8rem;
        }
        h1, h2, h3, h4 {
            font-family: 'Merriweather', serif;
            color: var(--primary-color);
            font-weight: 700;
            margin: 0.25rem 0;
        }
        .stTextInput, .stSelectbox, .stButton, .stMarkdown {
            margin-bottom: 0.3rem !important;
        }
        textarea, input[type="text"], input[type="password"], input[type="date"], input[type="time"] {
            border-radius: 8px !important;
            border: 1.5px solid var(--primary-color) !important;
            padding: 6px 10px !important;
            font-size: 0.95rem;
            color: var(--text-color);
        }
        div[data-baseweb="select"] > div {
            background-color: var(--primary-color) !important;
            border: 2px solid white !important;
            border-radius: 10px;
            color: white !important;
            font-weight: 600;
        }
        div[data-baseweb="select"] span {
            color: white !important;
        }
        ul[role="listbox"] li {
            background-color: var(--primary-color) !important;
            color: white !important;
            font-weight: 500;
        }
        ul[role="listbox"] li:hover {
            background-color: #284a8a !important;
            color: white !important;
        }
        div.stButton > button {
            background-color: var(--primary-color);
            color: white;
            font-weight: 600;
            border-radius: 6px;
            padding: 6px 14px;
            font-size: 0.95rem;
            box-shadow: var(--shadow);
            transition: background-color 0.3s ease;
        }
        div.stButton > button:hover {
            background-color: #284a8a;
            cursor: pointer;
        }
        .chat-bubble-left {
            background-color: #F1F0F0;
            border-radius: 15px 15px 15px 2px;
            padding: 10px 15px;
            max-width: 70%;
            margin-bottom: 10px;
            font-size: 0.9rem;
        }
        .chat-bubble-right {
            background-color: #d0f0c0;
            border-radius: 15px 15px 2px 15px;
            padding: 10px 15px;
            max-width: 70%;
            margin-bottom: 10px;
            font-size: 0.9rem;
            margin-left: auto;
        }
        .chat-sender {
            font-weight: 700;
            font-size: 0.8rem;
            color: var(--primary-color);
            margin-bottom: 3px;
        }
        .chat-timestamp {
            font-size: 0.7rem;
            color: #888;
            margin-bottom: 6px;
        }
        /* Footer buttons: Back to Home & Logout */
        div.stButton > button[aria-label="🏠 Back to Home"],
        div.stButton > button[aria-label="🔓 Logout"] {
            background-color: var(--primary-color) !important;
            color: white !important;
            font-weight: 700;
            border-radius: 8px;
            padding: 10px 24px;
            font-size: 1rem;
            box-shadow: 0 4px 10px rgba(0,0,0,0.15);
            border: none;
            width: auto !important;
            min-width: 140px;
        }
        div.stButton > button[aria-label="🏠 Back to Home"]:hover,
        div.stButton > button[aria-label="🔓 Logout"]:hover {
            background-color: #284a8a !important;
            box-shadow: 0 5px 15px rgba(0,0,0,0.25);
        }
                
                
    </style>
    """, unsafe_allow_html=True)

# DASHBOARD SECTIONS
def section_assigned_caretaker(db, caregiver_username):
    assignments = db.get_assignments_for_caregiver(caregiver_username)
    if not assignments:
        st.info("❌ You have not been assigned a caretaker yet.")
        return
    caretaker_username = assignments[0].get("caretaker")
    caretaker_user = db.get_user_by_username(caretaker_username) if caretaker_username else None
    caretaker_name = caretaker_user.get("name", caretaker_username) if caretaker_user else (caretaker_username or "Unknown")
    caretaker_contact = caretaker_user.get("contact", "Not Provided") if caretaker_user else "Not Provided"
    caretaker_location = caretaker_user.get("location", "Unknown") if caretaker_user else "Unknown"
    st.subheader("🧑‍⚕️ Assigned Caretaker")
    st.markdown(f"- 👤 Name: **{caretaker_name}**")
    st.markdown(f"- 📞 Contact: **{caretaker_contact}**")
    st.markdown(f"- 📍 Location: **{caretaker_location}**")


def section_assigned_tasks(db, caregiver_username):
    st.subheader("📝 Your Assigned Tasks")
    tasks = db.get_tasks_for_caregiver(caregiver_username)
    if not tasks:
        st.info("You have no assigned tasks.")
        return
    for t in tasks:
        st.markdown(f"""
        **🧾 Task:** {t.get('task', 'N/A')}   
        **⏰ Time:** {t.get('time', 'N/A')}   
        **📌 Status:** `{t.get('status', 'Pending')}`
        """)
        new_status = st.selectbox("Update Status", ["Pending", "Completed", "Missed"],
                                  index=["Pending", "Completed", "Missed"].index(t.get("status", "Pending")),
                                  key=f"status_{t['id']}")
        reason = ""
        if new_status == "Missed":
            reason = st.text_input("Reason for missing this task", key=f"reason_{t['id']}", value=t.get("reason", ""))
        if st.button("🔁 Update", key=f"update_{t['id']}"):
            db.update_task_status(t['id'], new_status, reason if new_status == "Missed" else "")
            st.success("✅ Task status updated.")
            st.rerun()


def section_chat(db, caregiver_username):
    st.subheader("💬 Chat with Your Caretaker")
    assignments = db.get_assignments_for_caregiver(caregiver_username)
    if not assignments:
        st.info("❌ You have not been assigned a caretaker yet.")
        return
    caretaker_username = assignments[0].get("caretaker")
    caretaker_user = db.get_user_by_username(caretaker_username) if caretaker_username else None
    caretaker_name = caretaker_user.get("name", caretaker_username) if caretaker_user else caretaker_username
    chat_history = db.get_chat_messages(caregiver_username, caretaker_username)
    for msg in chat_history:
        sender = "👤 You" if msg["from_user"] == caregiver_username else f"🧑‍⚕️ {caretaker_name}"
        bubble_class = "chat-bubble-right" if sender == "👤 You" else "chat-bubble-left"
        st.markdown(
            f"<div class='{bubble_class}'>"
            f"<div class='chat-sender'>{sender}</div>"
            f"<div class='chat-timestamp'>{msg['timestamp']}</div>"
            f"<div>{msg['message']}</div>"
            "</div>", unsafe_allow_html=True)
    new_msg = st.text_input("Write a message to your Caretaker", key="new_chat_message")
    if st.button("Send Message") and new_msg.strip():
        db.add_chat_message(caregiver_username, caretaker_username, new_msg.strip())
        st.rerun()


def main():
    st.set_page_config(page_title="Caregiver Dashboard", layout="wide")
    add_custom_css()
    st.title("👤 Caregiver Dashboard")

    user = st.session_state.get("user", {})
    if not user or user.get("role") != "Caregiver":
        st.warning("🚫 Only Caregivers can view this page.")
        st.stop()
    caregiver_username = user["username"]

    menu_choice = st.selectbox("📂 Choose Dashboard Section",
                               ["Assigned Caretaker", "Your Assigned Tasks", "Chat with Caretaker"])
    if menu_choice == "Assigned Caretaker":
        section_assigned_caretaker(db, caregiver_username)
    elif menu_choice == "Your Assigned Tasks":
        section_assigned_tasks(db, caregiver_username)
    elif menu_choice == "Chat with Caretaker":
        section_chat(db, caregiver_username)

    st.markdown("---")
    col1,_, col2 = st.columns([2,4, 1])

    with col1:
        st.markdown("<div style='width: fit-content;'>", unsafe_allow_html=True)
        if st.button("🏠 Back to Home"):
            st.switch_page("home.py")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div style='display:flex; justify-content:flex-end; width:100%'>", unsafe_allow_html=True)
        if st.button("🔓 Logout"):
            for key in ("user", "logged_in", "preferred_role"):
                if key in st.session_state:
                    del st.session_state[key]
            st.switch_page("home.py")
        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
