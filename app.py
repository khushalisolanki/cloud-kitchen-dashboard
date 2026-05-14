## app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Cloud Kitchen Dashboard",
    layout="wide"
)

# -------------------------------------------------
# Caching for Performance Optimization
# -------------------------------------------------

@st.cache_data

def load_data():

    raw_df = pd.read_excel(r"D:\Khushali\KS\Project\Cloud Kitchen Dashboard\data\Kittchen PNL Data.xlsx", header=None)

    raw_df.columns = raw_df.iloc[1]
    raw_df = raw_df[2:].reset_index(drop=True)

    raw_df.columns = [
        str(col).strip().replace(" ", "_")
        for col in raw_df.columns
    ]

    numeric_cols = [
        'ORDER_COUNT',
        'CART_SALES',
        'DISCOUNT',
        'NET_REVENUE',
        'IDEAL_FOOD_COST',
        'GROSS_MARGIN',
        'KITCHEN_EBITDA',
        'VARIANCE'
    ]

    for col in numeric_cols:
        raw_df[col] = pd.to_numeric(raw_df[col], errors='coerce')

    raw_df['MONTH'] = pd.to_datetime(raw_df['MONTH'], format='%b-%Y')

    raw_df['GM_PERCENT'] = (
        raw_df['GROSS_MARGIN'] / raw_df['NET_REVENUE']
    ) * 100

    raw_df['CM'] = raw_df['GROSS_MARGIN'] - raw_df['IDEAL_FOOD_COST']

    raw_df['CM_PERCENT'] = (
        raw_df['CM'] / raw_df['NET_REVENUE']
    ) * 100

    raw_df['EBITDA_PERCENT'] = (
        raw_df['KITCHEN_EBITDA'] / raw_df['NET_REVENUE']
    ) * 100

    revenue_bins = [0,1000000,2000000,3000000,4000000,5000000,np.inf]

    revenue_labels = [
        '0-10L',
        '10L-20L',
        '20L-30L',
        '30L-40L',
        '40L-50L',
        '50L+'
    ]

    raw_df['REVENUE_BUCKET'] = pd.cut(
        raw_df['NET_REVENUE'],
        bins=revenue_bins,
        labels=revenue_labels
    )

    variance_bins = [0,10000,20000,30000,50000,np.inf]

    variance_labels = [
        '0-10K',
        '10K-20K',
        '20K-30K',
        '30K-50K',
        '50K+'
    ]

    raw_df['VARIANCE_BUCKET'] = pd.cut(
        raw_df['VARIANCE'],
        bins=variance_bins,
        labels=variance_labels
    )

    return raw_df


# -------------------------------------------------
# Load Data
# -------------------------------------------------


df = load_data()

st.title("Cloud Kitchen PNL Dashboard")

# -------------------------------------------------
# Sidebar Filters
# -------------------------------------------------

st.sidebar.header("Filters")

selected_store = st.sidebar.multiselect(
    "Select Store",
    options=df['STORE'].unique(),
    default=df['STORE'].unique()
)

selected_month = st.sidebar.multiselect(
    "Select Month",
    options=df['MONTH'].dt.strftime('%b-%Y').unique(),
    default=df['MONTH'].dt.strftime('%b-%Y').unique()
)

selected_revenue = st.sidebar.multiselect(
    "Revenue Cohort",
    options=df['REVENUE_COHORT'].dropna().unique(),
    default=df['REVENUE_COHORT'].dropna().unique()
)

filtered_df = df[
    (df['STORE'].isin(selected_store)) &
    (df['MONTH'].dt.strftime('%b-%Y').isin(selected_month)) &
    (df['REVENUE_COHORT'].isin(selected_revenue))
]

# -------------------------------------------------
# KPI Cards
# -------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"₹ {filtered_df['NET_REVENUE'].sum()/100000:.2f} L"
)

col2.metric(
    "Total EBITDA",
    f"₹ {filtered_df['KITCHEN_EBITDA'].sum()/100000:.2f} L"
)

col3.metric(
    "Avg GM%",
    f"{filtered_df['GM_PERCENT'].mean():.2f}%"
)

col4.metric(
    "Avg CM%",
    f"{filtered_df['CM_PERCENT'].mean():.2f}%"
)

# -------------------------------------------------
# Dashboard 1 — Kitchen Level PNL
# -------------------------------------------------

st.header("Dashboard 1 — Kitchen Level PNL")

fig1 = px.bar(
    filtered_df,
    x='STORE',
    y='NET_REVENUE',
    color='CITY',
    title='Revenue by Store'
)

st.plotly_chart(fig1, use_container_width=True)

fig2 = px.line(
    filtered_df,
    x='MONTH',
    y='KITCHEN_EBITDA',
    color='STORE',
    title='Monthly EBITDA Trend'
)

st.plotly_chart(fig2, use_container_width=True)

# -------------------------------------------------
# Dashboard 2 — Variance Level PNL
# -------------------------------------------------

st.header("Dashboard 2 — Variance Analysis")

variance_filter = st.selectbox(
    "Select Variance Bucket",
    filtered_df['VARIANCE_BUCKET'].dropna().unique()
)

variance_df = filtered_df[
    filtered_df['VARIANCE_BUCKET'] == variance_filter
]

# -------------------------------------------------
# Sub Dashboard 1
# -------------------------------------------------

st.subheader("Average Variance % by Revenue Bucket")

summary_df = variance_df.groupby('REVENUE_BUCKET').agg({
    'VARIANCE':'mean'
}).reset_index()

fig3 = px.bar(
    summary_df,
    x='REVENUE_BUCKET',
    y='VARIANCE',
    title='Average Variance by Revenue Bucket'
)

st.plotly_chart(fig3, use_container_width=True)

# -------------------------------------------------
# Sub Dashboard 2
# -------------------------------------------------

st.subheader("Store Count by Revenue Bucket & Month")

pivot_df = pd.pivot_table(
    variance_df,
    values='STORE',
    index='MONTH',
    columns='REVENUE_BUCKET',
    aggfunc='count'
)

st.dataframe(pivot_df)

fig4 = px.imshow(
    pivot_df,
    text_auto=True,
    aspect='auto',
    title='Store Count Heatmap'
)

st.plotly_chart(fig4, use_container_width=True)
