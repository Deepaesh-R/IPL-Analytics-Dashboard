import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# =============================
# Page Config
# =============================
st.set_page_config(
    page_title="IPL Analytics Dashboard",
    page_icon="🏏",
    layout="wide"
)

# =============================
# Load Data
# =============================
@st.cache_data
def load_data():
    match_df = pd.read_csv("E:/besant/python/IPL_project/Dataset/ipl_matches_2008_2022.csv")
    ball_df = pd.read_csv("E:/besant/python/IPL_project/Dataset/ipl_ball_by_ball_2008_2022.csv")

    # Convert date column
    match_df["match_date"] = pd.to_datetime(match_df["match_date"])

    return ball_df, match_df

ball_df, match_df = load_data()
print(ball_df.head())
print(match_df.head())

# =============================
# Sidebar Filters
# =============================
st.sidebar.header("🔍 Filters")

season = st.sidebar.multiselect(
    "Season",
    sorted(match_df["season"].unique()),
    default=sorted(match_df["season"].unique())
)

teams = st.sidebar.multiselect(
    "Teams",
    sorted(match_df["team1"].unique()),
    default=sorted(match_df["team1"].unique())
)

filtered_matches = match_df[
    (match_df["season"].isin(season)) &
    (
        match_df["team1"].isin(teams) |
        match_df["team2"].isin(teams)
    )
]
print(filtered_matches.shape)

filtered_ball = ball_df[
    ball_df["id"].isin(filtered_matches["id"])
]
print(filtered_ball.shape )
# =============================
# KPIs
# =============================
st.title("🏏 IPL Analytics Dashboard")

col1, col2, col3, col4 = st.columns(4)

total_matches = filtered_matches.shape[0]
total_runs = filtered_ball["total_run"].sum()
total_wickets = filtered_ball["iswicket_delivery"].sum()

# Avoid division error
total_balls = len(filtered_ball) if len(filtered_ball) > 0 else 1
strike_rate = round((filtered_ball["batsman_run"].sum() / total_balls) * 100, 2)

col1.metric("🏏 Matches", total_matches)
col2.metric("🎯 Total Runs", total_runs)
col3.metric("🔥 Total Wickets", total_wickets)
col4.metric("⚡ Strike Rate", strike_rate)

st.markdown("---")

# =============================
# Row 1 – Trends
# =============================
col1, col2 = st.columns(2)

with col1:
    st.subheader("📅 Matches per Season")
    season_matches = filtered_matches.groupby("season").size()

    fig, ax = plt.subplots()
    season_matches.plot(kind="bar", ax=ax)
    ax.set_title("Matches per Season")
    ax.set_ylabel("Matches")
    ax.grid(False)
    st.pyplot(fig)

with col2:
    st.subheader("⏱ Runs per Over")
    runs_over = filtered_ball.groupby("overs")["total_run"].sum()

    fig, ax = plt.subplots()
    runs_over.plot(ax=ax)
    ax.set_title("Runs per Over")
    ax.set_xlabel("Over")
    ax.set_ylabel("Runs")
    ax.grid(True)
    st.pyplot(fig)

# =============================
# Row 2 – Player Insights
# =============================
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏏 Top 10 Batsmen")

    top_batsmen = (
        filtered_ball.groupby("batter")["batsman_run"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots()
    top_batsmen.plot(kind="barh", ax=ax)
    ax.set_title("Top Batsmen")
    st.pyplot(fig)

with col2:
    st.subheader("🎯 Top 10 Bowlers")

    top_bowlers = (
        filtered_ball[filtered_ball["iswicket_delivery"] == 1]
        .groupby("bowler")
        .size()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots()
    top_bowlers.plot(kind="barh", ax=ax)
    ax.set_title("Top Bowlers")
    st.pyplot(fig)

# =============================
# Row 3 – Team Insights
# =============================
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏆 Wins by Team")

    wins = filtered_matches["winning_team"].value_counts()

    fig, ax = plt.subplots()
    wins.plot(kind="bar", ax=ax)
    ax.set_title("Wins by Team")
    st.pyplot(fig)

with col2:
    st.subheader("🪙 Toss Decision Impact")

    toss = filtered_matches["toss_decision"].value_counts()

    fig, ax = plt.subplots()
    toss.plot(kind="pie", autopct="%1.1f%%", ax=ax)
    ax.set_ylabel("")
    st.pyplot(fig)

# =============================
# Row 4 – Monthly Trend
# =============================
st.subheader("📈 Matches Over Time")

filtered_matches = filtered_matches.copy()
filtered_matches["month"] = filtered_matches["match_date"].dt.to_period("M")

monthly = filtered_matches.groupby("month").size()

fig, ax = plt.subplots()
monthly.plot(ax=ax,kind='bar')
ax.set_title("Matches per Month")
ax.set_ylabel("Matches")
ax.grid(True)
st.pyplot(fig)

# =============================
# Insights Section
# =============================
st.subheader("🧠 Key Insights")

if not filtered_matches.empty and not filtered_ball.empty:

    top_team = filtered_matches["winning_team"].value_counts().idxmax()
    st.write(f"🏆 Most successful team: **{top_team}**")

    top_batsman = (
        filtered_ball.groupby("batter")["batsman_run"]
        .sum().idxmax()
    )
    st.write(f"🏏 Top batsman: **{top_batsman}**")

    top_bowler = (
        filtered_ball[filtered_ball["iswicket_delivery"] == 1]
        .groupby("bowler").size().idxmax()
    )
    st.write(f"🎯 Top bowler: **{top_bowler}**")

# =============================
# Download Option
# =============================
st.subheader("⬇️ Download Filtered Data")

csv = filtered_ball.to_csv(index=False).encode('utf-8')

st.download_button(
    "Download CSV",
    csv,
    "ipl_filtered_data.csv",
    "text/csv"
)

# =============================
# Data Table
# =============================
with st.expander("📄 View Raw Data"):
    st.dataframe(filtered_ball.head(200))

st.markdown("---")
st.markdown("✅ Built using Streamlit | Pandas | Matplotlib")



































