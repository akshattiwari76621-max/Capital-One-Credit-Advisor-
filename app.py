import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import date

st.set_page_config(
    page_title="Capital One Credit Advisor | Academic Prototype",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Styling ---------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: Inter, sans-serif; }
.stApp { background: #f5f7fb; }
[data-testid="stSidebar"] { background: #101c35; }
[data-testid="stSidebar"] * { color: #f5f7ff !important; }
.hero {
    background: linear-gradient(115deg,#10264d,#164b83 65%,#1b6c9d);
    padding: 28px 32px; border-radius: 18px; color: white; margin-bottom: 22px;
}
.hero h1 { color:white; margin:0; font-size: 32px; }
.hero p { color:#dceaff; margin:8px 0 0 0; }
.metric-card {
    background:white; border:1px solid #e5eaf2; border-radius:15px;
    padding:18px 20px; box-shadow:0 3px 14px rgba(20,40,80,.04);
}
.metric-label { color:#63718a; font-size:13px; font-weight:600; }
.metric-value { color:#142744; font-size:27px; font-weight:800; margin-top:5px; }
.metric-note { color:#718096; font-size:12px; margin-top:4px; }
.section-card {
    background:white; border:1px solid #e5eaf2; border-radius:15px;
    padding:20px; margin-bottom:16px;
}
.small-note { color:#68778e; font-size:12px; }
div.stButton > button {
    background:#145da0; color:white; border:0; border-radius:9px;
    font-weight:700; padding: .55rem 1rem;
}
div.stButton > button:hover { background:#0d477e; color:white; }
</style>
""", unsafe_allow_html=True)

# ----------------------------- Helpers ---------------------------------
def money(value):
    return f"₹{value:,.0f}"

def metric_card(label, value, note=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True
    )

def calculate_emi(principal, annual_rate, months):
    if months <= 0:
        return 0.0
    monthly_rate = annual_rate / 1200
    if monthly_rate == 0:
        return principal / months
    factor = (1 + monthly_rate) ** months
    return principal * monthly_rate * factor / (factor - 1)

def get_advice(utilization, dti, payment_history, savings_months):
    advice = []
    if utilization > 30:
        advice.append(("Reduce revolving credit utilization",
                       "Your card balance is above 30% of the available limit. If possible, pay down balances and avoid using the full limit."))
    elif utilization > 0:
        advice.append(("Keep utilization comfortably low",
                       "Your reported utilization is below 30%. Lower balances may make your profile easier to manage."))
    else:
        advice.append(("Keep accounts active and manageable",
                       "No card balance was entered. Continue paying statements in full where possible."))
    if dti > 36:
        advice.append(("Review monthly debt commitments",
                       "Your debt-to-income ratio is elevated. Avoid taking on new obligations until existing payments are manageable."))
    else:
        advice.append(("Maintain a manageable debt load",
                       "Your entered monthly debt payments are within the commonly used 36% planning reference."))
    if payment_history != "Always on time":
        advice.append(("Prioritize on-time payments",
                       "Set reminders or automatic minimum payments where appropriate, and contact the lender early if you may miss a due date."))
    else:
        advice.append(("Protect your payment history",
                       "Continue paying every bill by its due date. Payment history is an important part of many credit assessments."))
    if savings_months < 1:
        advice.append(("Build a starter emergency buffer",
                       "Start with a small, realistic savings target before increasing discretionary spending."))
    else:
        advice.append(("Grow your emergency savings",
                       "Work toward a buffer that can cover several months of essential expenses."))
    return advice

# ----------------------------- Sidebar ---------------------------------
st.sidebar.markdown("## 💳 Capital One")
st.sidebar.caption("Credit Advisor · Academic Prototype")
page = st.sidebar.radio(
    "NAVIGATION",
    ["Dashboard", "Credit Profile", "Debt & EMI Planner", "Credit Learning"]
)
st.sidebar.divider()
st.sidebar.caption("Your entries stay in this app session. Do not enter account numbers, passwords, or card details.")

# ----------------------------- Dashboard -------------------------------
st.markdown("""
<div class="hero">
  <h1>Capital One Credit Advisor</h1>
  <p>Understand your credit habits, plan repayments, and build healthier financial routines.</p>
</div>
""", unsafe_allow_html=True)

if "profile" not in st.session_state:
    st.session_state.profile = {
        "income": 45000, "debt": 9000, "limit": 100000, "balance": 22000,
        "savings": 15000, "payment_history": "Always on time", "savings_months": 1.0
    }

p = st.session_state.profile
utilization = (p["balance"] / p["limit"] * 100) if p["limit"] else 0
dti = (p["debt"] / p["income"] * 100) if p["income"] else 0
savings_months = (p["savings"] / max(p["income"] * 0.5, 1))

if page == "Dashboard":
    st.subheader("Financial wellness overview")
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Credit utilization", f"{utilization:.1f}%", "Balance ÷ total card limit")
    with c2: metric_card("Debt-to-income", f"{dti:.1f}%", "Monthly debt ÷ monthly income")
    with c3: metric_card("Monthly income", money(p["income"]), "Value entered by you")
    with c4: metric_card("Savings balance", money(p["savings"]), "Self-reported estimate")

    st.write("")
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Credit utilization")
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=min(utilization, 100),
            number={"suffix": "%", "font": {"size": 30, "color": "#142744"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#9aa8bb"},
                "bar": {"color": "#1769aa"},
                "steps": [
                    {"range": [0, 30], "color": "#d9f2e5"},
                    {"range": [30, 50], "color": "#fff0cc"},
                    {"range": [50, 100], "color": "#f9dddd"}
                ],
                "threshold": {"line": {"color": "#142744", "width": 3}, "thickness": .8, "value": 30}
            }
        ))
        fig.update_layout(height=250, margin=dict(l=15,r=15,t=20,b=10), paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("A common personal-finance guideline is to keep revolving utilization below 30%; lower is generally easier to manage.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Your next best steps")
        for title, detail in get_advice(utilization, dti, p["payment_history"], savings_months):
            st.markdown(f"**{title}**")
            st.write(detail)
        st.markdown('</div>', unsafe_allow_html=True)

    st.info("This dashboard provides educational indicators only. It does not calculate a FICO® score, predict loan approval, or represent Capital One's actual underwriting system.")

elif page == "Credit Profile":
    st.subheader("Your financial profile")
    st.write("Enter approximate monthly figures. Do not enter bank credentials or full card/account numbers.")
    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        with col1:
            income = st.number_input("Monthly take-home income (₹)", min_value=0, max_value=10000000, value=int(p["income"]), step=1000)
            debt = st.number_input("Total monthly debt payments (₹)", min_value=0, max_value=10000000, value=int(p["debt"]), step=500)
            savings = st.number_input("Current savings (₹)", min_value=0, max_value=100000000, value=int(p["savings"]), step=1000)
        with col2:
            limit = st.number_input("Total credit-card limit (₹)", min_value=0, max_value=100000000, value=int(p["limit"]), step=1000)
            balance = st.number_input("Total outstanding card balance (₹)", min_value=0, max_value=100000000, value=int(p["balance"]), step=1000)
            payment_history = st.selectbox("Recent payment pattern",
                ["Always on time", "One or more late payments", "Not sure"],
                index=["Always on time", "One or more late payments", "Not sure"].index(p["payment_history"]))
        submitted = st.form_submit_button("Save profile")
    if submitted:
        st.session_state.profile = {
            "income": income, "debt": debt, "limit": limit, "balance": balance,
            "savings": savings, "payment_history": payment_history
        }
        st.success("Profile updated for this session.")
        st.rerun()

    util = balance / limit * 100 if limit else 0
    ratio = debt / income * 100 if income else 0
    a, b = st.columns(2)
    with a: metric_card("Credit utilization", f"{util:.1f}%", "A planning indicator, not a credit score")
    with b: metric_card("Debt-to-income", f"{ratio:.1f}%", "Monthly debt obligations ÷ income")

elif page == "Debt & EMI Planner":
    st.subheader("Debt and EMI planner")
    st.write("Estimate a monthly instalment using the loan amount, annual interest rate, and repayment term.")
    col1, col2, col3 = st.columns(3)
    with col1:
        principal = st.number_input("Loan amount (₹)", min_value=1000, max_value=100000000, value=200000, step=5000)
    with col2:
        rate = st.number_input("Annual interest rate (%)", min_value=0.0, max_value=50.0, value=12.0, step=0.25)
    with col3:
        months = st.number_input("Tenure (months)", min_value=1, max_value=360, value=36, step=1)

    emi = calculate_emi(principal, rate, months)
    total_payment = emi * months
    total_interest = total_payment - principal
    x, y, z = st.columns(3)
    with x: metric_card("Estimated monthly EMI", money(emi), "Illustrative calculation")
    with y: metric_card("Total interest", money(total_interest), "Excludes fees and charges")
    with z: metric_card("Total repayment", money(total_payment), "Principal + estimated interest")

    income = p["income"]
    debt_after = p["debt"] + emi
    dti_after = debt_after / income * 100 if income else 0
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Estimated debt-to-income after this EMI")
    st.metric("Projected DTI", f"{dti_after:.1f}%")
    if income == 0:
        st.warning("Add your monthly income in Credit Profile to calculate projected DTI.")
    elif dti_after > 36:
        st.warning("This illustrative DTI is above 36%. Review affordability and other expenses before taking on new debt.")
    else:
        st.success("This illustrative DTI is at or below 36%. Still check your full budget and lender terms.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.caption("EMI formula: P × r × (1+r)^n ÷ ((1+r)^n − 1), where r is the monthly interest rate and n is the number of months. Actual lender offers may include fees, insurance, variable rates, or different schedules.")

elif page == "Credit Learning":
    st.subheader("Credit education")
    topics = {
        "What is a credit score?": "A credit score is a numerical summary generated by a credit bureau using information in a credit report. Different bureaus and scoring models may produce different scores.",
        "Credit utilization": "Credit utilization compares revolving balances with available credit limits. Paying balances down and avoiding maxed-out cards can help keep utilization manageable.",
        "Payment history": "Paying bills by their due dates is an important credit habit. Use reminders and contact lenders early if you expect difficulty making a payment.",
        "Credit report review": "Review your credit report for unfamiliar accounts, incorrect balances, and outdated information. Dispute errors through the relevant credit bureau's official process.",
        "Hard inquiries": "A hard inquiry may occur when a lender checks your credit after a formal application. Avoid unnecessary applications in a short period."
    }
    for title, body in topics.items():
        with st.expander(title):
            st.write(body)
    st.warning("This is general educational information, not legal, tax, lending, or investment advice. The app is an independent academic prototype and is not affiliated with or endorsed by Capital One.")

st.divider()
st.caption("Capital One Credit Advisor · Student Major Project Prototype · Demo calculations only")
