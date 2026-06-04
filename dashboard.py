import streamlit as st
import requests
import pandas as pd
import time
from datetime import datetime

# --- Constants & Configuration ---
# API Key provided by user
ALPHA_VANTAGE_API_KEY = "V38CIQYVWO48YVVQ"
# CoinGecko requires no API key for basic real-time price fetching
COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

st.set_page_config(page_title="Real-Time Analytics", layout="wide")

st.title("🔴 Real-Time Data Analytics Dashboard")
st.markdown("Live tracking of Stock prices and Cryptocurrency trends.")

# --- Sidebar for Settings ---
st.sidebar.header("Dashboard Settings")

# 1. Select Assets to Track
stock_symbol = st.sidebar.text_input("Stock Symbol (e.g., AAPL, TSLA, IBM)", "AAPL").upper()
crypto_symbols = ["bitcoin", "ethereum", "dogecoin", "solana", "ripple"]
selected_cryptos = st.sidebar.multiselect("Select Crypto to Track", crypto_symbols, default=["bitcoin", "ethereum"])

# 2. Alert Settings
st.sidebar.markdown("---")
st.sidebar.subheader("Price Alerts")
alert_threshold = st.sidebar.number_input(f"Alert me if {stock_symbol} drops below ($):", value=150.0, step=5.0)

# 3. Auto-Refresh Settings
st.sidebar.markdown("---")
st.sidebar.subheader("Auto-Refresh")
auto_refresh = st.sidebar.checkbox("Enable Auto-Refresh", value=False)
refresh_rate = st.sidebar.slider("Refresh Interval (seconds)", min_value=10, max_value=120, value=30)
st.sidebar.caption("⚠️ Note: Alpha Vantage free tier only allows 25 requests per day. Auto-refreshing frequently will quickly exhaust your API limit.")

# --- Helper Functions (Fetch, Extract, Process) ---

def fetch_stock_data(symbol):
    """Fetch live data using Alpha Vantage API"""
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={ALPHA_VANTAGE_API_KEY}"
    try:
        response = requests.get(url)
        data = response.json()
        
        # Extract and format relevant fields
        if "Global Quote" in data and data["Global Quote"]:
            quote = data["Global Quote"]
            # Process data (convert strings to floats)
            return {
                "symbol": quote["01. symbol"],
                "price": float(quote["05. price"]),
                "change": float(quote["09. change"]),
                "change_percent": quote["10. change percent"],
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        elif "Information" in data or "Note" in data:
            st.error("API Rate limit reached for Alpha Vantage (Max 25 requests/day).")
            return None
    except Exception as e:
        st.error(f"Error fetching stock data: {e}")
    return None

def fetch_crypto_data(cryptos):
    """Fetch live data using CoinGecko API"""
    if not cryptos:
        return {}
    
    ids = ",".join(cryptos)
    url = f"{COINGECKO_URL}?ids={ids}&vs_currencies=usd&include_24hr_change=true"
    try:
        response = requests.get(url)
        data = response.json()
        
        # Process and structure data properly
        processed_data = {}
        for crypto in cryptos:
            if crypto in data:
                processed_data[crypto] = {
                    "price": float(data[crypto]["usd"]),
                    "change_24h": float(data[crypto]["usd_24h_change"]),
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
        return processed_data
    except Exception as e:
        st.error(f"Error fetching crypto data: {e}")
    return {}

# --- Main Dashboard Logic ---

# Use a placeholder so Streamlit can redraw this container during auto-refresh
placeholder = st.empty()

with placeholder.container():
    col1, col2 = st.columns(2)
    
    # 1. Stock Data Section
    with col1:
        st.subheader(f"📈 Stock Market: {stock_symbol}")
        stock_data = fetch_stock_data(stock_symbol)
        
        if stock_data:
            price = stock_data["price"]
            change = stock_data["change"]
            
            # Display live insight
            st.metric(
                label=f"{stock_data['symbol']} Current Price", 
                value=f"${price:,.2f}", 
                delta=f"{change:,.2f} ({stock_data['change_percent']})"
            )
            st.caption(f"Last updated: {stock_data['timestamp']}")
            
            # Alert Logic
            if price < alert_threshold:
                st.error(f"⚠️ ALERT: {stock_symbol} has dropped below your threshold of ${alert_threshold:,.2f}! (Current: ${price:,.2f})")
            else:
                st.success(f"✅ {stock_symbol} is safely trading above your alert threshold of ${alert_threshold:,.2f}.")
        else:
            st.warning("Could not fetch stock data. (Check your symbol or API limits).")

    # 2. Crypto Data Section
    with col2:
        st.subheader("🪙 Cryptocurrency")
        crypto_data = fetch_crypto_data(selected_cryptos)
        
        if crypto_data:
            for crypto, data in crypto_data.items():
                price = data["price"]
                change = data["change_24h"]
                
                # Display live insight
                st.metric(
                    label=f"{crypto.capitalize()} (USD)", 
                    value=f"${price:,.2f}", 
                    delta=f"{change:,.2f}% (24h)"
                )
                st.caption(f"Last updated: {data['timestamp']}")
        else:
            st.info("Select a cryptocurrency to track from the sidebar.")

# --- Auto-Refresh Logic ---
# If enabled, wait for the specified interval then trigger a rerun
if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()
