import streamlit as st
import pymysql
from contextlib import contextmanager
import datetime
from utils.database import db


# Custom CSS Styling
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

# Helper Functions
def show_current_task_status(tasks, cg_username):
    st.markdown("### 📋 Current Task Status")
    cg_tasks = [task for task in tasks if task["caregiver"] == cg_username]
    if not cg_tasks:
        st.info("No tasks yet.")
    else:
        for task in cg_tasks:
            reason_text = f"**💬 Reason:** {task['reason']}" if task["status"] == "Missed" else ""
            st.markdown(
                f"**🧾 Task:** {task['task']}  \n**⏲ Time:** {task['time']}  \n**📌 Status:** `{task['status']}`  \n{reason_text}"
            )

# Section Functions
def section_assign_caregiver(db, caretaker_username):
    st.subheader("📌 Assign a Caregiver")
    caregivers = db.get_caregivers()
    location_filter = st.selectbox(
        "📍 Filter by Location", ["Any"] + sorted({c.get("location", "") for c in caregivers if c.get("location")})
    )

    st.markdown("""
<style>
/* Target the main Multiselect box */
div[data-baseweb="select"] > div {
    background-color: #1A2A6C !important;  /* Dark blue background */
    border: 1px solid white !important;    /* White border */
    border-radius: 8px;
}

/* Placeholder text color */
div[data-baseweb="select"] input {
    color: white !important;               /* White placeholder text */
}

/* Selected options text color */
div[data-baseweb="select"] span {
    color: white !important;
}

/* Dropdown items */
ul[role="listbox"] li {
    background-color: #1A2A6C !important;
    color: white !important;
}
ul[role="listbox"] li:hover {
    background-color: #284a8a !important;
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

    all_skills = sorted({skill.strip() for cg in caregivers for skill in (cg.get("skills") or "").split(",") if skill})
    required_skills = st.multiselect("🛠 Required Skills", all_skills)

    matched = []
    for cg in caregivers:
        cg_skills = [s.strip() for s in (cg.get("skills") or "").split(",")]
        if all(skill in cg_skills for skill in required_skills) and (
            location_filter == "Any" or cg.get("location") == location_filter
        ):
            matched.append(cg)

    if not matched:
        st.info("No caregiver matches the selected filters.")
    else:
        for cg in matched:
            cg_location = cg.get("location", "N/A")
            cg_contact = cg.get("contact", "N/A")
            cg_skills = [s.strip() for s in (cg.get("skills") or "").split(",")]
            with st.expander(f"👤 {cg['username']} ({', '.join(cg_skills)})"):
                st.markdown(f"- 📍 Location: **{cg_location}**")
                st.markdown(f"- 📞 Contact: **{cg_contact}**")
                st.markdown(f"- 🔧 Skills: {', '.join(cg_skills)}")

                with st.form(key=f"assign_form_{cg['username']}"):
                    duration = st.selectbox("🕒 Duration", ["15 Days", "1 Month", "3 Months"])
                    joining_date = st.date_input("📅 Joining Date", value=datetime.date.today())
                    submitted = st.form_submit_button(f"✅ Assign {cg['username']}")
                    if submitted:
                        duration_days_map = {"15 Days": 15, "1 Month": 30, "3 Months": 90}
                        ending_date = joining_date + datetime.timedelta(days=duration_days_map.get(duration, 0))
                        db.add_allocation(caretaker_username, cg["username"], duration, "Active", joining_date, ending_date)
                        st.success(f"✅ Assigned {cg['username']} successfully!")
                        st.rerun()

def section_manage_caregivers(db, caretaker_username):
    st.subheader("📝 Manage Caregivers")
    allocations = db.get_allocations_for_caretaker(caretaker_username)
    if not allocations:
        st.info("No caregivers assigned yet.")
    else:
        for allocation_index, allocation in enumerate(allocations):
            cg_data = db.get_user_by_username(allocation["caregiver"])
            if not cg_data:
                continue
            cg_username = cg_data.get("username", "")
            cg_name = cg_data.get("name", "")
            cg_contact = cg_data.get("contact", "")
            cg_skills = [skill.strip() for skill in (allocation.get("skills") or cg_data.get("skills", "")).split(",")]

            with st.expander(f"👤 {cg_username} - {cg_name}"):
                st.markdown(f"- 📞 Contact: **{cg_contact}**")
                st.markdown(f"- 🔧 Skills: {', '.join(cg_skills)}")

                with st.form(key=f"assign_task_form_{cg_username}_{allocation_index}"):
                    if cg_skills:
                        selected_skill = st.selectbox("Task: Select Skill", cg_skills)
                    else:
                        st.info("No skills available for this caregiver.")
                        selected_skill = None
                    task_time = st.time_input("Schedule Time")
                    task_submitted = st.form_submit_button("Assign")
                    if task_submitted and selected_skill:
                        db.add_task(caretaker_username, cg_username, selected_skill, selected_skill, task_time.strftime("%I:%M %p"))
                        st.success("✅ Task assigned successfully.")
                        st.rerun()

                tasks = db.get_tasks_for_caretaker(caretaker_username)
                show_current_task_status(tasks, cg_username)

def section_chat(db, caretaker_username):
    st.subheader("💬 Chat with Caregivers")
    allocations = db.get_allocations_for_caretaker(caretaker_username)
    caregiver_usernames = sorted(set(allocation["caregiver"] for allocation in allocations))
    chat_with = st.selectbox("Select Caregiver", ["-- Select --"] + caregiver_usernames)
    if chat_with != "-- Select --":
        msgs = db.get_chat_messages(caretaker_username, chat_with)
        for message in msgs:
            if message["from_user"] == caretaker_username:
                st.markdown(f"**You:** {message['message']}")
            else:
                st.markdown(f"**{message['from_user']}:** {message['message']}")
        new_msg = st.text_input("Write a message", key="chat_message")
        if st.button("Send message") and new_msg.strip():
            db.add_chat_message(caretaker_username, chat_with, new_msg.strip())
            st.rerun()
    else:
        st.info("Please select a caregiver to start chatting.")

def section_payment_calculator(db, caretaker_username):
    st.subheader("💰 Caregiver Payment Calculator")
    assigned = db.get_allocations_for_caretaker(caretaker_username)
    if not assigned:
        st.info("No caregivers assigned to you yet.")
        return
    caregivers = db.get_caregivers()
    cg_usernames = [allocation["caregiver"] for allocation in assigned]
    cg_map = {caregiver.get("name", caregiver["username"]): caregiver["username"] for caregiver in caregivers if caregiver["username"] in cg_usernames}
    selected_name = st.selectbox("Select Caregiver", list(cg_map.keys()))
    selected_cg = cg_map[selected_name]
    join_date = next(a["joining_date"] for a in assigned if a["caregiver"] == selected_cg)
    try:
        start_date = datetime.date.fromisoformat(str(join_date))
    except Exception:
        start_date = datetime.date.today()

    st.markdown(f"📅 **Joining Date:** {start_date}")
    end_date = st.date_input("End Date", value=start_date + datetime.timedelta(days=1))
    if end_date < start_date:
        st.error("End Date cannot be earlier than Joining Date.")
        return
    total_days = max((end_date - start_date).days, 1)
    skill_fees = {
        "Bathing": 100, "Feeding": 80, "Cleaning": 90, "Toilet Cleaning": 110,
        "Hair Cutting": 120, "Medication Reminders": 95, "Dressing Support": 85, "Mobility Assistance": 130,
    }
    selected_skills = st.multiselect("Select Skills", options=list(skill_fees.keys()))
    per_day_fee = sum(skill_fees[s] for s in selected_skills)
    total_fee = per_day_fee * total_days
    if selected_skills:
        st.subheader("Fee Breakdown")
        for s in selected_skills:
            st.markdown(f"- **{s}**: ₹{skill_fees[s]}")
        st.markdown(f"Total Duration: {total_days} days  \nTotal Fee: ₹{total_fee:.2f}")
    else:
        st.info("Select at least one skill to see the fee details.")
    if st.button("Save Payment Record"):
        db.add_payment(
            caretaker_username, selected_cg, selected_name, ", ".join(selected_skills),
            start_date, end_date, total_days, per_day_fee, total_fee
        )
        st.success("Payment record saved successfully!")

# Main
def main():
    st.set_page_config(page_title="Caretaker Dashboard", layout="wide")
    add_custom_css()

    user = st.session_state.get("user")
    if not user or user.get("role") != "Caretaker":
        st.warning("🚫 Only Caretakers allowed here.")
        st.stop()

    caretaker_username = user["username"]
    menu_choice = st.selectbox(
        "📂 Choose Dashboard Section",
        ["Assign Caregiver", "Manage Caregivers", "Chat", "Payment Calculator"]
    )

    if menu_choice == "Assign Caregiver":
        section_assign_caregiver(db, caretaker_username)
    elif menu_choice == "Manage Caregivers":
        section_manage_caregivers(db, caretaker_username)
    elif menu_choice == "Chat":
        section_chat(db, caretaker_username)
    elif menu_choice == "Payment Calculator":
        section_payment_calculator(db, caretaker_username)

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
