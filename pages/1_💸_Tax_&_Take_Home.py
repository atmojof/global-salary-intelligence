import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os
import sys

# Add directory to path to allow importing utils correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.styles import apply_custom_css, kpi_card
from utils.salary_engine import get_global_salary_data, get_cost_of_living_indices, calculate_net_pay, COUNTRIES

apply_custom_css()

st.markdown('<div class="gradient-header">Take-Home Pay & Local Deductions</div>', unsafe_allow_html=True)
st.write(
    "Analyze progressive local taxes, social contributions, and standard living costs "
    "to compute your net discretionary savings potential."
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

# 1. Sidebar Configs
st.sidebar.markdown("### ⚙️ Salary Parameters")
selected_country = st.sidebar.selectbox("Select Country Hub:", options=list(COUNTRIES.keys()))

# Set initial gross salary based on the country's median software engineer salary
median_se_sal = df_salaries[
    (df_salaries["country"] == selected_country) & 
    (df_salaries["role"] == "Software Engineer")
]["median_salary"].values[0]

gross_salary = st.sidebar.slider(
    "Gross Annual Salary (USD):",
    min_value=10000,
    max_value=300000,
    value=int(median_se_sal),
    step=5000
)

col_data = col_indices[selected_country]

st.sidebar.markdown("### 🏠 Cost Adjustments")
monthly_rent = st.sidebar.slider(
    "Monthly Rent (USD):",
    min_value=0,
    max_value=6000,
    value=int(col_data["monthly_rent_1bed"]),
    step=100
)

monthly_living = st.sidebar.slider(
    "Monthly Living Costs (USD):",
    min_value=0,
    max_value=4000,
    value=int(col_data["monthly_living_ex_rent"]),
    step=50
)

# 2. Run Calculations
net_annual = calculate_net_pay(gross_salary, selected_country)
net_monthly = net_annual / 12.0

tax_annual = gross_salary - net_annual
tax_monthly = tax_annual / 12.0

monthly_rent_annual = monthly_rent * 12.0
monthly_living_annual = monthly_living * 12.0

discretionary_monthly = net_monthly - (monthly_rent + monthly_living)
discretionary_annual = discretionary_monthly * 12.0

# 3. Render KPIs
col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
with col_kpi1:
    kpi_card("Gross Income", f"${gross_salary:,.0f} /yr", "Before Taxes")
with col_kpi2:
    kpi_card("Total Tax Deductions", f"${tax_annual:,.0f} /yr", f"{(tax_annual/gross_salary*100):.1f}% Effective Tax", status="negative")
with col_kpi3:
    kpi_card("Net Take-Home", f"${net_monthly:,.0f} /mo", f"${net_annual:,.0f} Annual Net")
with col_kpi4:
    delta_lbl = "Net Savings" if discretionary_monthly >= 0 else "Net Deficit"
    kpi_card(
        "Discretionary Savings", 
        f"${discretionary_monthly:,.0f} /mo", 
        delta_lbl, 
        status="positive" if discretionary_monthly >= 0 else "negative"
    )

st.markdown("---")

# 4. Chart Layouts
col_chart, col_brackets = st.columns([3, 2])

with col_chart:
    st.markdown("#### 🍩 Annual Income Allocation Breakdown")
    
    # Calculate sizes
    deductions_val = tax_annual
    rent_val = min(net_annual, monthly_rent_annual)
    remaining_net = net_annual - rent_val
    living_val = min(remaining_net, monthly_living_annual)
    savings_val = remaining_net - living_val
    
    # If savings_val is negative, it means we are in deficit
    if savings_val < 0:
        savings_val = 0
        
    labels = ['Taxes & Social Levies', 'Rent Costs', 'Living Expenses', 'Net Savings']
    values = [deductions_val, rent_val, living_val, savings_val]
    colors = ['#ff1744', '#ff9100', '#a18cd1', '#00e676']
    
    # Check if there is a deficit
    deficit_val = (monthly_rent_annual + monthly_living_annual + tax_annual) - gross_salary
    if deficit_val > 0:
        labels.append('Budget Deficit')
        values.append(deficit_val)
        colors.append('#333333')
        
    fig_pie = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.4,
        marker=dict(colors=colors, line=dict(color='#0e1117', width=2)),
        textinfo='percent+label',
        hoverinfo='label+value'
    )])
    
    fig_pie.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#ffffff",
        showlegend=False,
        height=380,
        margin=dict(l=10, r=10, t=10, b=10)
    )
    st.plotly_chart(fig_pie, use_container_width=True)
    
with col_brackets:
    st.markdown("#### 📑 Progressive Tax System Overview")
    st.write(f"Standard marginal progressive tax brackets implemented for **{selected_country}**:")
    
    # Render static table of tax brackets for selected country
    if selected_country == "Singapore":
        brackets_data = {
            "SGD Bracket Range": ["First S$20,000", "S$20,000 - S$30,000", "S$30,000 - S$40,000", "S$40,000 - S$80,000", "S$80,000 - S$120,000", "S$120,000 - S$160,000", "S$160,000 - S$200,000", "Above S$200,000"],
            "Marginal Rate": ["0.0%", "2.0%", "3.5%", "7.0%", "11.5%", "15.0%", "18.0%", "20.0%"]
        }
    elif selected_country.startswith("United States"):
        brackets_data = {
            "USD Bracket Range (Combined)": ["First $15,000", "$15,000 - $50,000", "$50,000 - $100,000", "$100,000 - $200,000", "Above $200,000"],
            "Marginal Rate": ["10.0%", "18% - 20%", "26% - 28%", "34% - 36%", "40% - 42%"]
        }
    elif selected_country == "Indonesia (Jakarta)":
        brackets_data = {
            "IDR Bracket Range": ["First Rp 60 Million", "Rp 60 Million - Rp 250 Million", "Rp 250 Million - Rp 500 Million", "Rp 500 Million - Rp 5 Billion", "Above Rp 5 Billion"],
            "Marginal Rate": ["5.0%", "15.0%", "25.0%", "30.0%", "35.0%"]
        }
    elif selected_country == "Germany (Berlin)":
        brackets_data = {
            "EUR Bracket Range": ["First €11,600", "€11,600 - €66,760", "€66,760 - €277,825", "Above €277,825"],
            "Marginal Rate": ["0.0%", "Progressive 14% - 42%", "42.0%", "45.0%"]
        }
    elif selected_country == "United Kingdom (London)":
        brackets_data = {
            "GBP Bracket Range": ["First £12,570", "£12,570 - £50,270", "£50,270 - £125,140", "Above £125,140"],
            "Marginal Rate": ["0.0%", "20.0%", "40.0%", "45.0%"]
        }
    else: # Japan
        brackets_data = {
            "JPY Bracket Range (Combined)": ["First ¥1.95M", "¥1.95M - ¥3.3M", "¥3.3M - ¥6.95M", "¥6.95M - ¥9M", "¥9M - ¥18M", "¥18M - ¥40M", "Above ¥40M"],
            "Marginal Rate": ["15.0%", "20.0%", "30.0%", "33.0%", "43.0%", "50.0%", "55.0%"]
        }
        
    df_b = pd.DataFrame(brackets_data)
    st.table(df_b)
    
    st.caption("ℹ️ Rates represent combined estimations including Federal Income Taxes, local municipal resident taxes, and primary healthcare/social insurance offsets where applicable.")
