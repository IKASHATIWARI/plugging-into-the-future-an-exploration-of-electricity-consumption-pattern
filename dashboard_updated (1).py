
"""
INTERACTIVE DASHBOARD (UPDATED VERSION)
Electricity Consumption Analysis in India
Streamlit + Plotly Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import json
from pathlib import Path

# -----------------------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------------------
st.set_page_config(
    page_title="Electricity Consumption Dashboard",
    layout="wide"
)

# -----------------------------------------------------
# CUSTOM STYLING
# -----------------------------------------------------
st.markdown(
    """
    <style>
        .title-main {
            font-size: 40px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .section-title {
            font-size: 22px;
            font-weight: 600;
            margin-top: 10px;
        }
    </style>
    """, unsafe_allow_html=True
)

# -----------------------------------------------------
# DATA LOADING FUNCTIONS
# -----------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "electricity_consumption_enhanced.csv"
STATS_PATH = BASE_DIR / "analysis_statistics.json"


@st.cache_data
def load_data():
    """Load dataset"""
    df = pd.read_csv(DATA_PATH)
    df["Dates"] = pd.to_datetime(df["Dates"])
    return df


@st.cache_data
def load_stats():
    """Load statistics json"""
    with open(STATS_PATH, "r") as f:
        return json.load(f)


# -----------------------------------------------------
# UI COMPONENTS
# -----------------------------------------------------
def create_metric_cards(stats):
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Consumption 2019", f"{stats['total_2019']:,}")

    with col2:
        st.metric(
            "Total Consumption 2020",
            f"{stats['total_2020']:,}",
            delta=f"{stats['yoy_growth']}%"
        )

    with col3:
        st.metric(
            "Recovery Rate",
            f"{stats['recovery_rate']}%"
        )

    with col4:
        st.metric(
            "States Analysed",
            "33"
        )


def create_filters(df):
    st.sidebar.header("Filters")

    states = st.sidebar.multiselect(
        "Select States",
        sorted(df["States"].unique()),
        default=sorted(df["States"].unique())[:5]
    )

    regions = st.sidebar.multiselect(
        "Select Regions",
        sorted(df["Regions"].unique()),
        default=sorted(df["Regions"].unique())
    )

    years = st.sidebar.multiselect(
        "Select Years",
        sorted(df["Year"].unique()),
        default=sorted(df["Year"].unique())
    )

    return states, regions, years


def filter_data(df, states, regions, years):
    return df[
        (df["States"].isin(states)) &
        (df["Regions"].isin(regions)) &
        (df["Year"].isin(years))
    ]


# -----------------------------------------------------
# MAIN DASHBOARD
# -----------------------------------------------------
def main():

    st.markdown('<div class="title-main">Electricity Consumption Dashboard</div>', unsafe_allow_html=True)
    st.write("India Electricity Usage Analysis (2019–2020)")
    st.divider()

    df = load_data()
    stats = load_stats()

    states, regions, years = create_filters(df)
    filtered_df = filter_data(df, states, regions, years)

    st.markdown('<div class="section-title">Key Metrics</div>', unsafe_allow_html=True)
    create_metric_cards(stats)

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["Overview", "Regional", "Timeline", "Lockdown Impact", "Data Details"]
    )

    # -------------------------------------------------
    # TAB 1: OVERVIEW
    # -------------------------------------------------
    with tab1:

        col1, col2 = st.columns(2)

        with col1:
            yearly = filtered_df.groupby("Year")["Usage"].sum()

            fig = px.bar(
                x=yearly.index,
                y=yearly.values,
                labels={"x": "Year", "y": "Consumption"},
                title="Yearly Consumption"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            top_states = (
                filtered_df.groupby("States")["Usage"]
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )

            fig = px.bar(
                x=top_states.values,
                y=top_states.index,
                orientation="h",
                labels={"x": "Consumption", "y": "State"},
                title="Top 10 States"
            )

            st.plotly_chart(fig, use_container_width=True)

    # -------------------------------------------------
    # TAB 2: REGIONAL ANALYSIS
    # -------------------------------------------------
    with tab2:

        regional = filtered_df.groupby("Regions")["Usage"].sum()

        fig = px.bar(
            x=regional.index,
            y=regional.values,
            title="Consumption by Region",
            labels={"x": "Region", "y": "Consumption"}
        )

        st.plotly_chart(fig, use_container_width=True)

        regional_full = filtered_df.groupby("Region_Full")["Usage"].sum()

        fig = px.pie(
            values=regional_full.values,
            names=regional_full.index,
            title="Regional Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

    # -------------------------------------------------
    # TAB 3: TIMELINE
    # -------------------------------------------------
    with tab3:

        monthly = filtered_df.groupby(
            pd.Grouper(key="Dates", freq="M")
        )["Usage"].sum()

        fig = px.line(
            x=monthly.index,
            y=monthly.values,
            markers=True,
            title="Monthly Consumption Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

    # -------------------------------------------------
    # TAB 4: LOCKDOWN ANALYSIS
    # -------------------------------------------------
    with tab4:

        period = filtered_df.groupby("Period")["Usage"].sum()

        fig = px.bar(
            x=period.index,
            y=period.values,
            title="Consumption by Lockdown Period"
        )

        st.plotly_chart(fig, use_container_width=True)

        avg = filtered_df.groupby("Period")["Usage"].mean()

        fig = px.bar(
            x=avg.index,
            y=avg.values,
            title="Average Daily Usage by Period"
        )

        st.plotly_chart(fig, use_container_width=True)

    # -------------------------------------------------
    # TAB 5: DATA DETAILS
    # -------------------------------------------------
    with tab5:

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Records", len(filtered_df))

        with col2:
            st.metric("States", filtered_df["States"].nunique())

        with col3:
            st.metric("Average Usage", round(filtered_df["Usage"].mean(), 2))

        st.divider()

        st.dataframe(
            filtered_df.head(20),
            use_container_width=True
        )


if __name__ == "__main__":
    main()
