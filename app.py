import os
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from dotenv import load_dotenv

import data_manager
import ai_advisor

# Load local environment variables (.env file)
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="Stock Ledger & AI Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .main-header {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        border-radius: 12px;
        margin-bottom: 2rem;
        color: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .main-subtitle {
        font-size: 1.1rem;
        font-weight: 300;
        margin-top: 5px;
        opacity: 0.9;
    }
    
    .metric-card {
        background: #1f2937;
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
    }
    
    .metric-title {
        font-size: 0.9rem;
        font-weight: 600;
        text-transform: uppercase;
        color: #9ca3af;
        margin-bottom: 0.5rem;
        letter-spacing: 0.5px;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #3b82f6;
    }
    
    .metric-subtitle {
        font-size: 0.8rem;
        color: #6b7280;
        margin-top: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE SETUP -----------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ----------------- SIDEBAR -----------------
st.sidebar.image("https://img.icons8.com/fluent/96/000000/combo-chart.png", width=80)
st.sidebar.markdown("## Configuration & Control")

# 1. API Key Input (Prefills from .env if present)
api_key = st.sidebar.text_input(
    "Gemini API Key",
    value=os.getenv("GEMINI_API_KEY", ""),
    type="password",
    help="Enter your Google Generative AI API Key. It will be stored safely in memory."
)

# 2. Model Selection
model_name = st.sidebar.selectbox(
    "Gemini Model",
    options=["gemini-2.5-flash", "gemini-1.5-flash", "gemini-3-flash-preview"],
    index=0,
    help="Choose the generative model to run consultation tasks."
)

st.sidebar.markdown("---")
st.sidebar.markdown("## Add Transaction")

# Add Transaction Form
with st.sidebar.form("add_transaction_form", clear_on_submit=True):
    sector = st.text_input("Sector (e.g., Technology, Healthcare)", placeholder="Technology")
    stock_name = st.text_input("Stock Name / Ticker", placeholder="AAPL")
    purchase_date = st.date_input("Purchase Date", max_value=datetime.today().date())
    purchase_price = st.number_input("Purchase Price (₩)", min_value=1, step=1, format="%d")
    quantity = st.number_input("Quantity", min_value=1, step=1, format="%d")
    
    submit_button = st.form_submit_button("Add Transaction", use_container_width=True)
    
    if submit_button:
        if not sector or not stock_name:
            st.error("Please fill in both Sector and Stock Name.")
        else:
            data_manager.add_transaction(
                sector=sector,
                stock_name=stock_name,
                date=purchase_date.strftime("%Y-%m-%d"),
                price=purchase_price,
                quantity=quantity
            )
            st.success(f"Added {stock_name} successfully!")
            st.rerun()

st.sidebar.markdown("---")
# Danger zone: Clear Portfolio
if st.sidebar.button("Clear All Data", type="primary", use_container_width=True, help="WARNING: This deletes all transaction records permanently."):
    data_manager.clear_all_data()
    st.sidebar.success("All data cleared!")
    st.rerun()

# ----------------- MAIN PAGE -----------------
# Header banner
st.markdown("""
<div class="main-header">
    <h1 class="main-title">📈 Stock Ledger & AI Advisor</h1>
    <p class="main-subtitle">Securely log your stock purchases, track allocations, and consult Gemini AI for guidance</p>
</div>
""", unsafe_allow_html=True)

# Load data
portfolio = data_manager.load_portfolio()
total_investment, sector_weights = data_manager.calculate_portfolio_metrics(portfolio)

# Metric KPIs Row
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Total Invested</div>
        <div class="metric-value">₩{total_investment:,.0f}</div>
        <div class="metric-subtitle">Sum of all purchase cost</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Total Holdings</div>
        <div class="metric-value">{len(portfolio)}</div>
        <div class="metric-subtitle">Number of logged transactions</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Active Sectors</div>
        <div class="metric-value">{len(sector_weights)}</div>
        <div class="metric-subtitle">Distinct industrial sectors</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Tabs
tab_summary, tab_chat = st.tabs(["📊 Portfolio Summary", "💬 AI Financial Advisor"])

with tab_summary:
    if not portfolio:
        st.info("Your portfolio is currently empty. Use the sidebar to add your first transaction!")
    else:
        col_table, col_chart = st.columns([3, 2])
        
        with col_table:
            st.subheader("Transaction History")
            
            # Format DataFrame for premium display
            df = pd.DataFrame(portfolio)
            # Reorder and rename columns
            df_display = df[["sector", "stock_name", "date", "price", "quantity", "total_investment"]].copy()
            df_display.columns = ["Sector", "Stock Name", "Purchase Date", "Buy Price (₩)", "Quantity", "Total Cost (₩)"]
            
            st.dataframe(
                df_display.style.format({
                    "Buy Price (₩)": "₩{:,.0f}",
                    "Quantity": "{:,.0f}",
                    "Total Cost (₩)": "₩{:,.0f}"
                }),
                use_container_width=True
            )
            
            # Deletion panel
            st.markdown("---")
            st.subheader("Manage Records")
            delete_options = {
                f"{tx['stock_name']} ({tx['sector']}) - {tx['quantity']:.0f} shares @ ₩{tx['price']:,.0f} on {tx['date']}": tx['id'] 
                for tx in portfolio
            }
            selected_to_delete = st.selectbox("Select a record to remove:", list(delete_options.keys()))
            if st.button("Delete Selected Transaction", type="secondary"):
                data_manager.delete_transaction(delete_options[selected_to_delete])
                st.success("Record deleted successfully!")
                st.rerun()
                
        with col_chart:
            st.subheader("Sector Allocation")
            if sector_weights:
                df_sectors = pd.DataFrame(list(sector_weights.items()), columns=["Sector", "Weight (%)"])
                
                # Plotly Pie Chart
                fig = px.pie(
                    df_sectors,
                    values="Weight (%)",
                    names="Sector",
                    color_discrete_sequence=px.colors.qualitative.Safe,
                    hole=0.4
                )
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    legend_font_color="#9ca3af",
                    title_font_color="#ffffff",
                    margin=dict(t=10, b=10, l=10, r=10)
                )
                st.plotly_chart(fig, use_container_width=True)

with tab_chat:
    st.subheader("Consultation Chatbot")
    
    if not api_key:
        st.warning("⚠️ Please provide a Gemini API Key in the sidebar to activate the AI Financial Advisor.")
    else:
        # Clear chat history button
        col_chat_title, col_chat_clear = st.columns([4, 1])
        with col_chat_clear:
            if st.button("Clear Chat History", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()
                
        # Render existing messages
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                
        # User prompt input
        if prompt := st.chat_input("Ask about your portfolio allocation, risks, or generic stock market queries..."):
            # Display user message in chat message container
            with st.chat_message("user"):
                st.markdown(prompt)
            # Add user message to chat history
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            
            # Call Gemini
            with st.chat_message("assistant"):
                with st.spinner("AI Advisor is analyzing your request..."):
                    try:
                        ai_response = ai_advisor.get_chat_response(
                            api_key=api_key,
                            model_name=model_name,
                            portfolio=portfolio,
                            user_message=prompt,
                            history=st.session_state.chat_history[:-1] # Exclude the new user prompt
                        )
                        st.markdown(ai_response)
                        st.session_state.chat_history.append({"role": "assistant", "content": ai_response})
                    except Exception as e:
                        st.error(f"Failed to fetch advice from Gemini: {e}")
