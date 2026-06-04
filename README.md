# Project 3: Real-Time Data Analytics Dashboard

This project is a real-time tracking system that automatically fetches and updates live stock and cryptocurrency data.

## Setup Instructions

1. **Install Dependencies**:
   Open a terminal in this folder (`d:\Intern_project\real_time_dashboard`) and run:
   ```bash
   pip install streamlit pandas requests
   ```

2. **Run the Dashboard**:
   Start the application by running:
   ```bash
   streamlit run dashboard.py
   ```

## Features Included (Based on Project Overview):
* **Live API Fetching**: Uses your provided Alpha Vantage key for stocks, and the public CoinGecko API for Crypto.
* **Extraction & Processing**: Extracts exact fields (Current price, 24h change %, and timestamp) and converts them into proper python floats and datetimes for visualization.
* **Auto-Refresh Functionality**: Can be toggled on/off in the sidebar. The script will automatically trigger a reload every X seconds (customizable).
* **Alert System**: Allows you to set a price floor. If a stock drops below that threshold, a red alert banner appears on the dashboard!

*Note on limits:* Alpha Vantage has strict rate limits on free API keys (25 per day). If the stock stops updating, it means you hit your limit for the day. Crypto updates from CoinGecko are generous and will keep running!
