import json
import random
import string
from datetime import datetime
from html import escape
from pathlib import Path

import streamlit as st

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Nova Bank | Management System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "data.json"
TRANSACTIONS_DATABASE = BASE_DIR / "transactions.json"

# ============================================================
# PREMIUM DARK NAVY / ELECTRIC BLUE THEME
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
        --bg: #080f1c;
        --panel: #101b2d;
        --panel-2: #14223a;
        --line: rgba(148, 169, 201, 0.16);
        --text: #edf4ff;
        --muted: #8fa3bf;
        --blue: #3688ff;
        --cyan: #43d6e8;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 85% 0%, rgba(35, 102, 198, 0.16), transparent 28%),
            radial-gradient(circle at 10% 30%, rgba(27, 76, 145, 0.10), transparent 26%),
            var(--bg);
        color: var(--text);
    }

    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { right: 1rem; }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0e192b 0%, #0a1322 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    h1, h2, h3, h4 { color: var(--text) !important; font-family: 'Manrope', sans-serif !important; }
    p, label, span { color: inherit; }

    .brand-wrap {
        display: flex; align-items: center; gap: 12px;
        padding: 8px 4px 22px 4px;
    }
    .brand-logo {
        width: 44px; height: 44px; border-radius: 14px;
        display: flex; align-items: center; justify-content: center;
        color: white; font-size: 23px; font-weight: 800;
        background: linear-gradient(135deg, #2677f5, #39c8e8);
        box-shadow: 0 8px 26px rgba(44, 130, 255, 0.28);
    }
    .brand-name { color: #f3f7ff; font: 800 17px 'Manrope', sans-serif; letter-spacing: 1.5px; }
    .brand-tag { color: #7188a8; font-size: 10px; letter-spacing: 2px; margin-top: 2px; }

    .page-eyebrow {
        color: #56a5ff; font-size: 11px; font-weight: 700;
        letter-spacing: 2px; text-transform: uppercase; margin-bottom: 7px;
    }
    .page-title {
        color: #f2f7ff; font: 800 30px 'Manrope', sans-serif;
        letter-spacing: -0.8px; margin: 0;
    }
    .page-subtitle { color: #8fa3bf; font-size: 14px; margin-top: 7px; }
    .page-heading { margin-bottom: 24px; }

    .hero {
        position: relative; overflow: hidden;
        border: 1px solid rgba(106, 158, 235, 0.25);
        border-radius: 22px; padding: 28px 30px;
        background: linear-gradient(110deg, #142b4c 0%, #10223c 55%, #132c4e 100%);
        box-shadow: 0 16px 45px rgba(0, 0, 0, 0.18);
        margin-bottom: 22px;
    }
    .hero:after {
        content: ''; position: absolute; width: 260px; height: 260px;
        border: 1px solid rgba(106, 183, 255, 0.16); border-radius: 50%;
        right: -65px; top: -130px; box-shadow: 0 0 0 28px rgba(106,183,255,0.035), 0 0 0 58px rgba(106,183,255,0.025);
    }
    .hero-kicker { color: #83b9ff; font-size: 11px; font-weight: 700; letter-spacing: 2px; }
    .hero-title { color: white; font: 800 27px 'Manrope', sans-serif; margin-top: 9px; }
    .hero-copy { color: #b6c9e4; font-size: 13px; margin-top: 7px; max-width: 560px; }
    .hero-chip {
        display: inline-block; margin-top: 18px; padding: 7px 12px;
        border-radius: 30px; color: #bcecff; font-size: 11px; font-weight: 700;
        background: rgba(67, 214, 232, 0.10); border: 1px solid rgba(67,214,232,0.22);
    }

    .stat-card {
        min-height: 126px; padding: 19px 20px; border-radius: 17px;
        background: linear-gradient(145deg, #142239, #101a2b);
        border: 1px solid var(--line); box-shadow: 0 8px 25px rgba(0,0,0,0.10);
    }
    .stat-top { display: flex; justify-content: space-between; align-items: center; }
    .stat-label { color: #8fa3bf; font-size: 12px; font-weight: 600; }
    .stat-icon {
        display: flex; align-items: center; justify-content: center;
        width: 34px; height: 34px; border-radius: 11px;
        color: #75b7ff; background: rgba(54,136,255,0.13); font-size: 16px;
    }
    .stat-value { color: #f3f7ff; font: 800 25px 'Manrope', sans-serif; margin-top: 12px; }
    .stat-note { color: #6f86a6; font-size: 11px; margin-top: 3px; }

    .content-card {
        background: linear-gradient(145deg, #121f33, #0f1929);
        border: 1px solid var(--line); border-radius: 17px;
        padding: 20px 22px; margin-bottom: 16px;
    }
    .content-card-title { color: #eaf2ff; font: 700 15px 'Manrope', sans-serif; margin-bottom: 4px; }
    .content-card-sub { color: #8298b6; font-size: 12px; margin-bottom: 16px; }
    .account-name { color: #edf4ff; font: 700 15px 'Manrope', sans-serif; }
    .account-meta { color: #8298b6; font-size: 12px; margin-top: 4px; }
    .balance-text { color: #72bdff; font: 800 18px 'Manrope', sans-serif; }
    .soft-divider { border: 0; border-top: 1px solid var(--line); margin: 16px 0; }

    div[data-testid="stMetric"] {
        background: #142239; border: 1px solid var(--line);
        padding: 16px 18px; border-radius: 15px;
    }
    div[data-testid="stMetricLabel"] { color: #8fa3bf !important; }
    div[data-testid="stMetricValue"] { color: #f1f6ff !important; }

    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {
        background: #0d192a !important; color: #edf4ff !important;
        border: 1px solid #2a3c56 !important; border-radius: 10px !important;
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stNumberInput"] input:focus {
        border-color: #3688ff !important;
        box-shadow: 0 0 0 1px #3688ff !important;
    }
    [data-testid="stForm"] {
        background: #111e31; border: 1px solid var(--line);
        border-radius: 17px; padding: 22px;
    }
    div.stButton > button, div[data-testid="stFormSubmitButton"] button {
        border: 0 !important; border-radius: 10px !important;
        background: linear-gradient(100deg, #2878f2, #319eea) !important;
        color: white !important; font-weight: 700 !important;
        min-height: 43px; box-shadow: 0 7px 18px rgba(39, 120, 242, 0.20);
    }
    div.stButton > button:hover, div[data-testid="stFormSubmitButton"] button:hover {
        border: 0 !important; filter: brightness(1.12);
    }
    [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
    [data-testid="stAlert"] { border-radius: 12px; }

    .sidebar-foot {
        border-top: 1px solid var(--line); margin-top: 28px; padding-top: 16px;
        color: #657d9d; font-size: 10px; letter-spacing: 1.4px;
    }
    .tiny-status { color: #74d6b0; font-size: 11px; font-weight: 700; letter-spacing: 1px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# JSON STORAGE
# Keeps the original data.json account-list structure.
# ============================================================
def load_json(path: Path):
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            st.error(f"{path.name} must contain a JSON list. The file has not been changed.")
            st.stop()
        return data
    except json.JSONDecodeError:
        st.error(f"{path.name} contains invalid JSON. Please make a backup and repair the file before continuing.")
        st.stop()
    except OSError as error:
        st.error(f"Could not read {path.name}: {error}")
        st.stop()


def save_json(path: Path, data):
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    try:
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        temporary_path.replace(path)
        return True
    except OSError as error:
        st.error(f"Could not save {path.name}: {error}")
        return False


if "accounts" not in st.session_state:
    st.session_state.accounts = load_json(DATABASE)
if "transactions" not in st.session_state:
    st.session_state.transactions = load_json(TRANSACTIONS_DATABASE)

# ============================================================
# HELPERS
# ============================================================
def money(value):
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return "₹0.00"


def account_balance(user):
    try:
        return float(user.get("balance", 0))
    except (TypeError, ValueError):
        return 0.0


def generate_account_number():
    while True:
        account_number = "".join(random.choices(string.digits, k=11))
        if not any(str(user.get("account", "")) == account_number for user in st.session_state.accounts):
            return account_number


def find_account(account_number, pin):
    account_number = account_number.strip()
    pin = str(pin).strip()
    for user in st.session_state.accounts:
        if str(user.get("account", "")) == account_number and str(user.get("pin", "")) == pin:
            return user
    return None


def add_transaction(transaction_type, user, amount):
    st.session_state.transactions.append(
        {
            "date": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "type": transaction_type,
            "account": str(user.get("account", ""))[-4:],
            "amount": round(float(amount), 2),
            "balance": round(account_balance(user), 2),
        }
    )
    save_json(TRANSACTIONS_DATABASE, st.session_state.transactions)


def save_accounts():
    return save_json(DATABASE, st.session_state.accounts)


def page_header(eyebrow, title, subtitle):
    st.markdown(
        f"""
        <div class="page-heading">
            <div class="page-eyebrow">{escape(eyebrow)}</div>
            <div class="page-title">{escape(title)}</div>
            <div class="page-subtitle">{escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def stat_card(label, value, icon, note):
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-top">
                <div class="stat-label">{escape(label)}</div>
                <div class="stat-icon">{escape(icon)}</div>
            </div>
            <div class="stat-value">{escape(str(value))}</div>
            <div class="stat-note">{escape(note)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def transaction_rows(items):
    rows = []
    for item in reversed(items):
        rows.append(
            {
                "Date & Time": item.get("date", "—"),
                "Type": item.get("type", "—"),
                "Account": f"•••• {item.get('account', '----')}",
                "Amount": money(item.get("amount", 0)),
                "Balance After": money(item.get("balance", 0)),
            }
        )
    return rows


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================
NAV_ITEMS = {
    "Dashboard": "⌂   Dashboard",
    "Create Account": "＋   Create Account",
    "Deposit": "↗   Deposit Money",
    "Withdraw": "↙   Withdraw Money",
    "Account Details": "◉   Account Details",
    "All Accounts": "▤   All Accounts",
    "Update Account": "✎   Update Account",
    "Delete Account": "⌫   Delete Account",
    "Transactions": "⇄   Transactions",
}

with st.sidebar:
    st.markdown(
        """
        <div class="brand-wrap">
            <div class="brand-logo">N</div>
            <div>
                <div class="brand-name">NOVA BANK</div>
                <div class="brand-tag">BANKING MANAGEMENT</div>
            </div>
        </div>
        <div class="tiny-status">● SYSTEM ONLINE</div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    selected_page = st.radio(
        "MAIN MENU",
        list(NAV_ITEMS.keys()),
        format_func=lambda item: NAV_ITEMS[item],
        label_visibility="visible",
    )
    st.markdown(
        """
        <div class="sidebar-foot">
            LOCAL DEMO VERSION<br>
            PYTHON · STREAMLIT · JSON
        </div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================
# DASHBOARD
# ============================================================
if selected_page == "Dashboard":
    page_header("OVERVIEW / 01", "Your banking overview", "A clear view of accounts, balances and recent activity.")

    accounts = st.session_state.accounts
    transactions = st.session_state.transactions
    total_balance = sum(account_balance(user) for user in accounts)
    total_deposits = sum(float(t.get("amount", 0)) for t in transactions if t.get("type") == "Deposit")
    total_withdrawals = sum(float(t.get("amount", 0)) for t in transactions if t.get("type") == "Withdrawal")

    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">NOVA BANK · PERSONAL FINANCE</div>
            <div class="hero-title">Banking, made beautifully simple.</div>
            <div class="hero-copy">Manage customer accounts, track balances and review transactions from one clean workspace.</div>
            <div class="hero-chip">✦ &nbsp; YOUR LOCAL BANKING COMMAND CENTER</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        stat_card("TOTAL ACCOUNTS", f"{len(accounts):,}", "♙", "Registered customers")
    with c2:
        stat_card("TOTAL BALANCE", money(total_balance), "₹", "Combined account balance")
    with c3:
        stat_card("TOTAL DEPOSITS", money(total_deposits), "↗", "Recorded deposits")
    with c4:
        stat_card("TOTAL WITHDRAWALS", money(total_withdrawals), "↙", "Recorded withdrawals")

    st.write("")
    left, right = st.columns([1.15, 0.85], gap="large")

    with left:
        st.markdown('<div class="content-card-title">Recent transactions</div>', unsafe_allow_html=True)
        st.markdown('<div class="content-card-sub">The latest activity recorded in this system.</div>', unsafe_allow_html=True)
        recent = transaction_rows(transactions[-8:])
        if recent:
            st.dataframe(recent, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions yet. Deposit or withdraw money to see activity here.")

    with right:
        st.markdown('<div class="content-card-title">Account balances</div>', unsafe_allow_html=True)
        st.markdown('<div class="content-card-sub">Current balance by account.</div>', unsafe_allow_html=True)
        if accounts:
            chart_data = {
                "Account": [f"••{str(user.get('account', ''))[-4:]}" for user in accounts[:10]],
                "Balance": [account_balance(user) for user in accounts[:10]],
            }
            st.bar_chart(chart_data, x="Account", y="Balance", height=260)
        else:
            st.info("Create your first account to see the balance chart.")

    st.write("")
    st.markdown('<div class="content-card-title">Recently added accounts</div>', unsafe_allow_html=True)
    if accounts:
        recent_accounts = accounts[-5:][::-1]
        for user in recent_accounts:
            name = escape(str(user.get("name", "Unnamed customer")))
            account_no = escape(str(user.get("account", "—")))
            email = escape(str(user.get("email", "—")))
            st.markdown(
                f"""
                <div class="content-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;">
                        <div>
                            <div class="account-name">{name}</div>
                            <div class="account-meta">Account {account_no} &nbsp; · &nbsp; {email}</div>
                        </div>
                        <div class="balance-text">{money(account_balance(user))}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No accounts have been created yet.")

# ============================================================
# CREATE ACCOUNT
# ============================================================
elif selected_page == "Create Account":
    page_header("CUSTOMER / 02", "Create a new account", "Add a customer and generate a unique 11-digit account number.")

    with st.form("create_account_form", clear_on_submit=True):
        st.markdown("**PERSONAL INFORMATION**")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full name", placeholder="Enter customer's full name")
            email = st.text_input("Email address", placeholder="name@example.com")
        with col2:
            age = st.number_input("Age", min_value=1, max_value=120, value=18, step=1)
            contact = st.text_input("Contact number", placeholder="Enter contact number")

        st.markdown("**ACCOUNT SECURITY**")
        pin = st.text_input("Create 4-digit PIN", type="password", max_chars=4, placeholder="••••")
        submitted = st.form_submit_button("＋  Create account", use_container_width=True)

        if submitted:
            if not name.strip() or not email.strip() or not contact.strip():
                st.error("Please fill in the name, email and contact number.")
            elif age < 18:
                st.error("The customer must be at least 18 years old for this project.")
            elif "@" not in email or "." not in email.split("@")[-1]:
                st.error("Please enter a valid email address.")
            elif not pin.isdigit() or len(pin) != 4:
                st.error("PIN must contain exactly 4 digits.")
            else:
                new_account = {
                    "name": name.strip(),
                    "age": int(age),
                    "email": email.strip(),
                    "contact": contact.strip(),
                    "pin": pin,
                    "account": generate_account_number(),
                    "balance": 0,
                }
                st.session_state.accounts.append(new_account)
                if save_accounts():
                    st.success("Account created successfully.")
                    st.markdown("**Your new account number**")
                    st.code(new_account["account"], language=None)
                    st.caption("Save this account number. It is needed to access the account.")

# ============================================================
# DEPOSIT / WITHDRAW
# ============================================================
elif selected_page in ("Deposit", "Withdraw"):
    is_deposit = selected_page == "Deposit"
    action = "Deposit" if is_deposit else "Withdrawal"
    page_header(
        "MONEY MOVEMENT / 03" if is_deposit else "MONEY MOVEMENT / 04",
        "Deposit money" if is_deposit else "Withdraw money",
        "Add funds to a customer account securely." if is_deposit else "Withdraw funds from a customer account.",
    )

    if is_deposit:
        st.markdown(
            '<div class="hero"><div class="hero-kicker">CREDIT TRANSACTION</div><div class="hero-title">Make a deposit</div><div class="hero-copy">Enter the account credentials and amount to add money to the account.</div></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="hero"><div class="hero-kicker">DEBIT TRANSACTION</div><div class="hero-title">Make a withdrawal</div><div class="hero-copy">Check the available balance before confirming the withdrawal.</div></div>',
            unsafe_allow_html=True,
        )

    with st.form("money_transaction_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_number = st.text_input("Account number", placeholder="11-digit account number")
        with col2:
            pin_value = st.text_input("4-digit PIN", type="password", max_chars=4, placeholder="••••")
        amount = st.number_input("Amount (₹)", min_value=0.0, value=0.0, step=100.0, format="%.2f")
        submitted = st.form_submit_button(f"Confirm {action.lower()}", use_container_width=True)

        if submitted:
            user = find_account(account_number, pin_value)
            if user is None:
                st.error("Account number or PIN is incorrect.")
            elif amount <= 0:
                st.error("Enter an amount greater than ₹0.")
            elif is_deposit and amount > 100000:
                st.error("The maximum deposit per transaction in this project is ₹1,00,000.")
            elif not is_deposit and amount > account_balance(user):
                st.error("Insufficient balance. The account does not have enough funds.")
            else:
                old_balance = account_balance(user)
                user["balance"] = round(old_balance + amount if is_deposit else old_balance - amount, 2)
                if save_accounts():
                    add_transaction(action, user, amount)
                    st.success(f"{action} completed successfully.")
                    st.metric("Updated account balance", money(user["balance"]))

# ============================================================
# ACCOUNT DETAILS
# ============================================================
elif selected_page == "Account Details":
    page_header("CUSTOMER / 05", "Account details", "View a customer's profile and current account balance.")

    with st.form("account_details_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_number = st.text_input("Account number", placeholder="Enter account number")
        with col2:
            pin_value = st.text_input("PIN", type="password", max_chars=4, placeholder="Enter 4-digit PIN")
        submitted = st.form_submit_button("View account details", use_container_width=True)

    if submitted:
        user = find_account(account_number, pin_value)
        if user is None:
            st.error("Account number or PIN is incorrect.")
        else:
            st.success("Account verified.")
            st.markdown(
                f"""
                <div class="hero">
                    <div class="hero-kicker">VERIFIED CUSTOMER</div>
                    <div class="hero-title">{escape(str(user.get('name', 'Customer')))}</div>
                    <div class="hero-copy">Account number: {escape(str(user.get('account', '—')))}</div>
                    <div class="hero-chip">AVAILABLE BALANCE &nbsp; · &nbsp; {money(account_balance(user))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            col1, col2, col3 = st.columns(3)
            col1.metric("Age", str(user.get("age", "—")))
            col2.metric("Email", str(user.get("email", "—")))
            col3.metric("Contact", str(user.get("contact", "—")))
            st.caption("For security, the account PIN is never displayed.")

# ============================================================
# ALL ACCOUNTS
# ============================================================
elif selected_page == "All Accounts":
    page_header("CUSTOMERS / 06", "All accounts", "Browse customer accounts. PIN values are never shown.")

    accounts = st.session_state.accounts
    search = st.text_input("Search by name or account number", placeholder="Type a name or account number...")
    filtered = [
        user for user in accounts
        if search.strip().lower() in str(user.get("name", "")).lower()
        or search.strip() in str(user.get("account", ""))
    ]
    st.caption(f"Showing {len(filtered)} of {len(accounts)} accounts")

    rows = [
        {
            "Customer": user.get("name", "—"),
            "Account number": user.get("account", "—"),
            "Email": user.get("email", "—"),
            "Contact": user.get("contact", "—"),
            "Balance": money(account_balance(user)),
        }
        for user in filtered
    ]
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("No matching accounts found.")

# ============================================================
# UPDATE ACCOUNT
# ============================================================
elif selected_page == "Update Account":
    page_header("CUSTOMER / 07", "Update account", "Change the customer's name, email address or PIN.")

    with st.form("update_account_form"):
        st.markdown("**VERIFY ACCOUNT**")
        col1, col2 = st.columns(2)
        with col1:
            account_number = st.text_input("Account number", placeholder="Enter account number")
        with col2:
            current_pin = st.text_input("Current PIN", type="password", max_chars=4, placeholder="Current 4-digit PIN")

        st.markdown("**NEW DETAILS**")
        new_name = st.text_input("New name", placeholder="Leave blank to keep current name")
        new_email = st.text_input("New email", placeholder="Leave blank to keep current email")
        new_pin = st.text_input("New 4-digit PIN", type="password", max_chars=4, placeholder="Leave blank to keep current PIN")
        submitted = st.form_submit_button("Save changes", use_container_width=True)

        if submitted:
            user = find_account(account_number, current_pin)
            if user is None:
                st.error("Account number or current PIN is incorrect.")
            elif new_pin and (not new_pin.isdigit() or len(new_pin) != 4):
                st.error("The new PIN must contain exactly 4 digits.")
            elif new_email and ("@" not in new_email or "." not in new_email.split("@")[-1]):
                st.error("Please enter a valid email address.")
            else:
                if new_name.strip():
                    user["name"] = new_name.strip()
                if new_email.strip():
                    user["email"] = new_email.strip()
                if new_pin:
                    user["pin"] = new_pin
                if save_accounts():
                    st.success("Account details updated successfully.")

# ============================================================
# DELETE ACCOUNT
# ============================================================
elif selected_page == "Delete Account":
    page_header("CUSTOMER / 08", "Close an account", "Permanently remove a customer account from this local demo.")
    st.warning("This action cannot be undone. Make sure you have a backup of data.json before deleting an account.")

    with st.form("delete_account_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_number = st.text_input("Account number", placeholder="Enter account number")
        with col2:
            pin_value = st.text_input("PIN", type="password", max_chars=4, placeholder="Enter 4-digit PIN")
        confirm = st.checkbox("I understand this account will be permanently deleted.")
        submitted = st.form_submit_button("Delete account", use_container_width=True)

        if submitted:
            user = find_account(account_number, pin_value)
            if user is None:
                st.error("Account number or PIN is incorrect.")
            elif not confirm:
                st.error("Please confirm that you want to delete this account.")
            else:
                st.session_state.accounts.remove(user)
                if save_accounts():
                    st.success("Account deleted successfully.")

# ============================================================
# TRANSACTION HISTORY
# ============================================================
elif selected_page == "Transactions":
    page_header("ACTIVITY / 09", "Transaction history", "Review deposits and withdrawals recorded by this application.")

    transactions = st.session_state.transactions
    total = len(transactions)
    deposits = sum(float(t.get("amount", 0)) for t in transactions if t.get("type") == "Deposit")
    withdrawals = sum(float(t.get("amount", 0)) for t in transactions if t.get("type") == "Withdrawal")

    c1, c2, c3 = st.columns(3)
    with c1:
        stat_card("TOTAL TRANSACTIONS", f"{total:,}", "⇄", "All recorded activity")
    with c2:
        stat_card("DEPOSIT VOLUME", money(deposits), "↗", "Total money deposited")
    with c3:
        stat_card("WITHDRAWAL VOLUME", money(withdrawals), "↙", "Total money withdrawn")

    st.write("")
    rows = transaction_rows(transactions)
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("No transaction history is available yet.")

# ============================================================
# FOOTER
# ============================================================
st.markdown(
    """
    <div style="text-align:center;color:#526985;font-size:11px;margin-top:42px;padding-top:18px;border-top:1px solid rgba(148,169,201,0.12);">
        NOVA BANK · STUDENT PROJECT · LOCAL JSON STORAGE
    </div>
    """,
    unsafe_allow_html=True,
)
