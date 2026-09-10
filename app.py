import streamlit as st
import streamlit.components.v1 as components

from config import NO_CATEGORY_OPTION, NO_DATE_OPTION, apply_custom_styles
from data_processor import (
    clean_column_names,
    load_data,
    make_column_profile,
    preprocess_data,
)
from forecasting import (
    create_category_summary,
    create_period_summary,
    create_row_summary,
    forecast_from_summary,
)
from utils import format_metric_value, get_default_column, make_downloadable_csv
from visualizations import (
    plot_bar_chart,
    plot_correlation_heatmap,
    plot_forecast_chart,
    plot_histogram,
    plot_line_chart,
)

# Page configuration
st.set_page_config(
    page_title="Universal Dataset Analyzer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply custom dark-mode CSS theme
apply_custom_styles()

# Hero Header Section
st.markdown('<div class="hero-badge">⚡ Universal Dataset Analyzer v2.0</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Automated Insights & Forecasting</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">Upload any standard CSV dataset to instantly generate KPIs, trend charts, correlation heatmaps, and ML predictions.</div>',
    unsafe_allow_html=True,
)

# Sidebar Navigation & Upload
with st.sidebar:
    st.markdown("### 🧭 Navigation")
    page = st.radio(
        "Go to page",
        ["Dashboard", "Forecast", "Power BI Integration", "Dataset Preview"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("### 📁 Upload Data")
    uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

# Welcome Landing State when no file is uploaded
if uploaded_file is None:
    st.info("👈 Please upload a CSV file in the sidebar to begin analyzing your dataset.")

    st.markdown('<div class="section-title">✨ Key Capabilities</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">🧹</div>
                <div class="feature-title">Smart Data Cleaning</div>
                <div class="feature-desc">Handles UTF-8/Latin-1 encodings, strips currency symbols ($ / %), and auto-detects date/numeric columns.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <div class="feature-title">Dynamic Visual EDA</div>
                <div class="feature-desc">Generates KPI metric cards, time-series trend lines, top-category breakdowns, and correlation heatmaps.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">🤖</div>
                <div class="feature-title">ML Forecasting</div>
                <div class="feature-desc">Applies Scikit-learn Linear Regression to project metric trends into future calendar months or steps.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">🔌</div>
                <div class="feature-title">Power BI Exporter</div>
                <div class="feature-desc">Exports sanitized datasets formatted for Power BI Desktop with built-in iframe report viewing.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.stop()

# Data Loading & Ingestion
try:
    raw_data = clean_column_names(load_data(uploaded_file))
except Exception as error:
    st.error(f"Could not load this CSV file: {error}")
    st.stop()

if raw_data.empty:
    st.error("The dataset is empty. Please upload a CSV file with rows and columns.")
    st.stop()

# Preprocessing & Schema Detection
cleaned_data, date_columns = preprocess_data(raw_data)
numeric_columns = cleaned_data.select_dtypes(include="number").columns.tolist()
categorical_columns = [
    column
    for column in cleaned_data.columns
    if column not in numeric_columns and column not in date_columns
]

# Pick intelligent defaults
default_metric = get_default_column(numeric_columns, [])
default_date = get_default_column(date_columns, ["Date"])
default_category = get_default_column(categorical_columns, [])

# Sidebar Controls
with st.sidebar:
    st.markdown("---")
    st.markdown("### ⚙️ Analysis Controls")

    metric_column = None
    if numeric_columns:
        metric_column = st.selectbox(
            "Metric column",
            numeric_columns,
            index=numeric_columns.index(default_metric),
        )
    else:
        st.warning("No numeric columns found.")

    date_options = [NO_DATE_OPTION] + date_columns
    date_index = date_options.index(default_date) if default_date in date_options else 0
    selected_date_column = st.selectbox("Date column", date_options, index=date_index)
    date_column = None if selected_date_column == NO_DATE_OPTION else selected_date_column

    category_options = [NO_CATEGORY_OPTION] + categorical_columns
    category_index = (
        category_options.index(default_category)
        if default_category in category_options
        else 0
    )
    selected_category_column = st.selectbox(
        "Category column", category_options, index=category_index
    )
    category_column = (
        None if selected_category_column == NO_CATEGORY_OPTION else selected_category_column
    )

    aggregation = st.selectbox("Aggregation", ["sum", "mean", "count"])
    forecast_periods = st.slider("Forecast periods", 1, 12, 6)

raw_missing_values = int(raw_data.isna().sum().sum())
duplicate_rows = int(raw_data.duplicated().sum())

# -----------------------------------------------------------------------------
# PAGE 1: DASHBOARD
# -----------------------------------------------------------------------------
if page == "Dashboard":
    st.markdown('<div class="section-title">📌 Dataset Overview</div>', unsafe_allow_html=True)
    overview_col1, overview_col2, overview_col3, overview_col4 = st.columns(4)
    overview_col1.metric("Total Rows", f"{cleaned_data.shape[0]:,}")
    overview_col2.metric("Total Columns", f"{cleaned_data.shape[1]:,}")
    overview_col3.metric("Missing Values", f"{raw_missing_values:,}")
    overview_col4.metric("Duplicate Rows", f"{duplicate_rows:,}")

    if metric_column:
        st.markdown('<div class="section-title">📊 Metric Summary</div>', unsafe_allow_html=True)
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric(
            f"Total {metric_column}",
            format_metric_value(cleaned_data[metric_column].sum()),
        )
        metric_col2.metric(
            f"Average {metric_column}",
            format_metric_value(cleaned_data[metric_column].mean()),
        )
        metric_col3.metric(
            f"Maximum {metric_column}",
            format_metric_value(cleaned_data[metric_column].max()),
        )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown('<div class="section-title">📈 Trend Analysis</div>', unsafe_allow_html=True)
        if metric_column and date_column:
            period_summary = create_period_summary(
                cleaned_data, date_column, metric_column, aggregation
            )
            if len(period_summary) >= 1:
                trend_fig = plot_line_chart(
                    period_summary,
                    "Month",
                    "Value",
                    f"{metric_column} by Month",
                    color="#38bdf8",
                )
                st.pyplot(trend_fig)
            else:
                st.info("No valid date values available for trend analysis.")
        else:
            st.info("Select a numeric metric and date column in the sidebar to view trend analysis.")

    with chart_col2:
        st.markdown('<div class="section-title">🏷️ Category Analysis</div>', unsafe_allow_html=True)
        if metric_column and category_column:
            category_summary = create_category_summary(
                cleaned_data, category_column, metric_column, aggregation
            )
            category_fig = plot_bar_chart(
                category_summary,
                category_column,
                "Value",
                f"Top {category_column} by {metric_column}",
                color="#10b981",
            )
            st.pyplot(category_fig)
        else:
            st.info("Select a numeric metric and category column in the sidebar to view category analysis.")

    chart_col3, chart_col4 = st.columns(2)

    with chart_col3:
        st.markdown('<div class="section-title">📉 Numeric Distribution</div>', unsafe_allow_html=True)
        if metric_column:
            st.pyplot(plot_histogram(cleaned_data, metric_column))
        else:
            st.info("No numeric column available for distribution analysis.")

    with chart_col4:
        st.markdown('<div class="section-title">🔥 Correlation Matrix</div>', unsafe_allow_html=True)
        if len(numeric_columns) >= 2:
            st.pyplot(plot_correlation_heatmap(cleaned_data, numeric_columns))
        else:
            st.info("At least two numeric columns are needed for correlation analysis.")

# -----------------------------------------------------------------------------
# PAGE 2: FORECAST
# -----------------------------------------------------------------------------
elif page == "Forecast":
    st.markdown('<div class="section-title">🔮 Machine Learning Forecast</div>', unsafe_allow_html=True)

    if not metric_column:
        st.warning("This dataset needs at least one numeric column for forecasting.")
        st.stop()

    forecast_label = f"Predicted {metric_column}"

    if date_column:
        forecast_summary = create_period_summary(
            cleaned_data, date_column, metric_column, "sum"
        )
        x_column = "Month"
    else:
        forecast_summary = create_row_summary(cleaned_data, metric_column)
        x_column = "Step"

    if len(forecast_summary) < 2:
        st.warning("At least two valid data points are needed for forecasting.")
        st.stop()

    forecast = forecast_from_summary(
        forecast_summary,
        x_column,
        forecast_periods,
        forecast_label,
    )

    display_forecast = forecast.copy()
    if date_column:
        display_forecast["Month"] = display_forecast["Month"].dt.strftime("%Y-%m")
        display_forecast = display_forecast[["Month", forecast_label]]
    else:
        display_forecast = display_forecast[["Step", forecast_label]]

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("##### 📋 Projected Values")
        st.dataframe(display_forecast, use_container_width=True)

    with col2:
        st.markdown("##### 📈 Prediction Chart")
        forecast_fig = plot_forecast_chart(
            forecast_summary, forecast, x_column, metric_column, forecast_label
        )
        st.pyplot(forecast_fig)

# -----------------------------------------------------------------------------
# PAGE 3: POWER BI INTEGRATION
# -----------------------------------------------------------------------------
elif page == "Power BI Integration":
    st.markdown('<div class="section-title">📥 Export Cleaned Dataset</div>', unsafe_allow_html=True)
    st.write("Download the sanitized, type-converted CSV dataset ready to import into Power BI Desktop.")
    st.download_button(
        label="⬇️ Download Cleaned CSV for Power BI",
        data=make_downloadable_csv(cleaned_data),
        file_name="cleaned_dataset_for_power_bi.csv",
        mime="text/csv",
    )

    st.markdown('<div class="section-title">🔌 Embed Power BI Dashboard</div>', unsafe_allow_html=True)
    st.code(
        """
<iframe
    title="Power BI Dashboard"
    width="100%"
    height="600"
    src="https://app.powerbi.com/reportEmbed?reportId=YOUR_REPORT_ID&groupId=YOUR_GROUP_ID"
    frameborder="0"
    allowFullScreen="true">
</iframe>
        """.strip(),
        language="html",
    )

    power_bi_url = st.text_input("Paste your published Power BI embed URL here:")
    if power_bi_url:
        components.iframe(power_bi_url, height=600, scrolling=True)

# -----------------------------------------------------------------------------
# PAGE 4: DATASET PREVIEW
# -----------------------------------------------------------------------------
else:
    st.markdown('<div class="section-title">🔍 Dataset Inspector</div>', unsafe_allow_html=True)
    st.subheader("Cleaned Dataset (First 50 Rows)")
    st.dataframe(cleaned_data.head(50), use_container_width=True)

    st.subheader("Automated Column Profile")
    column_profile = make_column_profile(
        raw_data, cleaned_data, date_columns, numeric_columns
    )
    st.dataframe(column_profile, use_container_width=True)

    if numeric_columns:
        st.subheader("Statistical Summary (Numeric Columns)")
        st.dataframe(cleaned_data[numeric_columns].describe().T, use_container_width=True)
