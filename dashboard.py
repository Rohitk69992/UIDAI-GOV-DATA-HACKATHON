import streamlit as st
import plotly.express as px
import pandas as pd
import requests

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    layout="wide",
    page_title="National Aadhaar Governance Dashboard"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
df_states = pd.read_csv("outputs/state_strategy.csv")
df_districts = pd.read_csv("outputs/district_strategy.csv")
execution = pd.read_csv("outputs/execution_queue.csv")

# --------------------------------------------------
# STATE NAME NORMALIZATION (MAP SAFE)
# --------------------------------------------------
def normalize_state_name(name):
    name = str(name).strip()
    replacements = {
        "andaman and nicobar islands": "Andaman & Nicobar Islands",
        "dadra and nagar haveli and daman and diu": "Dadra and Nagar Haveli and Daman and Diu",
        "jammu and kashmir": "Jammu & Kashmir"
    }
    return replacements.get(name.lower(), name.title())

for df in [df_states, df_districts, execution]:
    df["state"] = df["state"].apply(normalize_state_name)

# --------------------------------------------------
# LOAD GEOJSON
# --------------------------------------------------
geojson_url = (
    "https://gist.githubusercontent.com/jbrobst/"
    "56c13bbbf9d97d187fea01ca62ea5112/raw/india_states.geojson"
)
india_geojson = requests.get(geojson_url).json()

# --------------------------------------------------
# TITLE
# --------------------------------------------------
st.title("🇮🇳 National Aadhaar Governance Risk Dashboard")

# ==================================================
# SECTION 1: KPI SNAPSHOT
# ==================================================
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total States", df_states.shape[0])
c2.metric("Critical States", (df_states["state_risk_category"] == "Critical State").sum())
c3.metric("High-Risk Districts", (df_districts["intervention_category"] == "Immediate Intervention").sum())
c4.metric("Escalations Required", (execution["expected_outcome"] == "High Risk Persists").sum())

st.divider()

# ==================================================
# SECTION 2: NATIONAL DISTRIBUTIONS
# ==================================================
c1, c2 = st.columns(2)

with c1:
    risk_dist = df_states["state_risk_category"].value_counts().reset_index()
    risk_dist.columns = ["Risk Category", "States"]

    fig = px.bar(
        risk_dist,
        x="Risk Category",
        y="States",
        text="States",
        title="State Risk Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    exec_dist = execution["execution_mode"].value_counts().reset_index()
    exec_dist.columns = ["Execution Mode", "States"]

    fig = px.bar(
        exec_dist,
        x="Execution Mode",
        y="States",
        text="States",
        title="National Execution Strategy"
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ==================================================
# SECTION 3: INDIA STATE RISK MAP
# ==================================================
st.subheader("🗺️ India State Risk Map")
st.caption("Green = Stable | Yellow = High Attention | Red = Critical")

risk_map = {
    "Stable State": 1,
    "High Attention State": 2,
    "Critical State": 3
}

map_df = df_states.copy()
map_df["risk_level"] = map_df["state_risk_category"].map(risk_map)

fig = px.choropleth(
    map_df,
    geojson=india_geojson,
    locations="state",
    featureidkey="properties.ST_NM",
    color="risk_level",
    hover_name="state",
    hover_data={"state_risk_category": True},
    color_continuous_scale=["#2ECC71", "#F1C40F", "#E74C3C"],
    range_color=(1, 3),
    title="State-wise Governance Risk Classification"
)

fig.update_geos(fitbounds="locations", visible=False)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ==================================================
# SECTION 4: DISTRICT DRILLDOWN
# ==================================================
st.subheader("🏙️ District-Level Drilldown")

selected_state = st.selectbox(
    "Select a State",
    sorted(df_districts["state"].unique())
)

filtered = df_districts[df_districts["state"] == selected_state]

st.dataframe(
    filtered
    .sort_values("policy_stress_score", ascending=False)
    [["district", "policy_stress_score", "intervention_category", "risk_probability"]]
    .head(10),
    use_container_width=True
)

# ==================================================
# SECTION 5: WHY THIS STATE IS CRITICAL (EXPLAINABILITY)
# ==================================================
st.subheader("🧠 Why this State is Flagged")

row = df_states[df_states["state"] == selected_state]

if not row.empty:
    r = row.iloc[0]

    explanation = f"""
**{selected_state}** is classified as **{r['state_risk_category']}** because:

• **{r['immediate_interventions']} districts** require immediate intervention  
• **Average policy stress** = **{round(r['avg_policy_stress'], 2)}**  
• **Peak stress observed** = **{round(r['max_policy_stress'], 2)}**  
• High Aadhaar demand concentration suggests **systemic load imbalance**

➡️ **Recommended execution mode:**  
**{execution[execution["state"] == selected_state]["execution_mode"].iloc[0]}**
"""
    st.info(explanation)
else:
    st.warning("No explanation available for this state.")

st.divider()

# ==================================================
# STATE-WISE PDF EXPORT (ON CLICK)
# ==================================================
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from datetime import datetime

def generate_state_pdf(state_name):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # -----------------------------
    # State Header
    # -----------------------------
    story.append(Paragraph(
        f"<b>{state_name} – Aadhaar Governance Risk Brief</b>",
        styles["Title"]
    ))
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y, %H:%M')}",
        styles["Normal"]
    ))
    story.append(Spacer(1, 20))

    # -----------------------------
    # State Summary
    # -----------------------------
    state_row = df_states[df_states["state"] == state_name].iloc[0]
    exec_row = execution[execution["state"] == state_name].iloc[0]

    summary_table = [
        ["Metric", "Value"],
        ["Risk Category", state_row["state_risk_category"]],
        ["Immediate Intervention Districts", state_row["immediate_interventions"]],
        ["Average Policy Stress", round(state_row["avg_policy_stress"], 2)],
        ["Maximum Stress Observed", round(state_row["max_policy_stress"], 2)],
        ["Execution Mode", exec_row["execution_mode"]],
        ["Resource Priority", exec_row["resource_priority"]],
    ]

    story.append(Paragraph("<b>State Summary</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))
    story.append(Table(summary_table, hAlign="LEFT"))
    story.append(Spacer(1, 20))

    # -----------------------------
    # District-Level Table
    # -----------------------------
    story.append(Paragraph("<b>High-Risk Districts</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))

    district_rows = (
        df_districts[df_districts["state"] == state_name]
        .sort_values("policy_stress_score", ascending=False)
        .head(10)
    )

    district_table = [["District", "Stress Score", "Intervention"]]
    for _, r in district_rows.iterrows():
        district_table.append([
            r["district"],
            round(r["policy_stress_score"], 2),
            r["intervention_category"]
        ])

    story.append(Table(district_table, hAlign="LEFT"))
    story.append(Spacer(1, 20))

    # -----------------------------
    # Recommendation
    # -----------------------------
    recommendation = f"""
This state requires <b>{exec_row["execution_mode"]}</b>.
The concentration of high-stress districts indicates structural Aadhaar
service demand that must be addressed through prioritized governance action.
"""

    story.append(Paragraph("<b>Governance Recommendation</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(recommendation, styles["Normal"]))

    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


# ==================================================
# SECTION 6: GOVERNANCE FEEDBACK LOOP
# ==================================================
st.subheader("🔁 Governance Feedback Summary")

st.markdown(f"""
- **Likely Stabilized States:** {(execution["expected_outcome"] == "Likely Stabilized").sum()}
- **Monitoring Required:** {(execution["expected_outcome"] == "Needs Monitoring").sum()}
- **Escalation Required:** {(execution["expected_outcome"] == "High Risk Persists").sum()}
""")

# ==================================================
# FOOTER
# ==================================================
st.caption(
    "UIDAI Governance Hackathon | Aadhaar Risk Intelligence & Decision Support System"
)

# ==================================================
# PDF EXPORT: EXECUTIVE GOVERNANCE BRIEF
# ==================================================
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from datetime import datetime

def generate_pdf():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph(
        "<b>National Aadhaar Governance Risk – Executive Brief</b>",
        styles["Title"]
    ))
    story.append(Spacer(1, 12))

    # Date
    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y, %H:%M')}",
        styles["Normal"]
    ))
    story.append(Spacer(1, 20))

    # KPI Summary
    story.append(Paragraph("<b>National Snapshot</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))

    kpis = [
        ["Metric", "Value"],
        ["Total States", df_states.shape[0]],
        ["Critical States", (df_states["state_risk_category"] == "Critical State").sum()],
        ["High-Risk Districts", (df_districts["intervention_category"] == "Immediate Intervention").sum()],
        ["Escalations Required", (execution["expected_outcome"] == "High Risk Persists").sum()],
    ]

    story.append(Table(kpis, hAlign="LEFT"))
    story.append(Spacer(1, 20))

    # Top Critical States
    story.append(Paragraph("<b>Top Critical States</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))

    top_states_pdf = (
        df_states[df_states["state_risk_category"] == "Critical State"]
        .sort_values("immediate_interventions", ascending=False)
        .head(8)
    )

    table_data = [["State", "Immediate Interventions", "Avg Stress"]]
    for _, r in top_states_pdf.iterrows():
        table_data.append([
            r["state"],
            r["immediate_interventions"],
            round(r["avg_policy_stress"], 2)
        ])

    story.append(Table(table_data, hAlign="LEFT"))
    story.append(Spacer(1, 20))

    # Execution Summary
    story.append(Paragraph("<b>Execution Strategy Summary</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))

    exec_summary = [
        ["Execution Mode", "States"],
        ["Central Task Force", (execution["execution_mode"] == "Central Task Force").sum()],
        ["Joint Oversight", (execution["execution_mode"] == "State + Central Oversight").sum()],
        ["Routine Monitoring", (execution["execution_mode"] == "State Led Monitoring").sum()],
    ]

    story.append(Table(exec_summary, hAlign="LEFT"))

    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

# --------------------------------------------------
# PDF DOWNLOAD BUTTON
# --------------------------------------------------
st.divider()
st.subheader("📄 Executive Brief for Judges")

pdf_buffer = generate_pdf()

st.download_button(
    label="⬇️ Download National Governance Brief (PDF)",
    data=pdf_buffer,
    file_name="UIDAI_Governance_Risk_Brief.pdf",
    mime="application/pdf"
)
