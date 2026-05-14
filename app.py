import streamlit as st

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