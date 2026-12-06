
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Sankranti/Pongal 2027 Dashboard",
    page_icon="🌾",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
JSON_FILE = BASE_DIR / "final_output.json"

TARGET_STATES = [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
]

STATE_COORDINATES = {
    "Andhra Pradesh": (15.9129, 79.7400),
    "Telangana": (18.1124, 79.0193),
    "Tamil Nadu": (11.1271, 78.6569),
    "Kerala": (10.8505, 76.2711),
    "Karnataka": (15.3173, 75.7139)
}


# ==================================================
# CUSTOM DESIGN
# ==================================================

st.markdown("""
<style>

/* LEFT SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #000000 !important;
}

/* Sidebar content */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    background-color: #000000 !important;
}

/* Sidebar headings and text */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #ffffff !important;
}

/* Sidebar radio navigation */
[data-testid="stSidebar"] [role="radiogroup"] label {
    background-color: #1c1c1c !important;
    color: #ffffff !important;
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 5px;
}

/* Selected navigation tab */
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background-color: #d4a017 !important;
    color: #000000 !important;
}
s
</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD JSON
# ==================================================

@st.cache_data
def load_data(file_path, modified_time):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


if not JSON_FILE.exists():
    st.error("final_output.json was not found.")
    st.info("Keep dashboard.py and final_output.json in the same folder.")
    st.stop()

try:
    data = load_data(str(JSON_FILE), JSON_FILE.stat().st_mtime)
except json.JSONDecodeError:
    st.error("Your final_output.json contains invalid JSON.")
    st.stop()
except Exception as error:
    st.error(f"Unable to load the research file: {error}")
    st.stop()


# ==================================================
# DATA PREPARATION
# ==================================================

states = data.get("target_states", TARGET_STATES)
regions = data.get("business_regions", [])
state_analysis = data.get("state_wise_analysis", [])
cultural_insights = data.get("cultural_insights", [])
source_assessment = data.get("source_quality_assessment", [])
sentiment_summary = data.get("sentiment_summary", {})
overall_findings = data.get("overall_findings", {})

if not isinstance(states, list):
    states = TARGET_STATES

if not isinstance(regions, list):
    regions = []

if not isinstance(state_analysis, list):
    state_analysis = []

if not isinstance(cultural_insights, list):
    cultural_insights = []

if not isinstance(source_assessment, list):
    source_assessment = []


def get_state_sentiment(state_name):
    records = sentiment_summary.get("state_wise_sentiment", [])

    for record in records:
        if isinstance(record, dict):
            if record.get("state") == state_name:
                return record

    return {}


def get_state_source_count(state_name):
    for item in state_analysis:
        if isinstance(item, dict) and item.get("state") == state_name:
            ids = item.get("relevant_source_ids", [])
            return len(ids) if isinstance(ids, list) else 0

    return 0


# ==================================================
# HEADER
# ==================================================

st.title("🌾 Sankranti/Pongal 2027")

st.subheader("Cultural and Business Sentiment Analysis")

st.caption(
    "Research across Andhra Pradesh, Telangana, Tamil Nadu, Kerala and Karnataka"
)

st.divider()


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🌾 Project Dashboard")

page = st.sidebar.radio(
    "Select Section",
    [
        "Overview",
        "State-wise Analysis",
        "Business Regions",
        "Cultural Insights",
        "Sentiment Analysis",
        "India State Map",
        "Source Assessment",
        "Download Reports"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Project: Sankranti/Pongal 2027")
st.sidebar.caption("Developed using Python and Streamlit")


# ==================================================
# TOP METRICS
# ==================================================

col1, col2, col3, col4 = st.columns(4)

col1.metric("Target States", len(states))
col2.metric("Business Regions", len(regions))
col3.metric("Sources Assessed", len(source_assessment))
col4.metric("States Analyzed", len(state_analysis))

st.divider()


# ==================================================
# 1. OVERVIEW
# ==================================================

if page == "Overview":

    st.header("📊 Project Overview")

    st.write(
        "This project studies cultural traditions, agricultural connections, "
        "festival activities and available business-related evidence "
        "for Sankranti/Pongal 2027."
    )

    st.subheader("Target States")

    columns = st.columns(5)

    for index, state in enumerate(states):
        with columns[index % 5]:
            st.info(state)

    st.subheader("Overall Findings")

    summary = overall_findings.get("summary", "No summary available.")

    st.write(summary)

    st.subheader("Overall Sentiment")

    col1, col2 = st.columns(2)

    col1.metric(
        "Sentiment",
        sentiment_summary.get(
            "overall_sentiment", "Not Available"
        )
    )

    col2.metric(
        "Confidence",
        sentiment_summary.get(
            "overall_confidence", "Not Available"
        )
    )

    st.subheader("Strongest Verified Findings")

    for finding in overall_findings.get("strongest_verified_findings", []):
        st.write("•", finding)

    st.subheader("Important Limitations")

    for limitation in data.get("limitations", []):
        if isinstance(limitation, dict):
            st.write(
                "•",
                limitation.get("description", str(limitation))
            )
        else:
            st.write("•", limitation)


# ==================================================
# 2. STATE-WISE ANALYSIS
# ==================================================

elif page == "State-wise Analysis":

    st.header("📍 State-wise Cultural Analysis")

    for item in state_analysis:

        if not isinstance(item, dict):
            continue

        state = item.get("state", "Unknown State")

        with st.expander(f"📍 {state}", expanded=False):

            st.write("**Major Festival Traditions**")
            st.write(item.get("major_festival_traditions", "Not available"))

            st.write("**Important Celebrations**")
            st.write(item.get("important_celebrations", "Not available"))

            st.write("**Traditional Foods**")
            st.write(item.get("traditional_foods", "Not available"))

            st.write("**Agricultural Connections**")
            st.write(item.get("agricultural_connections", "Not available"))

            st.write("**Local Cultural Activities**")
            st.write(item.get("local_cultural_activities", "Not available"))

            st.write("**Relevant Source IDs**")
            st.write(", ".join(item.get("relevant_source_ids", [])))

            st.info(
                item.get("evidence_limitations", "No limitations provided.")
            )


# ==================================================
# 3. BUSINESS REGIONS
# ==================================================

elif page == "Business Regions":

    st.header("🏢 Business Regions and Opportunities")

    if not regions:

        st.info(
            "No business regions met the project's strict evidence "
            "requirements. This does not mean business activity is absent."
        )

        st.write(
            "Further research using verified merchant surveys, retail sales "
            "data and regional market reports is needed."
        )

    else:

        st.dataframe(
            pd.json_normalize(regions),
            use_container_width=True
        )

        st.download_button(
            "Download Business Regions CSV",
            pd.json_normalize(regions).to_csv(index=False),
            file_name="business_regions.csv",
            mime="text/csv"
        )


# ==================================================
# 4. CULTURAL INSIGHTS
# ==================================================

elif page == "Cultural Insights":

    st.header("🎉 Cultural Insights")

    if not cultural_insights:

        st.info("No cultural insights available.")

    else:

        for insight in cultural_insights:

            if isinstance(insight, dict):

                category = insight.get("category", "Cultural Insight")

                with st.expander(category, expanded=True):
                    st.write(
                        insight.get("description", "No description available.")
                    )

            else:
                st.write("•", insight)


# ==================================================
# 5. SENTIMENT ANALYSIS
# ==================================================

elif page == "Sentiment Analysis":

    st.header("📈 Sentiment Analysis")

    col1, col2 = st.columns(2)

    col1.metric(
        "Overall Sentiment",
        sentiment_summary.get(
            "overall_sentiment", "Not Available"
        )
    )

    col2.metric(
        "Confidence",
        sentiment_summary.get(
            "overall_confidence", "Not Available"
        )
    )

    sentiment_records = sentiment_summary.get(
        "state_wise_sentiment", []
    )

    if sentiment_records:

        sentiment_df = pd.json_normalize(sentiment_records)

        st.subheader("State-wise Sentiment Details")

        st.dataframe(
            sentiment_df,
            use_container_width=True
        )

        if "sentiment" in sentiment_df.columns:

            counts = (
                sentiment_df["sentiment"]
                .fillna("Not Available")
                .value_counts()
                .reset_index()
            )

            counts.columns = ["Sentiment", "Number of States"]

            fig = px.bar(
                counts,
                x="Sentiment",
                y="Number of States",
                title="State-wise Sentiment Distribution",
                text="Number of States"
            )

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("State-wise sentiment records are not available.")

    st.caption(
        "Insufficient Evidence means available research does not support "
        "a reliable positive or negative business sentiment conclusion."
    )


# ==================================================
# 6. INDIA STATE MAP
# ==================================================

elif page == "India State Map":

    st.header("🗺️ Research Coverage Map")

    st.write(
        "The map highlights the five South Indian states included in this research."
    )

    map_data = []

    for state in states:

        if state in STATE_COORDINATES:

            latitude, longitude = STATE_COORDINATES[state]

            map_data.append({
                "State": state,
                "Latitude": latitude,
                "Longitude": longitude,
                "Sources": get_state_source_count(state)
            })

    if map_data:

        map_df = pd.DataFrame(map_data)

        fig = px.scatter_geo(
            map_df,
            lat="Latitude",
            lon="Longitude",
            hover_name="State",
            hover_data={"Sources": True},
            scope="asia",
            projection="natural earth",
            title="Five States Covered in Sankranti/Pongal Research"
        )

        fig.update_geos(
            center={"lat": 13.5, "lon": 78.5},
            projection_scale=5,
            showcountries=True,
            showland=True
        )

        fig.update_traces(
            marker=dict(size=13)
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Markers show approximate state locations, not state boundaries."
        )

    else:
        st.warning("Map location information is unavailable.")


# ==================================================
# 7. SOURCE ASSESSMENT
# ==================================================

elif page == "Source Assessment":

    st.header("📚 Research Source Assessment")

    st.metric("Total Sources Assessed", len(source_assessment))

    if source_assessment:

        source_df = pd.json_normalize(source_assessment)

        st.dataframe(
            source_df,
            use_container_width=True
        )

        st.download_button(
            "Download Source Assessment CSV",
            source_df.to_csv(index=False),
            file_name="source_assessment.csv",
            mime="text/csv"
        )

    else:
        st.info("No source assessment records available.")


# ==================================================
# 8. DOWNLOAD REPORTS
# ==================================================

elif page == "Download Reports":

    st.header("📥 Download Research Reports")

    st.write(
        "Download the generated research results and source assessment."
    )

    json_content = json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Final Research JSON",
        data=json_content,
        file_name="final_output.json",
        mime="application/json"
    )

    if source_assessment:

        source_df = pd.json_normalize(source_assessment)

        csv_content = source_df.to_csv(index=False)

        st.download_button(
            label="Download Source Assessment CSV",
            data=csv_content,
            file_name="source_assessment.csv",
            mime="text/csv"
        )

    if state_analysis:

        state_df = pd.json_normalize(state_analysis)

        st.download_button(
            label="Download State-wise Analysis CSV",
            data=state_df.to_csv(index=False),
            file_name="state_wise_analysis.csv",
            mime="text/csv"
        )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Developed using Python, Streamlit, Pandas, Plotly, "
    "LangChain, Google Gemini and Tavily Search."
)

st.caption("Sankranti/Pongal 2027 Cultural and Business Sentiment Analysis")
