import streamlit as st

NO_DATE_OPTION = "No date column"
NO_CATEGORY_OPTION = "No category column"

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@500;600;700;800&display=swap');

/* Main Page Theme */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #090d16;
    background-image: 
        radial-gradient(at 0% 0%, rgba(56, 189, 248, 0.08) 0px, transparent 50%),
        radial-gradient(at 100% 100%, rgba(139, 92, 246, 0.08) 0px, transparent 50%);
    color: #f1f5f9;
}

/* Container Spacing */
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3.5rem;
    max-width: 1280px;
}

/* Headings */
h1, h2, h3, h4 {
    font-family: 'Outfit', sans-serif !family;
    color: #f8fafc;
    letter-spacing: -0.02em;
}

h1 {
    font-weight: 800;
}

h2, h3 {
    font-weight: 700;
}

p, label, span {
    color: #cbd5e1;
}

/* Hero Badge & Header Styling */
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.3);
    color: #38bdf8;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 12px;
}

.hero-title {
    font-size: 2.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 4px;
}

.hero-subtitle {
    font-size: 1.05rem;
    color: #94a3b8;
    margin-bottom: 1.5rem;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background-color: #0f172a;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}

[data-testid="stSidebar"] h1, 
[data-testid="stSidebar"] h2, 
[data-testid="stSidebar"] h3 {
    font-family: 'Outfit', sans-serif;
    color: #f8fafc;
}

/* Custom File Uploader */
[data-testid="stFileUploaderDropzone"] {
    background: rgba(15, 23, 42, 0.6);
    border: 1.5px dashed #38bdf8;
    border-radius: 12px;
    transition: all 0.3s ease;
}

[data-testid="stFileUploaderDropzone"]:hover {
    background: rgba(56, 189, 248, 0.08);
    border-color: #60a5fa;
}

/* Form Controls & Dropdowns */
[data-baseweb="select"] > div {
    background-color: #1e293b !important;
    border-color: #334155 !important;
    border-radius: 10px !important;
    color: #f8fafc !important;
}

[data-baseweb="select"] * {
    color: #f8fafc !important;
}

/* Metric Cards */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-left: 4px solid #38bdf8;
    padding: 18px 22px;
    border-radius: 12px;
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 15px 30px -5px rgba(56, 189, 248, 0.15);
    border-left-color: #60a5fa;
}

div[data-testid="stMetricLabel"] p {
    color: #94a3b8 !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

div[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 1.85rem !important;
    font-weight: 800 !important;
    font-family: 'Outfit', sans-serif;
}

/* Section Dividers */
.section-title {
    font-family: 'Outfit', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    color: #f8fafc;
    margin-top: 1.8rem;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Dataframe & Tables */
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
    overflow: hidden;
}

/* Alert Boxes */
.stAlert {
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
}

/* Feature Cards Grid (Welcome State) */
.feature-card {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 22px;
    height: 100%;
    transition: all 0.3s ease;
}

.feature-card:hover {
    background: rgba(30, 41, 59, 0.8);
    border-color: rgba(56, 189, 248, 0.4);
    transform: translateY(-3px);
}

.feature-icon {
    font-size: 1.8rem;
    margin-bottom: 12px;
    display: inline-block;
}

.feature-title {
    font-family: 'Outfit', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #f8fafc;
    margin-bottom: 6px;
}

.feature-desc {
    font-size: 0.88rem;
    color: #94a3b8;
    line-height: 1.5;
}
</style>
"""


def apply_custom_styles():
    """Inject custom CSS rules into the Streamlit app layout."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
