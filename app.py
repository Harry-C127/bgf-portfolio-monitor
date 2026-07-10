import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="BGF Portfolio Monitor", layout="wide")

st.title("BGF Portfolio Health Monitor")
st.write("Real-time health monitoring for BGF's portfolio companies using Companies House data")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("data/bgf_health_scores.csv")
    return df

df = load_data()

# ── SIDEBAR FILTERS ──────────────────────────────────────
st.sidebar.header("Filters")

sectors = ["All"] + sorted(df['bgf_sector'].dropna().unique().tolist())
selected_sector = st.sidebar.selectbox("Sector", sectors)

locations = ["All"] + sorted(df['bgf_location'].dropna().unique().tolist())
selected_location = st.sidebar.selectbox("Location", locations)

risk_levels = ["All", "High", "Medium", "Low"]
selected_risk = st.sidebar.selectbox("Risk Level", risk_levels)

# Apply filters
filtered = df.copy()
if selected_sector != "All":
    filtered = filtered[filtered['bgf_sector'] == selected_sector]
if selected_location != "All":
    filtered = filtered[filtered['bgf_location'] == selected_location]
if selected_risk != "All":
    filtered = filtered[filtered['risk_category'] == selected_risk]

# ── TOP METRICS ───────────────────────────────────────────
st.subheader("Portfolio Overview")
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Companies", len(filtered))
col2.metric("Low Risk", len(filtered[filtered['risk_category'] == 'Low']),
            delta=None)
col3.metric("Medium Risk", len(filtered[filtered['risk_category'] == 'Medium']))
col4.metric("High Risk", len(filtered[filtered['risk_category'] == 'High']))
col5.metric("Avg Health Score", f"{filtered['health_score'].mean():.0f}/100")

st.divider()

# ── CHARTS ────────────────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Risk Distribution")
    risk_counts = filtered['risk_category'].value_counts()
    colors = {'Low': '#2ecc71', 'Medium': '#f39c12', 'High': '#e74c3c'}
    fig_pie = px.pie(
        values=risk_counts.values,
        names=risk_counts.index,
        color=risk_counts.index,
        color_discrete_map=colors
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    st.subheader("Companies by Sector")
    sector_counts = filtered['bgf_sector'].value_counts().head(10)
    fig_bar = px.bar(
        x=sector_counts.values,
        y=sector_counts.index,
        orientation='h',
        color=sector_counts.values,
        color_continuous_scale='blues'
    )
    fig_bar.update_layout(showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig_bar, use_container_width=True)

# ── HEALTH SCORE DISTRIBUTION ─────────────────────────────
st.subheader("Health Score Distribution")
fig_hist = px.histogram(
    filtered,
    x='health_score',
    nbins=20,
    color='risk_category',
    color_discrete_map=colors,
    labels={'health_score': 'Health Score', 'count': 'Number of Companies'}
)
st.plotly_chart(fig_hist, use_container_width=True)

# ── REGIONAL MAP ──────────────────────────────────────────
st.subheader("Portfolio by Region")
region_counts = filtered['bgf_location'].value_counts()
fig_region = px.bar(
    x=region_counts.index,
    y=region_counts.values,
    color=region_counts.values,
    color_continuous_scale='blues',
    labels={'x': 'Region', 'y': 'Number of Companies'}
)
fig_region.update_layout(coloraxis_showscale=False)
st.plotly_chart(fig_region, use_container_width=True)

st.divider()

# ── ALERTS TABLE ──────────────────────────────────────────
st.subheader("🚨 Companies Requiring Attention")
high_risk = filtered[filtered['risk_category'] == 'High'].sort_values('health_score')

if len(high_risk) > 0:
    st.dataframe(
        high_risk[['bgf_name', 'bgf_sector', 'bgf_location', 
                   'health_score', 'company_status', 'flags']].rename(columns={
            'bgf_name': 'Company',
            'bgf_sector': 'Sector',
            'bgf_location': 'Location',
            'health_score': 'Health Score',
            'company_status': 'Status',
            'flags': 'Issues'
        }),
        use_container_width=True,
        hide_index=True
    )
else:
    st.success("No high risk companies in current selection!")

# ── FULL PORTFOLIO TABLE ──────────────────────────────────
st.divider()
st.subheader("Full Portfolio")

search = st.text_input("Search company name:")
display_df = filtered.copy()
if search:
    display_df = display_df[display_df['bgf_name'].str.contains(search, case=False, na=False)]

def colour_risk(val):
    if val == 'High':
        return 'background-color: #ffcccc'
    elif val == 'Medium':
        return 'background-color: #fff3cc'
    else:
        return 'background-color: #ccffcc'



st.dataframe(
    display_df[['bgf_name', 'bgf_sector', 'bgf_location', 
                'health_score', 'risk_category', 'company_status', 'flags']].rename(columns={
        'bgf_name': 'Company',
        'bgf_sector': 'Sector', 
        'bgf_location': 'Location',
        'health_score': 'Score',
        'risk_category': 'Risk',
        'company_status': 'Status',
        'flags': 'Issues'
    }),
    use_container_width=True,
    hide_index=True,
    column_config={
        "Issues": st.column_config.TextColumn(
            "Issues",
            width="large",
        ),
        "Score": st.column_config.NumberColumn(
            "Score",
            format="%d/100",
        ),
        "Risk": st.column_config.TextColumn(
            "Risk",
            width="small",
        ),
        "Company": st.column_config.TextColumn(
            "Company",
            width="medium",
        ),
    }
)

st.divider()
st.subheader("📄 Annual Report Deep Dive")
st.write("Select a company to analyse their latest annual report using AI")

selected = st.selectbox(
    "Select company for RAG analysis:",
    df[df['risk_category'].isin(['High', 'Medium'])]['bgf_name'].tolist()
)

if st.button("Load Annual Report"):
    st.info("This feature requires OCR processing — may take 10-15 minutes on first load")
    st.write("Feature coming soon — RAG pipeline integrated in next version")