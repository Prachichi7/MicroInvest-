# micro_invest_quick.py
import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
import qrcode, io
import os
import joblib

# ---------- CONFIG ----------
DB = "microinvest_core.db"
RECEIVER_UPI_ID = "yourupi@bank"
RECEIVER_NAME = "DemoUser"
CURRENCY = "INR"

# ---------- CUSTOM STYLING ----------
st.set_page_config(page_title="MicroInvest+", layout="wide", initial_sidebar_state="expanded")

# Realistic, professional CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .main {
        background-color: #f8f9fa;
    }
    
    .block-container {
        padding-top: 2rem;
        max-width: 1400px;
    }
    
    /* Headers */
    h1 {
        color: #1a1a1a;
        font-weight: 700;
        font-size: 2.2rem !important;
        letter-spacing: -0.02em;
        margin-bottom: 0.3rem !important;
    }
    
    h2 {
        color: #2c3e50;
        font-weight: 600;
        font-size: 1.4rem !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
    }
    
    h3 {
        color: #34495e;
        font-weight: 600;
        font-size: 1.1rem !important;
    }
    
    /* Metric styling */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #1a1a1a;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        color: #6c757d;
        font-weight: 500;
    }
    
    div[data-testid="metric-container"] {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e9ecef;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        transition: all 0.2s ease;
    }
    
    div[data-testid="metric-container"]:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        transform: translateY(-2px);
    }
    
    /* Buttons */
    .stButton > button {
        background-color: #2563eb;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 500;
        font-size: 0.95rem;
        transition: all 0.2s ease;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    .stButton > button:hover {
        background-color: #1d4ed8;
        box-shadow: 0 4px 8px rgba(37,99,235,0.2);
        transform: translateY(-1px);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* Input fields */
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select,
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #dee2e6;
        padding: 0.6rem;
        font-size: 0.95rem;
        transition: border-color 0.2s ease;
    }
    
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stTextInput > div > div > input:focus {
        border-color: #2563eb;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.1);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e9ecef;
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 0.9rem;
    }
    
    /* Cards */
    .custom-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e9ecef;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    /* DataFrames */
    .stDataFrame {
        border: 1px solid #e9ecef;
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Alerts */
    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 8px;
        padding: 1rem;
        border-left: 4px solid;
    }
    
    .stSuccess {
        background-color: #d1fae5;
        border-left-color: #10b981;
        color: #065f46;
    }
    
    .stInfo {
        background-color: #dbeafe;
        border-left-color: #3b82f6;
        color: #1e40af;
    }
    
    .stWarning {
        background-color: #fef3c7;
        border-left-color: #f59e0b;
        color: #92400e;
    }
    
    .stError {
        background-color: #fee2e2;
        border-left-color: #ef4444;
        color: #991b1b;
    }
    
    /* Slider */
    .stSlider > div > div > div {
        background-color: #2563eb;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #f8f9fa;
        border-radius: 8px;
        font-weight: 500;
    }
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: none;
        border-top: 1px solid #e9ecef;
    }
    
    /* Animation for new items */
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .animate-in {
        animation: slideIn 0.3s ease-out;
    }
</style>
""", unsafe_allow_html=True)

# ---------- DB helpers ----------
def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY, name TEXT, wallet REAL)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS portfolio (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    amount REAL,
                    timestamp TEXT)""")
    cur.execute("INSERT OR IGNORE INTO users (user_id, name, wallet) VALUES (1, ?, ?)", (RECEIVER_NAME, 500.0))
    conn.commit(); conn.close()

def get_wallet():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM users WHERE user_id=1", conn)
    conn.close()
    return float(df.loc[0,'wallet'])

def update_wallet(delta):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("UPDATE users SET wallet = wallet + ? WHERE user_id=1", (float(delta),))
    conn.commit(); conn.close()

def credit_portfolio(amount):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT INTO portfolio (user_id, amount, timestamp) VALUES (1, ?, ?)", (float(amount), datetime.now().isoformat()))
    conn.commit(); conn.close()

def portfolio_df():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM portfolio WHERE user_id=1 ORDER BY timestamp DESC", conn)
    conn.close()
    return df

def portfolio_total():
    df = portfolio_df()
    return float(df['amount'].sum()) if not df.empty else 0.0

init_db()

# ---------- Small utilities ----------
def make_upi_link(payee_vpa, payee_name, amount, note="MicroInvest+ round-up"):
    amt = f"{float(amount):.2f}"
    params = f"pa={payee_vpa}&pn={payee_name}&am={amt}&cu={CURRENCY}&tn={note}"
    return f"upi://pay?{params}"

def make_qr_image_bytes(data):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO(); img.save(buf, format="PNG"); buf.seek(0)
    return buf

def simulate_growth(monthly_contributions, annual_rate, months):
    monthly_rate = annual_rate/12
    balance = 0.0
    balances = []
    for m in range(months):
        contribution = monthly_contributions if isinstance(monthly_contributions, (int,float)) else monthly_contributions[m % len(monthly_contributions)]
        balance = (balance + contribution) * (1 + monthly_rate)
        balances.append(balance)
    return balances

# ---------- Streamlit UI ----------

# Header
st.markdown("<h1>MicroInvest+</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #6c757d; font-size: 1.05rem; margin-top: -0.5rem;'>Automated micro-investments from everyday transactions</p>", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### Configuration")
    round_to = st.selectbox("Round transactions to", [10, 50, 100], index=0, help="Round up to the nearest multiple")
    annual_rate = st.slider("Expected annual return", min_value=0.0, max_value=0.20, value=0.05, step=0.01, format="%.1f%%", help="Projected growth rate")
    months = st.slider("Projection timeline", 1, 36, 12, help="Months to forecast")
    
    st.markdown("---")
    st.markdown("### Wallet")
    wallet = get_wallet()
    st.markdown(f"<div style='font-size: 1.8rem; font-weight: 700; color: #1a1a1a;'>₹{wallet:.2f}</div>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6c757d; font-size: 0.85rem; margin-top: -0.5rem;'>Available balance</p>", unsafe_allow_html=True)
    
    topup = st.number_input("Add funds", min_value=0.0, value=0.0, step=50.0, help="Top up your wallet")
    if st.button("Deposit", use_container_width=True):
        if topup > 0:
            update_wallet(topup)
            st.experimental_rerun()
    
    st.markdown("---")
    st.markdown("### Payment Options")
    if st.button("Generate UPI QR", use_container_width=True):
        link = make_upi_link(RECEIVER_UPI_ID, RECEIVER_NAME, 10, note="MicroInvest+ top-up")
        buf = make_qr_image_bytes(link)
        st.image(buf, width=200)
        st.caption("Scan to pay ₹10")

# Session state
if 'txns' not in st.session_state:
    st.session_state['txns'] = []
if 'show_success' not in st.session_state:
    st.session_state['show_success'] = False

# Metrics row
col_m1, col_m2, col_m3 = st.columns(3)
with col_m1:
    st.metric("Wallet", f"₹{get_wallet():.2f}", help="Current wallet balance")
with col_m2:
    st.metric("Portfolio", f"₹{portfolio_total():.2f}", help="Total invested amount")
with col_m3:
    pending = sum([t['saved'] for t in st.session_state['txns']])
    st.metric("Pending", f"₹{pending:.2f}", help="Round-ups ready to invest")

st.markdown("---")

# Transaction input
st.markdown("## Add Transaction")
tab1, tab2 = st.tabs(["Manual Entry", "Auto Generate"])

with tab1:
    col1, col2, col3 = st.columns([3, 2, 2])
    with col1:
        amt = st.number_input("Amount", min_value=1.0, value=237.0, step=1.0, key="amt_main")
    with col2:
        cat = st.selectbox("Category", ["Food", "Transport", "Shopping", "Snacks", "Other"], key="cat_main")
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Add Transaction", use_container_width=True):
            saved = (int(np.ceil(amt/round_to)) * round_to) - amt
            st.session_state['txns'].append({
                "date": datetime.now().isoformat(),
                "amount": float(amt),
                "category": cat,
                "saved": round(float(saved), 2)
            })
            st.success(f"Transaction added. Round-up: ₹{saved:.2f}")
            st.rerun()

with tab2:
    col_g1, col_g2 = st.columns([3, 2])
    with col_g1:
        n = st.slider("Number of transactions", 1, 50, 5, key="n_gen")
    with col_g2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Generate", use_container_width=True):
            rng = np.random.RandomState(int(datetime.now().timestamp()) % 9999)
            amounts = rng.randint(20, 800, size=n)
            cats = rng.choice(["Food", "Transport", "Shopping", "Snacks", "Other"], size=n)
            for a, c in zip(amounts, cats):
                saved = (int(np.ceil(a/round_to)) * round_to) - a
                st.session_state['txns'].append({
                    "date": datetime.now().isoformat(),
                    "amount": float(a),
                    "category": c,
                    "saved": round(float(saved), 2)
                })
            st.success(f"{n} transactions generated")
            st.experimental_rerun()

# Transaction list
st.markdown("---")
st.markdown("## Recent Transactions")

if st.session_state['txns']:
    tdf = pd.DataFrame(st.session_state['txns']).sort_values("date", ascending=False)
    
    # Show stats
    col_s1, col_s2, col_s3, col_s4 = st.columns(4)
    with col_s1:
        st.markdown(f"<div class='custom-card'><small style='color: #6c757d;'>Total Transactions</small><br><strong style='font-size: 1.3rem;'>{len(tdf)}</strong></div>", unsafe_allow_html=True)
    with col_s2:
        st.markdown(f"<div class='custom-card'><small style='color: #6c757d;'>Total Spent</small><br><strong style='font-size: 1.3rem;'>₹{tdf['amount'].sum():.2f}</strong></div>", unsafe_allow_html=True)
    with col_s3:
        st.markdown(f"<div class='custom-card'><small style='color: #6c757d;'>Total Saved</small><br><strong style='font-size: 1.3rem;'>₹{tdf['saved'].sum():.2f}</strong></div>", unsafe_allow_html=True)
    with col_s4:
        st.markdown(f"<div class='custom-card'><small style='color: #6c757d;'>Avg Round-up</small><br><strong style='font-size: 1.3rem;'>₹{tdf['saved'].mean():.2f}</strong></div>", unsafe_allow_html=True)
    
    st.dataframe(tdf, use_container_width=True, height=300)
    
    col_act1, col_act2, col_act3 = st.columns([1, 2, 1])
    with col_act2:
        if st.button("Process & Invest Round-ups", type="primary", use_container_width=True):
            total_roundup = sum([t['saved'] for t in st.session_state['txns']])
            if total_roundup <= 0:
                st.info("No round-ups to process")
            else:
                if get_wallet() >= total_roundup:
                    update_wallet(-total_roundup)
                    credit_portfolio(total_roundup)
                    st.success(f"Successfully invested ₹{total_roundup:.2f}")
                    st.session_state['txns'] = []
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Insufficient balance. Please add funds to wallet.")
else:
    st.info("No transactions yet. Add some transactions to get started.")

# Portfolio section
st.markdown("---")
st.markdown("## Portfolio Analytics")

pdf = portfolio_df()
if not pdf.empty:
    col_p1, col_p2 = st.columns([1, 2])
    
    with col_p1:
        st.markdown("### Investment History")
        st.dataframe(pdf[['amount', 'timestamp']], use_container_width=True, height=350)
        
        st.markdown("### Statistics")
        st.markdown(f"""
        <div class='custom-card'>
            <small style='color: #6c757d;'>Total Investments</small><br>
            <strong style='font-size: 1.4rem;'>{len(pdf)}</strong>
        </div>
        <div class='custom-card'>
            <small style='color: #6c757d;'>Average Investment</small><br>
            <strong style='font-size: 1.4rem;'>₹{pdf['amount'].mean():.2f}</strong>
        </div>
        <div class='custom-card'>
            <small style='color: #6c757d;'>Largest Investment</small><br>
            <strong style='font-size: 1.4rem;'>₹{pdf['amount'].max():.2f}</strong>
        </div>
        """, unsafe_allow_html=True)
    
    with col_p2:
        st.markdown("### Growth Projection")
        monthly_contribution = portfolio_total() / max(1, months)
        balances = simulate_growth(monthly_contribution, annual_rate, months)
        
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(range(1, months+1), balances, linewidth=2.5, color='#2563eb', marker='o', markersize=5, markerfacecolor='white', markeredgewidth=2, markeredgecolor='#2563eb')
        ax.fill_between(range(1, months+1), balances, alpha=0.1, color='#2563eb')
        ax.set_xlabel("Months", fontsize=11, fontweight=500)
        ax.set_ylabel("Balance (₹)", fontsize=11, fontweight=500)
        ax.set_title(f"{months}-Month Projection at {annual_rate*100:.1f}% Annual Return", fontsize=12, fontweight=600, pad=15)
        ax.grid(True, alpha=0.2, linestyle='-', linewidth=0.5)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_facecolor('#fafafa')
        fig.patch.set_facecolor('white')
        st.pyplot(fig)
        
        final_amount = balances[-1]
        total_contributed = monthly_contribution * months
        profit = final_amount - total_contributed
        st.markdown(f"""
        <div style='background: #f8f9fa; padding: 1rem; border-radius: 8px; margin-top: 1rem;'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 0.5rem;'>
                <span style='color: #6c757d;'>Total Contributions:</span>
                <strong>₹{total_contributed:.2f}</strong>
            </div>
            <div style='display: flex; justify-content: space-between; margin-bottom: 0.5rem;'>
                <span style='color: #6c757d;'>Expected Profit:</span>
                <strong style='color: #10b981;'>₹{profit:.2f}</strong>
            </div>
            <div style='display: flex; justify-content: space-between;'>
                <span style='color: #6c757d;'>Projected Value:</span>
                <strong style='font-size: 1.1rem;'>₹{final_amount:.2f}</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)
else:
    st.info("No portfolio data yet. Process some transactions to see analytics.")

# ML section
st.markdown("---")
st.markdown("## ML Predictions")
model_path = "microinvest_model.pkl"
if os.path.exists(model_path):
    with st.expander("View Model Predictions", expanded=False):
        try:
            model = joblib.load(model_path)
            st.success("Model loaded successfully")
            feats = pd.DataFrame(st.session_state['txns']).fillna(0)
            feats_numeric = feats.select_dtypes(include=['number'])
            if feats_numeric.empty:
                st.warning("No numeric features available for prediction")
            else:
                try:
                    preds = model.predict(feats_numeric)
                    feats['prediction'] = preds
                    st.dataframe(feats, use_container_width=True)
                except Exception as e:
                    st.error("Prediction failed")
                    st.code(str(e))
        except Exception as e:
            st.error("Failed to load model")
            st.code(str(e))
else:
    st.info("Place 'microinvest_model.pkl' in the directory to enable ML predictions")

# Footer
st.markdown("---")
with st.expander("How to use this dashboard"):
    st.markdown("""
    **Quick Start:**
    1. Add funds to your wallet using the sidebar
    2. Create transactions manually or use the auto-generator
    3. Review your transactions and pending round-ups
    4. Click "Process & Invest Round-ups" to move funds to your portfolio
    5. Monitor your portfolio growth and projections
    
    **Tips:**
    - Adjust the round-up amount in settings to save more
    - Use the auto-generator to simulate multiple transactions quickly
    - Check the growth projection to see long-term benefits
    """)

st.markdown("<p style='text-align: center; color: #adb5bd; font-size: 0.85rem; padding: 1rem;'>MicroInvest+ v1.0</p>", unsafe_allow_html=True)