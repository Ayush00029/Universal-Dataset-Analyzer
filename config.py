import streamlit as st

NO_DATE_OPTION = "No date column"
NO_CATEGORY_OPTION = "No category column"

CUSTOM_CSS = """
<style>
.stApp {
    background: #0f172a;
    color: #e5e7eb;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}
h1, h2, h3 {
    color: #f8fafc;
    letter-spacing: 0;
}
p, label, span {
    color: #cbd5e1;
}
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263244;
}
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #e5e7eb;
}
[data-testid="stFileUploaderDropzone"] {
    background: #0b1220;
    border: 1px dashed #38bdf8;
    border-radius: 8px;
}
[data-testid="stFileUploaderDropzone"] p,
[data-testid="stFileUploaderDropzone"] span {
    color: #e2e8f0;
}
[data-baseweb="select"] > div {
    background-color: #0b1220;
    border-color: #334155;
    border-radius: 8px;
}
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #172033 0%, #111827 100%);
    border: 1px solid #334155;
    border-left: 4px solid #38bdf8;
    padding: 18px 20px;
    border-radius: 8px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.22);
    min-height: 112px;
}
div[data-testid="stMetric"] * {
    color: #f8fafc !important;
}
div[data-testid="stMetricLabel"] p {
    color: #93c5fd !important;
    font-size: 0.9rem;
    font-weight: 700;
}
div[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 1.9rem;
    font-weight: 800;
}
div[data-testid="stMetricDelta"] {
    color: #86efac !important;
}
.section-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: #f8fafc;
    margin-top: 1.2rem;
    margin-bottom: 0.8rem;
    padding-bottom: 0.4rem;
    border-bottom: 1px solid #263244;
}
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid #263244;
    border-radius: 8px;
    overflow: hidden;
}
.stAlert {
    border-radius: 8px;
}
</style>
"""


def apply_custom_styles():
    """Inject custom CSS rules into the Streamlit app layout."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
