import streamlit as st
import pymysql
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Union, Dict


# --- CSS Styling ---
def add_custom_css() -> None:
    st.markdown(
        """
        <style>
            .stApp {
                background: #A7C7E7;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                color: #153e75;
                padding-bottom: 3rem;
            }
            h1, h2 {
                color: #2E86C1;
            }
            .card {
                background-color: white;
                border-radius: 12px;
                box-shadow: 0px 4px 12px rgba(44, 123, 229, 0.15);
                padding: 1rem 1.5rem;
                margin-bottom: 1.5rem;
            }
            div.stButton > button {
                background-color: #2E86C1;
                color: white;
                border-radius: 12px;
                padding: 8px 24px;
                font-weight: 600;
                box-shadow: 2px 6px 14px rgba(44,123,229,0.4);
                transition: background-color 0.3s ease, box-shadow 0.3s ease;
            }
            div.stButton > button:hover {
                background-color: #1B4F72;
                box-shadow: 0 6px 24px rgba(27,79,114,0.65);
                cursor: pointer;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


# --- Data Model ---
@dataclass
class PaymentRecord:
    caretaker: str
    caregiver: str
    caregiver_name: str
    skills: List[str]
    start_date: str
    end_date: str
    total_days: int
    daily_fee: float
    total_fee: float
    timestamp: Union[datetime, str]

    @staticmethod
    def from_dict(d: Dict) -> "PaymentRecord":
        # Normalize skills to list
        skills_field = d.get("skills", "")
        skills_list = (
            [s.strip() for s in skills_field.split(",") if s.strip()]
            if isinstance(skills_field, str) else list(skills_field)
        )
        return PaymentRecord(
            caretaker=d.get("caretaker", ""),
            caregiver=d.get("caregiver", ""),
            caregiver_name=d.get("caregiver_name", d.get("caregiver", "")),
            skills=skills_list,
            start_date=d.get("start_date", ""),
            end_date=d.get("end_date", ""),
            total_days=int(d.get("total_days", 0)),
            daily_fee=float(d.get("daily_fee", 0)),
            total_fee=float(d.get("total_fee", 0)),
            timestamp=d.get("timestamp", ""),
        )

    def formatted_timestamp(self) -> str:
        t = self.timestamp
        if isinstance(t, datetime):
            return t.strftime("%Y-%m-%d %H:%M:%S")
        return str(t)


# --- DB Connection ---
@contextmanager
def get_db_connection(
    host: str = "localhost",
    user: str = "root",
    password: str = "root",
    db: str = "senior_hygiene_caretaker",
    charset: str = "utf8mb4",
):
    conn = pymysql.connect(
        host=host,
        user=user,
        password=password,
        database=db,
        charset=charset,
        cursorclass=pymysql.cursors.DictCursor,
    )
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# --- Database Access Layer ---
class DatabaseManager:
    def __init__(self, host: str = "localhost", user: str = "root", password: str = "root", db: str = "senior_hygiene_caretaker"):
        self.host = host
        self.user = user
        self.password = password
        self.db = db

    def get_payments_for_user(self, username: str, role: str) -> List[PaymentRecord]:
        with get_db_connection(self.host, self.user, self.password, self.db) as conn:
            cur = conn.cursor()
            query = ""
            params = (username,)
            if role == "Caretaker":
                query = "SELECT * FROM caregiver_payments WHERE caretaker=%s ORDER BY timestamp DESC"
            elif role == "Caregiver":
                query = "SELECT * FROM caregiver_payments WHERE caregiver=%s ORDER BY timestamp DESC"
            else:
                return []

            cur.execute(query, params)
            rows = cur.fetchall()
            return [PaymentRecord.from_dict(r) for r in rows]


# --- UI Helpers ---
def display_payment_records(payments: List[PaymentRecord]) -> None:
    if not payments:
        st.info("No payments recorded yet.")
        return

    for payment in payments:
        label = f"👤 {payment.caregiver_name} | ₹{payment.total_fee:.2f} | {payment.start_date} to {payment.end_date}"
        with st.expander(label):
            st.markdown(f"- **Skills:** {', '.join(payment.skills)}")
            st.markdown(f"- **Total Days:** {payment.total_days}")
            st.markdown(f"- **Daily Fee:** ₹{payment.daily_fee:.2f}")
            st.markdown(f"- **Total Fee:** ₹{payment.total_fee:.2f}")
            st.markdown(f"- **Saved At:** {payment.formatted_timestamp()}")

    # Prepare table view
    headers = ["Caregiver", "Caretaker", "Skills", "Start Date", "End Date", "Total Days", "Daily Fee", "Total Fee", "Saved At"]
    table_rows = [
        [
            payment.caregiver_name,
            payment.caretaker,
            ", ".join(payment.skills),
            payment.start_date,
            payment.end_date,
            payment.total_days,
            f"₹{payment.daily_fee:.2f}",
            f"₹{payment.total_fee:.2f}",
            payment.formatted_timestamp(),
        ]
        for payment in payments
    ]
    st.subheader("All Payments (Table View)")
    st.table([headers] + table_rows)


# --- Main App ---
def main():
    add_custom_css()
    st.set_page_config(page_title="Payment Records", layout="wide")
    st.title("💸 Payment Records")

    user = st.session_state.get("user")
    if not user or not isinstance(user, dict) or user.get("role") not in {"Caretaker", "Caregiver"}:
        st.warning("🚫 Only Caretakers and Caregivers allowed here.")
        st.stop()

    db = DatabaseManager()

    payments = db.get_payments_for_user(user["username"], user["role"])
    display_payment_records(payments)

    st.markdown("---")
    if st.button("🏠 Back to Home"):
        st.switch_page("home.py")


if __name__ == "__main__":
    main()
