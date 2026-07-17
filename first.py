import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# 1. PAGE CONFIGURATION
st.set_page_config(
    page_title="Sales & Revenue Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# 2. GENERATE MOCK DATASET (For Demonstration)
@st.cache_data
def generate_data():
    np.random.seed(42)
    start_date = datetime(2025, 1, 1)
    date_list = [start_date + timedelta(days=x) for x in range(365)]
    
    regions = ['North', 'South', 'East', 'West']
    categories = ['Electronics', 'Furniture', 'Clothing', 'Office Supplies']
    
    data = []
    for date in date_list:
        # Simulate multiple transactions per day
        for _ in range(np.random.randint(5, 15)):
            region = np.random.choice(regions)
            category = np.random.choice(categories)
            units = int(np.random.randint(1, 10))
            
            # Setting base prices per category
            base_price = {'Electronics': 300, 'Furniture': 150, 'Clothing': 45, 'Office Supplies': 15}[category]
            revenue = units * base_price * np.random.uniform(0.8, 1.2)
            margin = {'Electronics': 0.15, 'Furniture': 0.20, 'Clothing': 0.40, 'Office Supplies': 0.50}[category]
            profit = revenue * margin
            
            data.append([date, region, category, units, round(revenue, 2), round(profit, 2)])
            
    df = pd.DataFrame(data, columns=['Date', 'Region', 'Category', 'Units Sold', 'Revenue', 'Profit'])
    return df

df = generate_data()

# 3. SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

# Date Filter
min_date = df['Date'].min().to_pydatetime()
max_date = df['Date'].max().to_pydatetime()
start_filter, end_filter = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Region Filter
all_regions = sorted(df['Region'].unique())
selected_regions = st.sidebar.multiselect("Select Regions", all_regions, default=all_regions)

# Category Filter
all_categories = sorted(df['Category'].unique())
selected_categories = st.sidebar.multiselect("Select Categories", all_categories, default=all_categories)

# Apply Filters to Dataset
filtered_df = df[
    (df['Date'].dt.date >= start_filter) & 
    (df['Date'].dt.date <= end_filter) &
    (df['Region'].isin(selected_regions)) &
    (df['Category'].isin(selected_categories))
]

# 4. MAIN INTERFACE
st.title("📊 Sales & Revenue Analysis Dashboard")
st.markdown("A dynamic data analytics tool for tracking core business performance.")
st.markdown("---")

# 5. KPI SUMMARY CARDS
if not filtered_df.empty:
    total_revenue = filtered_df['Revenue'].sum()
    total_profit = filtered_df['Profit'].sum()
    total_units = filtered_df['Units Sold'].sum()
    margin_rate = (total_profit / total_revenue) * 100 if total_revenue > 0 else 0

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric(label="Total Revenue", value=f"${total_revenue:,.2f}")
    kpi2.metric(label="Total Profit", value=f"${total_profit:,.2f}")
    kpi3.metric(label="Units Sold", value=f"{total_units:,}")
    kpi4.metric(label="Avg. Profit Margin", value=f"{margin_rate:.1f}%")
else:
    st.warning("No data available for the selected filters.")
    st.stop()

st.markdown("---")

# 6. VISUALIZATIONS
col1, col2 = st.columns(2)

with col1:
    st.subheader("Monthly Revenue & Profit Trends")
    # Resample and aggregate data monthly
    monthly_df = filtered_df.set_index('Date').resample('M').sum().reset_index()
    
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(x=monthly_df['Date'], y=monthly_df['Revenue'], name='Revenue', mode='lines+markers', line=dict(color='#1f77b4', width=3)))
    fig_trend.add_trace(go.Scatter(x=monthly_df['Date'], y=monthly_df['Profit'], name='Profit', mode='lines+markers', line=dict(color='#2ca02c', width=3)))
    
    fig_trend.update_layout(xaxis_title="Timeline", yaxis_title="Amount ($)", margin=dict(l=20, r=20, t=20, b=20), legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig_trend, use_container_width=True)

with col2:
    st.subheader("Revenue Contribution by Category")
    cat_df = filtered_df.groupby('Category')['Revenue'].sum().reset_index()
    fig_pie = px.pie(cat_df, values='Revenue', names='Category', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    fig_pie.update_layout(margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_pie, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    st.subheader("Regional Performance Breakdown")
    region_df = filtered_df.groupby('Region')[['Revenue', 'Profit']].sum().reset_index()
    fig_bar = px.bar(region_df, x='Region', y=['Revenue', 'Profit'], barmode='group', color_discrete_map={'Revenue': '#1f77b4', 'Profit': '#2ca02c'})
    fig_bar.update_layout(xaxis_title="Region", yaxis_title="Amount ($)", margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_bar, use_container_width=True)

with col4:
    st.subheader("Detailed Data Preview")
    st.dataframe(filtered_df.sort_values(by='Date', ascending=False).head(100), use_container_width=True, height=300)