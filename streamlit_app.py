#!/usr/bin/env python3
"""
Streamlit + MySQL: Economic Complexity demo.

Lukee datan taulusta streamlit_db.eci_measurements,
jossa sarakkeet mm:
  country_iso3_code, year, eci_sitc, eci_rank_sitc
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import mysql.connector


st.markdown(
    '<a href="/" style="text-decoration:none;">'
    '<button style="padding:8px 16px; border:none; border-radius:6px; '
    'background-color:#1e293b; color:white; cursor:pointer;">⬅ Back to Home</button>'
    '</a>',
    unsafe_allow_html=True
)

st.write("---")


st.markdown(
    """
### Dataset Overview

This page shows data from “Growth Projections and Complexity Rankings,” produced by Harvard’s Growth Lab. The dataset includes annual country rankings based on the Economic Complexity Index and projected economic growth for the next ten-year period.

Economic complexity reflects the amount of productive knowledge a country has, estimated through the diversity and sophistication of the products it exports. Countries that have more complexity than their income level would suggest are expected to grow faster. Countries that are wealthier than their complexity level indicates tend to grow more slowly.

This page provides a clear view of these relationships by summarizing projections, ranking countries, and showing how complexity and future growth align.
"""
)
st.write("---")




def get_connection():
    """Open a MySQL connection using streamlit_user."""
    return mysql.connector.connect(
        host="localhost",
        user="streamlit_user",
        password="xxxx",
        database="streamlit_db",
    )


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load ECI data from MySQL into a pandas DataFrame."""
    conn = get_connection()
    try:
        query = """
            SELECT
                country_iso3_code,
                year,
                eci_sitc,
                eci_rank_sitc
            FROM eci_measurements
            WHERE eci_sitc IS NOT NULL
            ORDER BY country_iso3_code, year;
        """
        df = pd.read_sql(query, conn)
    finally:
        conn.close()
    return df


def main():
    st.title("Economic Complexity Analysis (MySQL)")

    df = load_data()

    if df.empty:
        st.warning("No data available in the database.")
        return

    countries = df["country_iso3_code"].unique()
    country = st.selectbox("Choose a country:", countries)

    country_df = df[df["country_iso3_code"] == country]

    st.subheader(f"ECI (SITC) trend – {country}")
    fig1 = px.line(
        country_df,
        x="year",
        y="eci_sitc",
        markers=True,
        title=f"ECI (SITC) over time – {country}",
    )
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader(f"ECI ranking trend – {country}")
    fig2 = px.line(
        country_df,
        x="year",
        y="eci_rank_sitc",
        markers=True,
        title=f"ECI ranking (lower = better) – {country}",
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Raw data")
    st.dataframe(country_df, use_container_width=True)


if __name__ == "__main__":
    main()

