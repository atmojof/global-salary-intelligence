import streamlit as st
import pandas as pd
import numpy as np
import os
import sys
import plotly.graph_objects as go
import plotly.express as px

# Add directory to path to allow importing utils correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.styles import apply_custom_css, kpi_card
from utils.salary_engine import get_global_salary_data, get_cost_of_living_indices, COUNTRIES, ROLES

# 1. Config Page
st.set_page_config(
    page_title="Global Salary Intelligence",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Apply styling
apply_custom_css()

# 3. Main header
st.markdown('<div class="gradient-header">Global Salary & Purchasing Power Parity</div>', unsafe_allow_html=True)
st.write(
    "Map international tech compensation scales, evaluate local purchasing power, and compare "
    "living cost adjustments across key global tech hubs. Navigate using the sidebar."
)

# Sidebar profile details
st.sidebar.markdown("### 👤 Candidate Profile")
st.sidebar.markdown("**Name:** FIRMAN")
st.sidebar.markdown("**Role:** Analytics Engineer / Data Scientist")
st.sidebar.markdown("[GitHub Profile](https://github.com/atmojof)")

# Load data
df_salaries = get_global_salary_data()
col_indices = get_cost_of_living_indices()

# Store in session state for other subpages
st.session_state["df_salaries"] = df_salaries
st.session_state["col_indices"] = col_indices

# 4. Sidebar Controls
st.sidebar.markdown("### 🛠️ Configuration")
selected_role = st.sidebar.selectbox("Select Tech Role:", options=ROLES, index=0)
display_currency = st.sidebar.radio("Display Salaries In:", ["USD ($)", "Local Currency"])

# Currency formatting helper
def format_currency(amount: float, country: str, use_local: bool) -> str:
    if not use_local:
        return f"${amount:,.0f}"
    
    currency_meta = COUNTRIES[country]
    local_amount = amount * currency_meta["usd_rate"]
    symbol = currency_meta["currency"]
    
    if symbol == "IDR":
        return f"Rp {local_amount/1e6:.1f}M"
    elif symbol == "JPY":
        return f"¥{local_amount/1e6:.1f}M"
    elif symbol == "EUR":
        return f"€{local_amount:,.0f}"
    elif symbol == "GBP":
        return f"£{local_amount:,.0f}"
    elif symbol == "SGD":
        return f"S${local_amount:,.0f}"
    else:
        return f"${local_amount:,.0f}"

# Filter base role data
df_role = df_salaries[df_salaries["role"] == selected_role].copy()

# Add Cost of Living details
df_role["col_index"] = df_role["country"].map(lambda x: col_indices[x]["col_index"])
df_role["rent_index"] = df_role["country"].map(lambda x: col_indices[x]["rent_index"])
df_role["ppp_index"] = df_role["country"].map(lambda x: col_indices[x]["ppp_index"])
df_role["rent_cost"] = df_role["country"].map(lambda x: col_indices[x]["monthly_rent_1bed"])
df_role["living_cost"] = df_role["country"].map(lambda x: col_indices[x]["monthly_living_ex_rent"])

# 5. Render Top KPIs
st.markdown(f'<div class="gradient-subheader">{selected_role} Global Overview</div>', unsafe_allow_html=True)

# Find max, min, avg
idx_max = df_role["median_salary"].idxmax()
idx_min = df_role["median_salary"].idxmin()
max_row = df_role.loc[idx_max]
min_row = df_role.loc[idx_min]
avg_salary = df_role["median_salary"].mean()

col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
with col_kpi1:
    kpi_card(
        "Highest Base Salary", 
        format_currency(max_row["median_salary"], max_row["country"], display_currency == "Local Currency"), 
        max_row["country"],
        status="positive"
    )
with col_kpi2:
    kpi_card(
        "Global Average Salary", 
        f"${avg_salary:,.0f} USD", 
        "Across All Hubs",
        status="neutral"
    )
with col_kpi3:
    kpi_card(
        "Lowest Base Salary", 
        format_currency(min_row["median_salary"], min_row["country"], display_currency == "Local Currency"), 
        min_row["country"],
        status="negative"
    )

st.markdown("---")

# 6. Main Dashboard Charts
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("#### 📊 Median Gross Salaries (USD)")
    
    # Sort for cleaner plot
    df_plot_sal = df_role.sort_values(by="median_salary", ascending=True)
    
    fig_bar = go.Figure(go.Bar(
        x=df_plot_sal["median_salary"],
        y=df_plot_sal["country"],
        orientation='h',
        marker_color="rgba(142, 45, 226, 0.85)",
        marker_line=dict(color="#8e2de2", width=1),
        hovertemplate="Country: %{y}<br>Salary: $%{x:,.0f} USD<extra></extra>"
    ))
    fig_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#ffffff",
        height=380,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Gross Annual Salary (USD)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    st.markdown("#### 🎯 Salary vs. Cost of Living Index")
    st.write("NYC is set as the index base of 100. Points above the dashed line pay higher relative to living costs.")
    
    # Calculate relative salary index (relative to New York salary)
    ny_salary = df_role[df_role["country"] == "United States (New York)"]["median_salary"].values[0]
    df_role["salary_index"] = (df_role["median_salary"] / ny_salary) * 100
    
    fig_scatter = px.scatter(
        df_role,
        x="col_index",
        y="salary_index",
        text="country",
        labels={"col_index": "Cost of Living Index (NYC = 100)", "salary_index": "Relative Salary Index (NYC = 100)"},
        hover_data=["median_salary"]
    )
    
    fig_scatter.update_traces(
        marker=dict(size=14, color="#a18cd1", line=dict(color="#8e2de2", width=2)),
        textposition="top center",
        hovertemplate="<b>%{text}</b><br>Salary Index: %{y:.1f}<br>CoL Index: %{x:.1f}<extra></extra>"
    )
    
    # Add diagonal helper line (y=x) representing parity
    max_val = max(df_role["col_index"].max(), df_role["salary_index"].max()) + 10
    fig_scatter.add_shape(
        type="line",
        x0=0, y0=0, x1=max_val, y1=max_val,
        line=dict(color="rgba(255, 255, 255, 0.2)", width=2, dash="dash")
    )
    
    fig_scatter.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#ffffff",
        height=380,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", range=[0, max_val]),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", range=[0, max_val])
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("---")
st.markdown("""
### 🎯 Highlights
* **Relative Salary Index**: Normalizes dollar compensation relative to the New York standard to identify locations offering better purchasing power margins.
* **Exchange Conversions**: Supports real-time conversions to local currencies (SGD, EUR, IDR, JPY, GBP) using static exchange ratios.
* **State Preservation**: Saves active profiles in Streamlit's `st.session_state` cache.
""")
