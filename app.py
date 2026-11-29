import csv
import hmac
import io
import json
import os
import random
import string
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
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
SESSION_TIMEOUT_MINUTES = 30

# [NEW FEATURE 6] Demo authentication configuration.
# Prefer Streamlit secrets or environment variables in real use.
# Example .streamlit/secrets.toml:
# [admin]
# username = "your-admin-name"
# password = "use-a-long-unique-password"
def configured_secret(key, env_key, default):
    try:
        value = st.secrets.get("admin", {}).get(key)
        if value:
            return str(value)
    except Exception:
        pass
    return os.environ.get(env_key, default)


ADMIN_USERNAME = configured_secret("username", "BANK_ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = configured_secret("password", "BANK_ADMIN_PASSWORD", "ChangeMe123!")

# ============================================================
# [NEW FEATURE 8] THEME STATE + PREMIUM BLUE BANKING THEME
# ============================================================
if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

DARK_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --bg:#080f1c; --panel:#101b2d; --panel2:#14223a; --line:rgba(148,169,201,.16); --text:#edf4ff; --muted:#8fa3bf; --blue:#3688ff; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
[data-testid="stAppViewContainer"] { background:radial-gradient(circle at 85% 0%,rgba(35,102,198,.16),transparent 28%),radial-gradient(circle at 10% 30%,rgba(27,76,145,.10),transparent 26%),var(--bg); color:var(--text); }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#0e192b 0%,#0a1322 100%); border-right:1px solid var(--line); }
[data-testid="stSidebar"]>div:first-child { padding-top:1.2rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:var(--muted); }
.block-container { padding-top:2rem; padding-bottom:3rem; max-width:1500px; }
h1,h2,h3,h4 { color:var(--text)!important; font-family:'Manrope',sans-serif!important; }
.brand-wrap { display:flex;align-items:center;gap:12px;padding:8px 4px 22px; }
.brand-logo { width:44px;height:44px;border-radius:14px;display:flex;align-items:center;justify-content:center;color:white;font-size:23px;font-weight:800;background:linear-gradient(135deg,#2677f5,#39c8e8);box-shadow:0 8px 26px rgba(44,130,255,.28); }
.brand-name { color:#f3f7ff;font:800 17px 'Manrope',sans-serif;letter-spacing:1.5px; }
.brand-tag { color:#7188a8;font-size:10px;letter-spacing:2px;margin-top:2px; }
.page-eyebrow { color:#56a5ff;font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;margin-bottom:7px; }
.page-title { color:#f2f7ff;font:800 30px 'Manrope',sans-serif;letter-spacing:-.8px;margin:0; }
.page-subtitle { color:#8fa3bf;font-size:14px;margin-top:7px; }
.page-heading { margin-bottom:24px; }
.hero { position:relative;overflow:hidden;border:1px solid rgba(106,158,235,.25);border-radius:22px;padding:28px 30px;background:linear-gradient(110deg,#142b4c 0%,#10223c 55%,#132c4e 100%);box-shadow:0 16px 45px rgba(0,0,0,.18);margin-bottom:22px; }
.hero:after { content:'';position:absolute;width:260px;height:260px;border:1px solid rgba(106,183,255,.16);border-radius:50%;right:-65px;top:-130px;box-shadow:0 0 0 28px rgba(106,183,255,.035),0 0 0 58px rgba(106,183,255,.025); }
.hero-kicker { color:#83b9ff;font-size:11px;font-weight:700;letter-spacing:2px; }
.hero-title { color:white;font:800 27px 'Manrope',sans-serif;margin-top:9px; }
.hero-copy { color:#b6c9e4;font-size:13px;margin-top:7px;max-width:650px; }
.hero-chip { display:inline-block;margin-top:18px;padding:7px 12px;border-radius:30px;color:#bcecff;font-size:11px;font-weight:700;background:rgba(67,214,232,.10);border:1px solid rgba(67,214,232,.22); }
.stat-card { min-height:126px;padding:19px 20px;border-radius:17px;background:linear-gradient(145deg,#142239,#101a2b);border:1px solid var(--line);box-shadow:0 8px 25px rgba(0,0,0,.10); }
.stat-top { display:flex;justify-content:space-between;align-items:center; }
.stat-label { color:#8fa3bf;font-size:12px;font-weight:600; }
.stat-icon { display:flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:11px;color:#75b7ff;background:rgba(54,136,255,.13);font-size:16px; }
.stat-value { color:#f3f7ff;font:800 25px 'Manrope',sans-serif;margin-top:12px;overflow-wrap:anywhere; }
.stat-note { color:#6f86a6;font-size:11px;margin-top:3px; }
.content-card { background:linear-gradient(145deg,#121f33,#0f1929);border:1px solid var(--line);border-radius:17px;padding:20px 22px;margin-bottom:16px; }
.content-card-title { color:#eaf2ff;font:700 15px 'Manrope',sans-serif;margin-bottom:4px; }
.content-card-sub { color:#8298b6;font-size:12px;margin-bottom:16px; }
.account-name { color:#edf4ff;font:700 15px 'Manrope',sans-serif; }
.account-meta { color:#8298b6;font-size:12px;margin-top:4px; }
.balance-text { color:#72bdff;font:800 18px 'Manrope',sans-serif; }
.soft-divider { border:0;border-top:1px solid var(--line);margin:16px 0; }
div[data-testid="stMetric"] { background:#142239;border:1px solid var(--line);padding:16px 18px;border-radius:15px; }
div[data-testid="stMetricLabel"] { color:#8fa3bf!important; }
div[data-testid="stMetricValue"] { color:#f1f6ff!important; }
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stDateInput"] input,[data-testid="stSelectbox"]>div>div { background:#0d192a!important;color:#edf4ff!important;border:1px solid #2a3c56!important;border-radius:10px!important; }
[data-testid="stTextInput"] input:focus,[data-testid="stNumberInput"] input:focus { border-color:#3688ff!important;box-shadow:0 0 0 1px #3688ff!important; }
[data-testid="stForm"] { background:#111e31;border:1px solid var(--line);border-radius:17px;padding:22px; }
div.stButton>button,div[data-testid="stFormSubmitButton"] button,div[data-testid="stDownloadButton"] button { border:0!important;border-radius:10px!important;background:linear-gradient(100deg,#2878f2,#319eea)!important;color:white!important;font-weight:700!important;min-height:43px;box-shadow:0 7px 18px rgba(39,120,242,.20); }
div.stButton>button:hover,div[data-testid="stFormSubmitButton"] button:hover,div[data-testid="stDownloadButton"] button:hover { filter:brightness(1.12); }
[data-testid="stDataFrame"] { border:1px solid var(--line);border-radius:12px;overflow:hidden; }
[data-testid="stAlert"] { border-radius:12px; }
.sidebar-foot { border-top:1px solid var(--line);margin-top:28px;padding-top:16px;color:#657d9d;font-size:10px;letter-spacing:1.4px; }
.tiny-status { color:#74d6b0;font-size:11px;font-weight:700;letter-spacing:1px; }
.login-card { max-width:520px;margin:7vh auto 0;padding:30px;border:1px solid rgba(106,158,235,.25);border-radius:22px;background:linear-gradient(145deg,#142239,#0f1929); }
 .small-muted { color:#8298b6;font-size:12px; }
/* [NEW FEATURE 7] Responsive spacing for narrow screens and tablets. */
@media (max-width: 900px) {
  .block-container { padding-left:1rem!important;padding-right:1rem!important; }
  .page-title { font-size:25px!important; }
  .hero { padding:21px!important; }
  .stat-card { min-height:112px;padding:15px!important; }
  .stat-value { font-size:21px!important; }
}
</style>
"""

LIGHT_CSS = r"""
<style>
[data-testid="stAppViewContainer"] { background:#f3f6fb!important;color:#17243a!important; }
[data-testid="stSidebar"] { background:#ffffff!important;border-right:1px solid #dce5f1!important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#52647d!important; }
h1,h2,h3,h4,.page-title { color:#17243a!important; }
.page-subtitle,.stat-label,.stat-note,.account-meta,.content-card-sub { color:#64748b!important; }
.stat-card,.content-card,div[data-testid="stMetric"],[data-testid="stForm"],.login-card { background:#ffffff!important;border:1px solid #dce5f1!important;box-shadow:0 7px 22px rgba(31,56,88,.06)!important; }
.stat-value,.content-card-title,.account-name { color:#17243a!important; }
.hero { background:linear-gradient(110deg,#dcecff,#eef6ff 60%,#dceeff)!important;border-color:#c6dcf6!important; }
.hero-title { color:#17345b!important; }.hero-copy { color:#49627f!important; }.hero-kicker { color:#286cc1!important; }
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stDateInput"] input,[data-testid="stSelectbox"]>div>div { background:#fff!important;color:#17243a!important;border:1px solid #cbd7e5!important; }
div[data-testid="stMetricLabel"] { color:#64748b!important; }div[data-testid="stMetricValue"] { color:#17243a!important; }
[data-testid="stDataFrame"] { border:1px solid #dce5f1!important; }
</style>
"""

st.markdown(DARK_CSS, unsafe_allow_html=True)
if st.session_state.theme == "Light":
    st.markdown(LIGHT_CSS, unsafe_allow_html=True)

# ============================================================
# JSON STORAGE
# Keeps the existing data.json account-list structure intact.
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
        st.error(f"{path.name} contains invalid JSON. Please back it up and repair it before continuing.")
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
# CORE HELPERS - ORIGINAL ACCOUNT / MONEY LOGIC PRESERVED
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


def transaction_amount(item):
    try:
        return float(item.get("amount", 0) or 0)
    except (TypeError, ValueError):
        return 0.0


def generate_account_number():
    while True:
        account_number = "".join(random.choices(string.digits, k=11))
        if not any(str(user.get("account", "")) == account_number for user in st.session_state.accounts):
            return account_number


def find_account(account_number, pin):
    account_number = str(account_number).strip()
    pin = str(pin).strip()
    for user in st.session_state.accounts:
        if str(user.get("account", "")) == account_number and str(user.get("pin", "")) == pin:
            return user
    return None


def save_accounts():
    return save_json(DATABASE, st.session_state.accounts)


def add_transaction(transaction_type, user, amount):
    # Existing privacy-friendly format is kept: only the account's last four digits are stored.
    st.session_state.transactions.append(
        {
            "date": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "type": transaction_type,
            "account": str(user.get("account", ""))[-4:],
            "amount": round(float(amount), 2),
            "balance": round(account_balance(user), 2),
        }
    )
    return save_json(TRANSACTIONS_DATABASE, st.session_state.transactions)


def parse_transaction_date(item):
    raw_value = item.get("date", item.get("timestamp", ""))
    if isinstance(raw_value, datetime):
        return raw_value
    raw_value = str(raw_value).strip()
    if not raw_value:
        return None
    formats = (
        "%d %b %Y, %I:%M %p",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d",
    )
    for fmt in formats:
        try:
            return datetime.strptime(raw_value, fmt)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(raw_value.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def page_header(eyebrow, title, subtitle):
    st.markdown(
        f'<div class="page-heading"><div class="page-eyebrow">{escape(eyebrow)}</div>'
        f'<div class="page-title">{escape(title)}</div><div class="page-subtitle">{escape(subtitle)}</div></div>',
        unsafe_allow_html=True,
    )


def stat_card(label, value, icon, note):
    st.markdown(
        f'<div class="stat-card"><div class="stat-top"><div class="stat-label">{escape(label)}</div>'
        f'<div class="stat-icon">{escape(icon)}</div></div><div class="stat-value">{escape(str(value))}</div>'
        f'<div class="stat-note">{escape(note)}</div></div>',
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


# [NEW FEATURE 5] Export helpers: CSV and PDF.
def transaction_csv(items):
    output = io.StringIO()
    fields = ["Date & Time", "Type", "Account (last 4)", "Amount", "Balance After"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for item in items:
        writer.writerow(
            {
                "Date & Time": item.get("date", ""),
                "Type": item.get("type", ""),
                "Account (last 4)": item.get("account", ""),
                "Amount": item.get("amount", 0),
                "Balance After": item.get("balance", 0),
            }
        )
    return output.getvalue().encode("utf-8-sig")


def transaction_pdf(items, report_title="Nova Bank Transaction Report"):
    # ReportLab is used only when the user clicks the PDF download button.
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    buffer = io.BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=14 * mm,
        leftMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )
    styles = getSampleStyleSheet()
    story = [Paragraph(report_title, styles["Title"]), Spacer(1, 6 * mm)]
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}", styles["Normal"]))
    story.append(Spacer(1, 5 * mm))
    table_data = [["Date & Time", "Type", "Account (last 4)", "Amount (INR)", "Balance After (INR)"]]
    for item in reversed(items):
        try:
            amount = float(item.get("amount", 0))
        except (TypeError, ValueError):
            amount = 0
        try:
            balance = float(item.get("balance", 0))
        except (TypeError, ValueError):
            balance = 0
        table_data.append(
            [
                str(item.get("date", "—")),
                str(item.get("type", "—")),
                f"•••• {item.get('account', '----')}",
                f"INR {amount:,.2f}",
                f"INR {balance:,.2f}",
            ]
        )
    table = Table(table_data, repeatRows=1, colWidths=[55 * mm, 32 * mm, 38 * mm, 42 * mm, 47 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173d70")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef4fb")]),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph(f"Transactions included: {len(items)}", styles["Normal"]))
    document.build(story)
    return buffer.getvalue()


# [NEW FEATURE 3] Reusable customer search by customer name/account number.
def search_customers(query):
    query = query.strip().casefold()
    if not query:
        return list(st.session_state.accounts)
    return [
        user for user in st.session_state.accounts
        if query in str(user.get("name", "")).casefold()
        or query in str(user.get("account", "")).casefold()
    ]


# [NEW FEATURE 3] Reusable transaction type and date filters.
def filter_transactions(items, transaction_type, start_date, end_date):
    filtered = []
    for item in items:
        if transaction_type != "All" and item.get("type") != transaction_type:
            continue
        transaction_date = parse_transaction_date(item)
        if transaction_date is None:
            continue
        if start_date <= transaction_date.date() <= end_date:
            filtered.append(item)
    return filtered


# ============================================================
# [NEW FEATURE 6] LOGIN + SESSION MANAGEMENT
# ============================================================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "auth_user" not in st.session_state:
    st.session_state.auth_user = ""
if "last_activity" not in st.session_state:
    st.session_state.last_activity = None
if "login_message" not in st.session_state:
    st.session_state.login_message = ""

if st.session_state.authenticated:
    last_activity = st.session_state.last_activity
    if last_activity and datetime.now() - last_activity > timedelta(minutes=SESSION_TIMEOUT_MINUTES):
        st.session_state.authenticated = False
        st.session_state.auth_user = ""
        st.session_state.last_activity = None
        st.session_state.login_message = "Your session expired after 30 minutes of inactivity. Please sign in again."
    else:
        st.session_state.last_activity = datetime.now()

if not st.session_state.authenticated:
    st.markdown(
        """
        <div class="login-card">
            <div class="brand-wrap" style="padding-bottom:10px">
                <div class="brand-logo">N</div>
                <div><div class="brand-name">NOVA BANK</div><div class="brand-tag">SECURE ADMIN ACCESS</div></div>
            </div>
            <div class="page-title" style="font-size:27px">Welcome back</div>
            <div class="page-subtitle">Sign in to manage customers, accounts and transaction activity.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    login_left, login_center, login_right = st.columns([1, 1.1, 1])
    with login_center:
        if st.session_state.login_message:
            st.warning(st.session_state.login_message)
            st.session_state.login_message = ""
        with st.form("admin_login_form"):
            username_input = st.text_input("Admin username", placeholder="Enter username")
            password_input = st.text_input("Password", type="password", placeholder="Enter password")
            login_clicked = st.form_submit_button("Sign in securely", use_container_width=True)
        if login_clicked:
            username_ok = hmac.compare_digest(username_input, ADMIN_USERNAME)
            password_ok = hmac.compare_digest(password_input, ADMIN_PASSWORD)
            if username_ok and password_ok:
                st.session_state.authenticated = True
                st.session_state.auth_user = username_input
                st.session_state.last_activity = datetime.now()
                st.rerun()
            else:
                st.error("Incorrect username or password.")
        st.caption("Local educational demo · Configure credentials with Streamlit secrets or environment variables.")
        st.info("First-run demo login: username `admin`, password `ChangeMe123!`. Change it before sharing this app.")
    st.stop()

# ============================================================
# SIDEBAR NAVIGATION
# [NEW FEATURE 1] Required navigation pages, while retaining account detail/update.
# ============================================================
NAV_ITEMS = {
    "Dashboard": "📊  Dashboard",
    "Create Account": "＋  Create Account",
    "Deposit Money": "💰  Deposit Money",
    "Withdraw Money": "💸  Withdraw Money",
    "Transaction History": "📜  Transaction History",
    "Customer Search": "👤  Customer Search",
    "Account Details": "◉  Account Details",
    "Update Account": "✎  Update Account",
    "Admin Panel": "⚙  Admin Panel",
}

with st.sidebar:
    st.markdown(
        """
        <div class="brand-wrap">
            <div class="brand-logo">N</div>
            <div><div class="brand-name">NOVA BANK</div><div class="brand-tag">BANKING MANAGEMENT</div></div>
        </div>
        <div class="tiny-status">● SYSTEM ONLINE</div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    selected_page = st.radio("MAIN MENU", list(NAV_ITEMS.keys()), format_func=lambda item: NAV_ITEMS[item], key="navigation_page")
    st.divider()
    # [NEW FEATURE 8] Theme switcher.
    theme_choice = st.selectbox("Appearance", ["Dark", "Light"], index=0 if st.session_state.theme == "Dark" else 1)
    if theme_choice != st.session_state.theme:
        st.session_state.theme = theme_choice
        st.rerun()
    st.caption(f"Signed in as **{st.session_state.auth_user}**")
    if st.button("↪  Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.auth_user = ""
        st.session_state.last_activity = None
        st.rerun()
    st.markdown(
        "<div class='sidebar-foot'>LOCAL DEMO VERSION<br>PYTHON · STREAMLIT · JSON</div>",
        unsafe_allow_html=True,
    )

# ============================================================
# DASHBOARD
# [NEW FEATURE 2] Four requested KPIs + banking logo + analytics.
# [NEW FEATURE 4] Plotly deposit/withdrawal and monthly statistics charts.
# ============================================================
if selected_page == "Dashboard":
    page_header("OVERVIEW / 01", "Your banking overview", "A clear view of customers, accounts, balances and financial activity.")
    accounts = st.session_state.accounts
    transactions = st.session_state.transactions
    total_balance = sum(account_balance(user) for user in accounts)
    total_deposits = sum(transaction_amount(t) for t in transactions if t.get("type") == "Deposit")
    total_withdrawals = sum(transaction_amount(t) for t in transactions if t.get("type") == "Withdrawal")
    customer_keys = {
        (str(user.get("email", "")).strip().casefold()
         or str(user.get("contact", "")).strip()
         or str(user.get("account", "")))
        for user in accounts
    }
    unique_customers = len(customer_keys)

    st.markdown(
        """<div class="hero"><div class="hero-kicker">NOVA BANK · PERSONAL FINANCE</div>
        <div class="hero-title">Banking, made beautifully simple.</div>
        <div class="hero-copy">Manage customer accounts, track balances and review transactions from one secure workspace.</div>
        <div class="hero-chip">✦ &nbsp; YOUR LOCAL BANKING COMMAND CENTER</div></div>""",
        unsafe_allow_html=True,
    )
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        stat_card("TOTAL CUSTOMERS", f"{unique_customers:,}", "👤", "Unique customer accounts")
    with k2:
        stat_card("TOTAL ACCOUNTS", f"{len(accounts):,}", "🏦", "Active accounts in this demo")
    with k3:
        stat_card("TOTAL BALANCE", money(total_balance), "₹", "Combined customer balance")
    with k4:
        stat_card("TOTAL TRANSACTIONS", f"{len(transactions):,}", "⇄", "Deposits and withdrawals")

    st.write("")
    chart_left, chart_right = st.columns(2, gap="large")
    with chart_left:
        st.markdown('<div class="content-card-title">Deposit vs withdrawal</div><div class="content-card-sub">Total recorded transaction value.</div>', unsafe_allow_html=True)
        comparison_df = pd.DataFrame(
            [{"Transaction Type": "Deposits", "Amount": total_deposits}, {"Transaction Type": "Withdrawals", "Amount": total_withdrawals}]
        )
        comparison_fig = px.bar(
            comparison_df,
            x="Transaction Type",
            y="Amount",
            color="Transaction Type",
            text_auto=".2s",
            template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white",
            color_discrete_sequence=["#3688ff", "#43c6d8"],
        )
        comparison_fig.update_layout(showlegend=False, margin=dict(l=10, r=10, t=20, b=10), yaxis_title="Amount (₹)")
        st.plotly_chart(comparison_fig, use_container_width=True)

    with chart_right:
        st.markdown('<div class="content-card-title">Monthly transaction statistics</div><div class="content-card-sub">Monthly deposits and withdrawals by transaction date.</div>', unsafe_allow_html=True)
        monthly = {}
        for item in transactions:
            tx_date = parse_transaction_date(item)
            if not tx_date:
                continue
            month_key = tx_date.strftime("%Y-%m")
            monthly.setdefault(month_key, {"Month": tx_date.replace(day=1), "Deposits": 0.0, "Withdrawals": 0.0, "Transactions": 0})
            monthly[month_key]["Transactions"] += 1
            try:
                tx_amount = float(item.get("amount", 0) or 0)
            except (TypeError, ValueError):
                tx_amount = 0.0
            if item.get("type") == "Deposit":
                monthly[month_key]["Deposits"] += tx_amount
            elif item.get("type") == "Withdrawal":
                monthly[month_key]["Withdrawals"] += tx_amount
        if monthly:
            monthly_df = pd.DataFrame(sorted(monthly.values(), key=lambda row: row["Month"]))
            monthly_long = monthly_df.melt(id_vars=["Month"], value_vars=["Deposits", "Withdrawals"], var_name="Type", value_name="Amount")
            monthly_fig = px.line(
                monthly_long,
                x="Month",
                y="Amount",
                color="Type",
                markers=True,
                template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white",
                color_discrete_sequence=["#3688ff", "#43c6d8"],
            )
            monthly_fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), yaxis_title="Amount (₹)", xaxis_title="Month")
            st.plotly_chart(monthly_fig, use_container_width=True)
            with st.expander("View monthly transaction counts"):
                count_df = monthly_df[["Month", "Transactions"]].copy()
                count_df["Month"] = count_df["Month"].dt.strftime("%b %Y")
                st.dataframe(count_df, use_container_width=True, hide_index=True)
        else:
            st.info("Monthly analytics will appear after the first transaction.")

    st.write("")
    recent_col, accounts_col = st.columns([1.15, 0.85], gap="large")
    with recent_col:
        st.markdown('<div class="content-card-title">Recent transactions</div><div class="content-card-sub">Latest activity recorded in the system.</div>', unsafe_allow_html=True)
        recent = transaction_rows(transactions[-8:])
        if recent:
            st.dataframe(recent, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions yet. Deposit or withdraw money to see activity here.")
    with accounts_col:
        st.markdown('<div class="content-card-title">Account balances</div><div class="content-card-sub">Current balance by account.</div>', unsafe_allow_html=True)
        if accounts:
            balance_df = pd.DataFrame({"Account": [f"••{str(user.get('account', ''))[-4:]}" for user in accounts[:10]], "Balance": [account_balance(user) for user in accounts[:10]]})
            balance_fig = px.bar(balance_df, x="Account", y="Balance", template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white", color_discrete_sequence=["#3688ff"])
            balance_fig.update_layout(margin=dict(l=5, r=5, t=10, b=5), yaxis_title="Balance (₹)")
            st.plotly_chart(balance_fig, use_container_width=True)
        else:
            st.info("Create your first account to see the balance chart.")

# ============================================================
# CREATE ACCOUNT - EXISTING FUNCTIONALITY PRESERVED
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
                new_account = {"name": name.strip(), "age": int(age), "email": email.strip(), "contact": contact.strip(), "pin": pin, "account": generate_account_number(), "balance": 0}
                st.session_state.accounts.append(new_account)
                if save_accounts():
                    st.success("Account created successfully.")
                    st.markdown("**Your new account number**")
                    st.code(new_account["account"], language=None)
                    st.caption("Save this account number. It is needed to access the account.")

# ============================================================
# DEPOSIT MONEY / WITHDRAW MONEY - EXISTING FEATURES PRESERVED
# ============================================================
elif selected_page in ("Deposit Money", "Withdraw Money"):
    is_deposit = selected_page == "Deposit Money"
    action = "Deposit" if is_deposit else "Withdrawal"
    page_header("MONEY MOVEMENT / 03" if is_deposit else "MONEY MOVEMENT / 04", "Deposit money" if is_deposit else "Withdraw money", "Add funds to a customer account." if is_deposit else "Withdraw funds from a customer account.")
    if is_deposit:
        st.markdown('<div class="hero"><div class="hero-kicker">CREDIT TRANSACTION</div><div class="hero-title">Make a deposit</div><div class="hero-copy">Enter the account credentials and amount to add money to the account.</div></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="hero"><div class="hero-kicker">DEBIT TRANSACTION</div><div class="hero-title">Make a withdrawal</div><div class="hero-copy">Check the available balance before confirming the withdrawal.</div></div>', unsafe_allow_html=True)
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
                    if add_transaction(action, user, amount):
                        st.success(f"{action} completed successfully.")
                        st.metric("Updated account balance", money(user["balance"]))
                    else:
                        st.warning("The balance was saved, but the transaction log could not be saved. Check disk permissions.")

# ============================================================
# ACCOUNT DETAILS - EXISTING FUNCTIONALITY PRESERVED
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
            st.markdown(f'<div class="hero"><div class="hero-kicker">VERIFIED CUSTOMER</div><div class="hero-title">{escape(str(user.get("name", "Customer")))}</div><div class="hero-copy">Account number: {escape(str(user.get("account", "—")))}</div><div class="hero-chip">AVAILABLE BALANCE &nbsp; · &nbsp; {money(account_balance(user))}</div></div>', unsafe_allow_html=True)
            col1, col2, col3 = st.columns(3)
            col1.metric("Age", str(user.get("age", "—")))
            col2.metric("Email", str(user.get("email", "—")))
            col3.metric("Contact", str(user.get("contact", "—")))
            st.caption("For security, the account PIN is never displayed.")

# ============================================================
# [NEW FEATURE 3] CUSTOMER SEARCH (replaces old All Accounts location;
# the existing all-accounts browse function remains available here).
# ============================================================
elif selected_page == "Customer Search":
    page_header("CUSTOMERS / 06", "Customer search", "Find customers by name or account number.")
    search_query = st.text_input("Search customers", placeholder="Enter customer name or account number...")
    matching_accounts = search_customers(search_query)
    st.caption(f"Showing {len(matching_accounts)} of {len(st.session_state.accounts)} customers")
    customer_rows = [
        {"Customer": user.get("name", "—"), "Account number": user.get("account", "—"), "Email": user.get("email", "—"), "Contact": user.get("contact", "—"), "Balance": money(account_balance(user))}
        for user in matching_accounts
    ]
    if customer_rows:
        st.dataframe(customer_rows, use_container_width=True, hide_index=True)
    else:
        st.info("No matching customers found.")

# ============================================================
# UPDATE ACCOUNT - EXISTING FUNCTIONALITY PRESERVED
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
# [NEW FEATURE 1 + 9] ADMIN PANEL
# Includes all customer records, all transactions, and confirmed deletion.
# ============================================================
elif selected_page == "Admin Panel":
    page_header("ADMINISTRATION / 08", "Admin panel", "Manage customer records and review the complete transaction ledger.")
    admin_customers_tab, admin_transactions_tab, admin_delete_tab = st.tabs(["👥 All customers", "📜 All transactions", "🗑️ Delete customer"])

    with admin_customers_tab:
        st.markdown("**All customer records**")
        admin_customer_rows = [
            {"Customer": user.get("name", "—"), "Account number": user.get("account", "—"), "Age": user.get("age", "—"), "Email": user.get("email", "—"), "Contact": user.get("contact", "—"), "Balance": money(account_balance(user))}
            for user in st.session_state.accounts
        ]
        if admin_customer_rows:
            st.dataframe(admin_customer_rows, use_container_width=True, hide_index=True)
        else:
            st.info("There are no customer records yet.")

    with admin_transactions_tab:
        st.markdown("**Complete transaction ledger**")
        all_tx_rows = transaction_rows(st.session_state.transactions)
        if all_tx_rows:
            st.dataframe(all_tx_rows, use_container_width=True, hide_index=True)
        else:
            st.info("There are no transactions yet.")

    with admin_delete_tab:
        st.warning("Customer deletion is permanent. Transaction records are retained as an audit history.")
        if not st.session_state.accounts:
            st.info("No customer accounts are available to delete.")
        else:
            account_options = {
                f"{user.get('name', 'Customer')} · {user.get('account', '')}": str(user.get("account", ""))
                for user in st.session_state.accounts
            }
            with st.form("admin_delete_customer_form"):
                selected_label = st.selectbox("Select customer account", list(account_options.keys()))
                confirm_delete = st.checkbox("I confirm that I want to permanently delete this customer account.")
                delete_clicked = st.form_submit_button("Delete customer record", use_container_width=True)
            if delete_clicked:
                if not confirm_delete:
                    st.error("Tick the confirmation box before deleting.")
                else:
                    account_to_delete = account_options[selected_label]
                    target_user = next((u for u in st.session_state.accounts if str(u.get("account", "")) == account_to_delete), None)
                    if target_user is None:
                        st.error("The selected account could not be found. Refresh and try again.")
                    else:
                        st.session_state.accounts.remove(target_user)
                        if save_accounts():
                            st.success("Customer record deleted. Historical transactions were retained.")
                            st.rerun()

# ============================================================
# [NEW FEATURE 3 + 5] TRANSACTION HISTORY WITH FILTERS + CSV/PDF
# ============================================================
elif selected_page == "Transaction History":
    page_header("ACTIVITY / 09", "Transaction history", "Filter, analyse and export the deposits and withdrawals recorded by this app.")
    transactions = st.session_state.transactions
    valid_dates = [parse_transaction_date(item).date() for item in transactions if parse_transaction_date(item)]
    default_start = min(valid_dates) if valid_dates else date.today()
    default_end = max(valid_dates) if valid_dates else date.today()

    filter_col1, filter_col2, filter_col3 = st.columns([1, 1, 1.2])
    with filter_col1:
        start_date = st.date_input("From date", value=default_start, key="tx_from_date")
    with filter_col2:
        end_date = st.date_input("To date", value=default_end, key="tx_to_date")
    with filter_col3:
        transaction_type = st.selectbox("Transaction type", ["All", "Deposit", "Withdrawal"], key="tx_type_filter")

    if start_date > end_date:
        st.error("The start date cannot be later than the end date.")
        filtered_transactions = []
    else:
        filtered_transactions = filter_transactions(transactions, transaction_type, start_date, end_date)

    total_deposits = sum(transaction_amount(t) for t in filtered_transactions if t.get("type") == "Deposit")
    total_withdrawals = sum(transaction_amount(t) for t in filtered_transactions if t.get("type") == "Withdrawal")
    m1, m2, m3 = st.columns(3)
    with m1:
        stat_card("FILTERED TRANSACTIONS", f"{len(filtered_transactions):,}", "⇄", "Matching selected filters")
    with m2:
        stat_card("DEPOSIT VOLUME", money(total_deposits), "↗", "Filtered deposits")
    with m3:
        stat_card("WITHDRAWAL VOLUME", money(total_withdrawals), "↙", "Filtered withdrawals")

    st.write("")
    download_col1, download_col2, _ = st.columns([1, 1, 2])
    with download_col1:
        st.download_button(
            "⬇ Download CSV",
            data=transaction_csv(filtered_transactions),
            file_name="nova_bank_transactions.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with download_col2:
        try:
            pdf_data = transaction_pdf(filtered_transactions)
            st.download_button("⬇ Download PDF", data=pdf_data, file_name="nova_bank_transaction_report.pdf", mime="application/pdf", use_container_width=True)
        except ImportError:
            st.error("PDF export requires ReportLab. Install it with: pip install reportlab")

    display_rows = transaction_rows(filtered_transactions)
    if display_rows:
        st.dataframe(display_rows, use_container_width=True, hide_index=True)
    else:
        st.info("No transactions match the selected filters.")

# ============================================================
# FOOTER
# ============================================================
st.markdown(
    """<div style="text-align:center;color:#7187a4;font-size:11px;margin-top:42px;padding-top:18px;border-top:1px solid rgba(148,169,201,.12);">
    NOVA BANK · STUDENT PROJECT · LOCAL JSON STORAGE · ADMIN SESSION ACTIVE</div>""",
    unsafe_allow_html=True,
)
