import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os
import sys

# Add directory to path to allow importing utils correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.styles import apply_custom_css, kpi_card
from utils.salary_engine import get_global_salary_data, get_cost_of_living_indices, evaluate_relocation_offer, COUNTRIES

apply_custom_css()

st.markdown('<div class="gradient-header">Relocation Offer Evaluator</div>', unsafe_allow_html=True)
st.write(
    "Evaluate relocation offers side-by-side. Our engine converts currencies, applies progressive taxes, "
    "adjusts for city-center rents, and computes the real difference in purchasing-power-adjusted savings."
)

# Fallback: check session state and populate if needed
if "df_salaries" not in st.session_state:
    st.session_state["df_salaries"] = get_global_salary_data()
if "col_indices" not in st.session_state:
    st.session_state["col_indices"] = get_cost_of_living_indices()

df_salaries = st.session_state["df_salaries"]
col_indices = st.session_state["col_indices"]

# Sidebar profile details
st.sidebar.markdown("### 👤 Candidate Profile")
st.sidebar.markdown("**Name:** FIRMAN")
st.sidebar.markdown("**Role:** Analytics Engineer / Data Scientist")
st.sidebar.markdown("[GitHub Profile](https://github.com/atmojof)")

# Layout split: Left side forms, right side results
col_left, col_right = st.columns([2, 3])

with col_left:
    st.markdown("#### ✈️ Relocation Details")
    
    with st.form("relocation_form"):
        # Current Setup
        st.write("##### 💼 Current Position")
        curr_country = st.selectbox(
            "Current Country:",
            options=list(COUNTRIES.keys()),
            index=3 # Default to Indonesia (Jakarta)
        )
        
        curr_median = df_salaries[
            (df_salaries["country"] == curr_country) & 
            (df_salaries["role"] == "Software Engineer")
        ]["median_salary"].values[0]
        
        curr_gross = st.number_input(
            "Current Gross Annual Salary (USD):",
            min_value=5000,
            max_value=500000,
            value=int(curr_median),
            step=1000
        )
        
        st.write("---")
        
        # Target Relocation Offer
        st.write("##### 🚀 Offer Target")
        targ_country = st.selectbox(
            "Target Relocation Country:",
            options=list(COUNTRIES.keys()),
            index=0 # Default to Singapore
        )
        
        targ_median = df_salaries[
            (df_salaries["country"] == targ_country) & 
            (df_salaries["role"] == "Software Engineer")
        ]["median_salary"].values[0]
        
        targ_gross = st.number_input(
            "Offered Gross Annual Salary (USD):",
            min_value=5000,
            max_value=500000,
            value=int(targ_median),
            step=1000
        )
        
        st.write("---")
        
        # Override Options
        st.write("##### ⚙️ Custom Expense Overrides (Optional)")
        override_exp = st.checkbox("Override Target Monthly Expenses")
        
        targ_costs = col_indices[targ_country]
        custom_rent = None
        custom_living = None
        
        if override_exp:
            custom_rent = st.number_input(
                "Target Monthly Rent (USD):",
                min_value=0,
                max_value=8000,
                value=int(targ_costs["monthly_rent_1bed"])
            )
            custom_living = st.number_input(
                "Target Monthly Other Costs (USD):",
                min_value=0,
                max_value=5000,
                value=int(targ_costs["monthly_living_ex_rent"])
            )
            
        submit_btn = st.form_submit_button("Analyze Relocation Offer")

with col_right:
    st.markdown("#### 📊 Analysis & Recommendation")
    
    # Calculate relocation output
    res = evaluate_relocation_offer(
        current_country=curr_country,
        current_gross_usd=curr_gross,
        target_country=targ_country,
        offer_gross_usd=targ_gross,
        custom_rent_usd=custom_rent,
        custom_living_usd=custom_living
    )
    
    # Render scorecard title colored appropriately
    status_colors = {
        "Highly Recommended": "#00e676",
        "Recommended": "#00f2fe",
        "Neutral Transfer": "#ff9100",
        "Not Recommended (Financial Downgrade)": "#ff1744",
        "Not Recommended (Financial Deficit)": "#ff1744"
    }
    card_color = status_colors.get(res["status"], "#8892b0")
    
    st.markdown(f"""
        <div style="background: rgba(17, 25, 40, 0.75); border: 2px solid {card_color}; 
                    border-radius: 12px; padding: 20px; text-align: center; margin-bottom: 20px;">
            <div style="color:#8892b0; font-size:0.85rem; text-transform:uppercase; letter-spacing:1px; font-weight:600;">Relocation Rating</div>
            <div style="font-size:2rem; font-weight:800; color:{card_color}; margin: 8px 0px;">{res['status']}</div>
            <p style="color:#ffffff; font-size:1.05rem; line-height:1.6; margin-bottom:0px;">
                {res['description']}
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Side-by-side data blocks
    col_curr_data, col_targ_data = st.columns(2)
    
    with col_curr_data:
        st.markdown(f"""
            <div class="card-container" style="border-left: 3px solid #8892b0;">
                <div style="font-weight:bold; font-size:1.1rem; color:#ffffff; margin-bottom:10px;">Current setup</div>
                <p style="font-size:0.9rem; margin-bottom:4px;"><strong>Gross annual:</strong> ${curr_gross:,.0f} USD</p>
                <p style="font-size:0.9rem; margin-bottom:4px;"><strong>Net monthly:</strong> ${res['current_net_monthly']:,.0f} USD</p>
                <p style="font-size:0.9rem; margin-bottom:4px;"><strong>Living costs:</strong> -${res['current_expenses']:,.0f} USD</p>
                <div style="border-top: 1px solid rgba(255,255,255,0.08); margin-top:8px; padding-top:8px;">
                    <span style="font-size:0.8rem; color:#8892b0; display:block;">Monthly Savings</span>
                    <strong style="font-size:1.15rem; color:#ffffff;">${res['current_savings']:,.0f} USD</strong>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
    with col_targ_data:
        st.markdown(f"""
            <div class="card-container" style="border-left: 3px solid {card_color};">
                <div style="font-weight:bold; font-size:1.1rem; color:{card_color}; margin-bottom:10px;">Offer setup</div>
                <p style="font-size:0.9rem; margin-bottom:4px;"><strong>Gross annual:</strong> ${targ_gross:,.0f} USD</p>
                <p style="font-size:0.9rem; margin-bottom:4px;"><strong>Net monthly:</strong> ${res['target_net_monthly']:,.0f} USD</p>
                <p style="font-size:0.9rem; margin-bottom:4px;"><strong>Living costs:</strong> -${res['target_expenses']:,.0f} USD</p>
                <div style="border-top: 1px solid rgba(255,255,255,0.08); margin-top:8px; padding-top:8px;">
                    <span style="font-size:0.8rem; color:#8892b0; display:block;">Monthly Savings</span>
                    <strong style="font-size:1.15rem; color:{card_color};">${res['target_savings']:,.0f} USD</strong>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
    st.markdown("##### 📊 Monthly Savings Comparison")
    
    # Bar Chart Visualizer
    categories = ['Net Monthly Income', 'Expenses (Rent + Living)', 'Monthly Savings']
    
    fig_compare = go.Figure(data=[
        go.Bar(name='Current Setup', x=categories, y=[res['current_net_monthly'], res['current_expenses'], res['current_savings']], marker_color='#8892b0'),
        go.Bar(name='Target Offer', x=categories, y=[res['target_net_monthly'], res['target_expenses'], res['target_savings']], marker_color=card_color)
    ])
    fig_compare.update_layout(
        barmode='group',
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#ffffff",
        height=260,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Amount (USD)")
    )
    st.plotly_chart(fig_compare, use_container_width=True)
