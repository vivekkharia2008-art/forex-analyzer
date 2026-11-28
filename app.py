import streamlit as st
import pandas as pd
import random
from datetime import datetime

st.set_page_config(page_title="Forex AI Analyzer", layout="centered")

st.title("Forex AI Analyzer")
st.caption("Demo Simulation Mode • $0 Risk")

if "history" not in st.session_state:
    st.session_state.history = []
if "is_running" not in st.session_state:
    st.session_state.is_running = False
if "daily_loss" not in st.session_state:
    st.session_state.daily_loss = 0.0

# 1. TRADE PARAMETERS
st.subheader("1. Trade Parameters")
pair = st.selectbox("Currency Pair", ["EUR/USD", "GBP/USD", "USD/JPY", "USD/INR"])

col1, col2 = st.columns(2)
with col1:
    capital = st.number_input("$ Capital per Trade", min_value=10.0, value=100.0, step=10.0)
    risk = st.number_input("$ Risk (Stop Loss)", min_value=1.0, value=10.0, step=1.0)
with col2:
    leverage = st.number_input("X Leverage", min_value=1, max_value=200, value=10, step=1)
    take_profit = st.number_input("$ Take Profit", min_value=1.0, value=20.0, step=1.0)

rr_ratio = round(take_profit / risk, 2)
st.caption(f"Position Size: **${capital * leverage:,.0f}** | Reward-to-Risk: **{rr_ratio} : 1**")

if rr_ratio < 1.5:
    st.warning("Tip: Set Take Profit at least 2x higher than Risk.")

st.divider()

# 2. SAFETY GUARDRAILS
st.subheader("2. Safety Guardrails")
daily_max_loss = st.number_input("$ Daily Max Loss Kill-Switch", min_value=5.0, value=30.0, step=5.0)

f1, f2 = st.columns(2)
with f1:
    session_only = st.toggle("Active Sessions Only", value=True)
with f2:
    news_shield = st.toggle("High-Impact News Shield", value=True)

st.divider()

# 3. LIVE AI ANALYZER
st.subheader("3. AI Market Analyzer")

if st.session_state.daily_loss >= daily_max_loss:
    st.session_state.is_running = False
    st.error(f"KILL-SWITCH: Daily loss hit ${st.session_state.daily_loss:.2f}. Bot stopped.")

btn_label = "Stop Analyzing" if st.session_state.is_running else "Start Trading"
if st.button(btn_label, type="primary", use_container_width=True):
    if st.session_state.daily_loss >= daily_max_loss:
        st.warning("Reset daily loss before starting again.")
    else:
        st.session_state.is_running = not st.session_state.is_running

if st.session_state.is_running:
    st.success(f"SCANNING {pair}... (Session Filter: {'ON' if session_only else 'OFF'} | News Shield: {'ON' if news_shield else 'OFF'})")
    
    with st.container(border=True):
        st.markdown("**Live AI Brain Status (UI Preview)**")
        st.progress(78, text="Setup Confidence Score: 78% (Threshold: 75%)")
        st.caption("Status: 1H Trend Bullish + 15M Pullback detected. Ready for Phase 2 live data.")

        if st.button("Run 1 Simulated Trade Check", use_container_width=True):
            is_win = random.choice([True, False])
            pnl = take_profit if is_win else -risk
            if not is_win:
                st.session_state.daily_loss += risk

            st.session_state.history.insert(0, {
                "Time": datetime.now().strftime("%H:%M:%S"),
                "Pair": pair,
                "Type": random.choice(["BUY", "SELL"]),
                "Conf.": f"{random.randint(75, 92)}%",
                "Result": "WIN" if is_win else "LOSS",
                "P&L ($)": f"+${take_profit:.0f}" if is_win else f"-${risk:.0f}",
                "raw_pnl": pnl
            })
            st.rerun()
else:
    st.info("Bot is STOPPED. Configure settings above and tap Start Trading.")

st.divider()

# 4. PERFORMANCE & HISTORY
st.subheader("4. Performance & History")

total_trades = len(st.session_state.history)
if total_trades > 0:
    wins = sum(1 for t in st.session_state.history if t["Result"] == "WIN")
    win_rate = round((wins / total_trades) * 100, 1)
    net_pnl = sum(t["raw_pnl"] for t in st.session_state.history)

    m1, m2, m3 = st.columns(3)
    m1.metric("Win Rate", f"{win_rate}%")
    m2.metric("Net Demo P&L", f"${net_pnl:+.2f}")
    m3.metric("Total Trades", total_trades)

    df = pd.DataFrame(st.session_state.history).drop(columns=["raw_pnl"])
    st.dataframe(df, use_container_width=True, hide_index=True)

    if st.button("Reset History & Daily Loss"):
        st.session_state.history = []
        st.session_state.daily_loss = 0.0
        st.rerun()
else:
    st.caption("No simulated trades yet. Tap 'Start Trading' to begin.")
