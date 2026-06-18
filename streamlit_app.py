import streamlit as st

st.title("🎈 My new app")
st.write(
    "Let's start building! For help and inspiration, head over to [docs.streamlit.io](https://docs.streamlit.io/)."
    import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# --- APP CONFIGURATION ---
st.set_page_config(page_title="Apex Trader Simulator", layout="wide")
st.title("📈 Apex Trader Simulator")
st.caption("Real-time data simulation. No real money involved.")

# --- SESSION STATE (PORTFOLIO INITIALIZATION) ---
if "cash" not in st.session_state:
    st.session_state.cash = 100000.00  # Starting cash: $100,000
if "portfolio" not in st.session_state:
    st.session_state.portfolio = {}  # Format: {"TICKER": {"shares": X, "avg_price": Y}}
if "history" not in st.session_state:
    st.session_state.history = []  # Log of transactions

# --- SIDEBAR: MARKET LOOKUP ---
st.sidebar.header("🔍 Market Lookup")
ticker_input = st.sidebar.text_input("Enter Stock Ticker (e.g., AAPL, TSLA, NVDA)", "AAPL").upper()

# Fetch stock data
try:
    stock = yf.Ticker(ticker_input)
    # Get current price
    todays_data = stock.history(period="1d")
    if not todays_data.empty:
        current_price = round(todays_data['Close'].iloc[-1], 2)
        stock_name = stock.info.get('longName', ticker_input)
    else:
        st.sidebar.error("Ticker not found or no data available.")
        current_price = None
except Exception as e:
    st.sidebar.error("Error fetching data. Check ticker symbol.")
    current_price = None

if current_price:
    st.sidebar.metric(label=f"{stock_name} ({ticker_input})", value=f"${current_price}")
    
    # --- TRADING CONTROLS ---
    st.sidebar.subheader("🕹️ Execute Trade")
    action = st.sidebar.radio("Action", ["BUY", "SELL"])
    quantity = st.sidebar.number_input("Quantity", min_value=1, value=1, step=1)
    total_cost = round(quantity * current_price, 2)
    st.sidebar.write(f"**Total Value:** ${total_cost:,}")
    
    if st.sidebar.button("Submit Order"):
        if action == "BUY":
            if st.session_state.cash >= total_cost:
                st.session_state.cash -= total_cost
                # Update portfolio
                if ticker_input in st.session_state.portfolio:
                    existing = st.session_state.portfolio[ticker_input]
                    new_shares = existing["shares"] + quantity
                    new_avg = ((existing["shares"] * existing["avg_price"]) + total_cost) / new_shares
                    st.session_state.portfolio[ticker_input] = {"shares": new_shares, "avg_price": round(new_avg, 2)}
                else:
                    st.session_state.portfolio[ticker_input] = {"shares": quantity, "avg_price": current_price}
                
                st.session_state.history.append(f"Bought {quantity} shares of {ticker_input} at ${current_price}")
                st.sidebar.success(f"Success! Bought {quantity} shares of {ticker_input}.")
            else:
                st.sidebar.error("Insufficient funds!")
                
        elif action == "SELL":
            if ticker_input in st.session_state.portfolio and st.session_state.portfolio[ticker_input]["shares"] >= quantity:
                st.session_state.cash += total_cost
                st.session_state.portfolio[ticker_input]["shares"] -= quantity
                
                # Clean up if 0 shares
                if st.session_state.portfolio[ticker_input]["shares"] == 0:
                    del st.session_state.portfolio[ticker_input]
                    
                st.session_state.history.append(f"Sold {quantity} shares of {ticker_input} at ${current_price}")
                st.sidebar.success(f"Success! Sold {quantity} shares of {ticker_input}.")
            else:
                st.sidebar.error("You don't own enough shares to sell!")

# --- MAIN DASHBOARD ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📊 Market Chart")
    if current_price:
        # Fetch historical data for chart
        chart_period = st.selectbox("Timeframe", ["1mo", "3mo", "1y", "5y"], index=1)
        hist_data = stock.history(period=chart_period)
        
        # Plotting Candlestick
        fig = go.Figure(data=[go.Candlestick(
            x=hist_data.index,
            open=hist_data['Open'],
            high=hist_data['High'],
            low=hist_data['Low'],
            close=hist_data['Close'],
            name=ticker_input
        )])
        fig.update_layout(template="plotly_dark", xaxis_rangeslider_visible=False, margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("💰 Account Summary")
    
    # Calculate portfolio value
    portfolio_value = 0
    portfolio_rows = []
    
    for ticker, info in st.session_state.portfolio.items():
        try:
            t_price = round(yf.Ticker(ticker).history(period="1d")['Close'].iloc[-1], 2)
        except:
            t_price = info["avg_price"]
        
        current_val = round(info["shares"] * t_price, 2)
        portfolio_value += current_val
        pnl = round(current_val - (info["shares"] * info["avg_price"]), 2)
        
        portfolio_rows.append({
            "Ticker": ticker,
            "Shares": info["shares"],
            "Avg Cost": f"${info['avg_price']}",
            "Current Price": f"${t_price}",
            "Total Value": f"${current_val:,}",
            "P&L": f"${pnl:+,.2f}"
        })
        
    total_equity = round(st.session_state.cash + portfolio_value, 2)
    
    st.metric(label="Total Net Worth (Equity)", value=f"${total_equity:,}")
    st.metric(label="Available Cash", value=f"${round(st.session_state.cash, 2):,}")
    
    st.write("---")
    st.subheader("💼 Current Positions")
    if portfolio_rows:
        st.table(pd.DataFrame(portfolio_rows))
    else:
        st.info("Your portfolio is empty. Go buy some stocks!")

# --- TRANSACTION HISTORY ---
st.write("---")
st.subheader("📜 Order History")
if st.session_state.history:
    for log in reversed(st.session_state.history):
        st.text(log)
else:
    st.caption("No transactions executed yet.")
)
