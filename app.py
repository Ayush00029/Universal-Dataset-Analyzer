import io

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from sklearn.linear_model import LinearRegression


SAMPLE_DATA_PATH = "dataset/sample_dataset.csv"
NO_DATE_OPTION = "No date column"
NO_CATEGORY_OPTION = "No category column"


st.set_page_config(
    page_title="Universal Dataset Analysis Dashboard",
    layout="wide",
)


def read_csv_with_fallback(file_or_path):
    """Read a CSV file using common encodings so different datasets work."""
    encodings_to_try = ["utf-8", "latin1", "cp1252"]

    for encoding in encodings_to_try:
        try:
            if hasattr(file_or_path, "seek"):
                file_or_path.seek(0)
            return pd.read_csv(file_or_path, encoding=encoding)
        except UnicodeDecodeError:
            continue

    if hasattr(file_or_path, "seek"):
        file_or_path.seek(0)
    return pd.read_csv(file_or_path, encoding="latin1")


def load_data(uploaded_file):
    """Load uploaded data or use the sample dataset when no file is uploaded."""
    if uploaded_file is not None:
        return read_csv_with_fallback(uploaded_file)

    return read_csv_with_fallback(SAMPLE_DATA_PATH)


def clean_column_names(data):
    """Strip extra spaces and make duplicate column names unique."""
    cleaned_data = data.copy()
    new_columns = []
    used_columns = {}

    for index, column in enumerate(cleaned_data.columns):
        clean_name = str(column).strip() or f"Column_{index + 1}"
        used_columns[clean_name] = used_columns.get(clean_name, 0) + 1

        if used_columns[clean_name] > 1:
            clean_name = f"{clean_name}_{used_columns[clean_name]}"

        new_columns.append(clean_name)

    cleaned_data.columns = new_columns
    return cleaned_data


def detect_date_columns(data):
    """Find columns that look like dates."""
    date_columns = []

    for column in data.columns:
        if pd.api.types.is_datetime64_any_dtype(data[column]):
            date_columns.append(column)
            continue

        if pd.api.types.is_numeric_dtype(data[column]):
            continue

        sample = data[column].dropna().astype(str).str.strip()
        sample = sample[sample != ""].head(200)

        if sample.empty:
            continue

        parsed_sample = pd.to_datetime(sample, errors="coerce", format="mixed")
        valid_ratio = parsed_sample.notna().mean()

        if valid_ratio >= 0.7 and parsed_sample.notna().sum() >= min(3, len(sample)):
            date_columns.append(column)

    return date_columns


def convert_numeric_like_columns(data, date_columns):
    """Convert number-looking text columns into numeric values."""
    converted_data = data.copy()

    for column in converted_data.columns:
        if column in date_columns:
            continue

        if pd.api.types.is_numeric_dtype(converted_data[column]):
            converted_data[column] = pd.to_numeric(converted_data[column], errors="coerce")
            continue

        text_values = (
            converted_data[column]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("$", "", regex=False)
            .str.replace("%", "", regex=False)
        )
        numeric_values = pd.to_numeric(text_values, errors="coerce")
        non_missing_count = converted_data[column].notna().sum()

        if non_missing_count == 0:
            continue

        numeric_ratio = numeric_values.notna().sum() / non_missing_count
        if numeric_ratio >= 0.8:
            converted_data[column] = numeric_values

    return converted_data


def preprocess_data(data):
    """Clean any uploaded dataset and detect useful analysis columns."""
    cleaned_data = clean_column_names(data)
    date_columns = detect_date_columns(cleaned_data)

    for column in date_columns:
        cleaned_data[column] = pd.to_datetime(
            cleaned_data[column], errors="coerce", format="mixed"
        )

    cleaned_data = convert_numeric_like_columns(cleaned_data, date_columns)

    for column in cleaned_data.columns:
        if column in date_columns:
            continue

        if pd.api.types.is_numeric_dtype(cleaned_data[column]):
            median_value = cleaned_data[column].median()
            fill_value = 0 if pd.isna(median_value) else median_value
            cleaned_data[column] = cleaned_data[column].fillna(fill_value)
        else:
            cleaned_data[column] = cleaned_data[column].fillna("Unknown")

    return cleaned_data, date_columns


def get_default_column(columns, preferred_names):
    """Pick a friendly default column if one exists."""
    lower_columns = {column.lower(): column for column in columns}

    for name in preferred_names:
        if name.lower() in lower_columns:
            return lower_columns[name.lower()]

    return columns[0] if columns else None


def format_metric_value(value):
    """Format numeric metric values without assuming currency or domain meaning."""
    return f"{value:,.2f}"


def make_downloadable_csv(data):
    """Convert a dataframe into CSV bytes for Streamlit download buttons."""
    csv_buffer = io.StringIO()
    data.to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue().encode("utf-8")


def create_period_summary(data, date_column, metric_column, aggregation):
    """Create monthly totals, averages, or counts for the selected metric."""
    prepared_data = data.dropna(subset=[date_column, metric_column]).copy()
    prepared_data["Month"] = prepared_data[date_column].dt.to_period("M").dt.to_timestamp()

    return (
        prepared_data.groupby("Month")[metric_column]
        .agg(aggregation)
        .reset_index(name="Value")
        .sort_values("Month")
    )


def create_category_summary(data, category_column, metric_column, aggregation):
    """Create a top-10 summary for any selected category column."""
    return (
        data.groupby(category_column)[metric_column]
        .agg(aggregation)
        .reset_index(name="Value")
        .sort_values("Value", ascending=False)
        .head(10)
    )


def create_row_summary(data, metric_column):
    """Create a row-number series when the dataset does not have dates."""
    summary = data[[metric_column]].dropna().reset_index(drop=True)
    summary["Step"] = range(1, len(summary) + 1)
    summary = summary.rename(columns={metric_column: "Value"})
    return summary


def forecast_from_summary(summary, x_column, periods, forecast_label):
    """Train Linear Regression and predict the next values."""
    model_data = summary.copy()
    model_data["Model_Index"] = range(1, len(model_data) + 1)

    x_train = model_data[["Model_Index"]]
    y_train = model_data["Value"]

    model = LinearRegression()
    model.fit(x_train, y_train)

    future_index = pd.DataFrame(
        {"Model_Index": range(len(model_data) + 1, len(model_data) + periods + 1)}
    )
    predictions = model.predict(future_index)

    forecast = pd.DataFrame({forecast_label: predictions})

    if x_column == "Month":
        last_month = summary["Month"].max()
        forecast["Month"] = pd.date_range(
            start=last_month + pd.DateOffset(months=1),
            periods=periods,
            freq="MS",
        )
    else:
        last_step = int(summary["Step"].max())
        forecast["Step"] = range(last_step + 1, last_step + periods + 1)

    return forecast


def plot_line_chart(data, x_column, y_column, title, color="#2563eb"):
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(data[x_column], data[y_column], marker="o", color=color, linewidth=2)
    ax.set_title(title)
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    return fig


def plot_bar_chart(data, x_column, y_column, title, color="#16a34a"):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(data[x_column].astype(str), data[y_column], color=color)
    ax.set_title(title)
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    return fig


def plot_histogram(data, metric_column):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.hist(data[metric_column].dropna(), bins=25, color="#7c3aed", edgecolor="white")
    ax.set_title(f"{metric_column} Distribution")
    ax.set_xlabel(metric_column)
    ax.set_ylabel("Frequency")
    plt.tight_layout()
    return fig


def plot_correlation_heatmap(data, numeric_columns):
    display_columns = numeric_columns[:8]
    correlation = data[display_columns].corr()

    fig, ax = plt.subplots(figsize=(8, 5))
    heatmap = ax.imshow(correlation, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(display_columns)))
    ax.set_yticks(range(len(display_columns)))
    ax.set_xticklabels(display_columns, rotation=30, ha="right")
    ax.set_yticklabels(display_columns)

    for row in range(len(display_columns)):
        for col in range(len(display_columns)):
            value = correlation.iloc[row, col]
            label = "" if pd.isna(value) else f"{value:.2f}"
            ax.text(col, row, label, ha="center", va="center", fontsize=8)

    ax.set_title("Correlation Heatmap")
    fig.colorbar(heatmap, ax=ax, fraction=0.046, pad=0.04)
    plt.tight_layout()
    return fig


def make_column_profile(raw_data, cleaned_data, date_columns, numeric_columns):
    """Create a simple profile table for every dataset column."""
    profile_rows = []

    for column in cleaned_data.columns:
        if column in date_columns:
            role = "Date"
        elif column in numeric_columns:
            role = "Numeric"
        else:
            role = "Category/Text"

        profile_rows.append(
            {
                "Column": column,
                "Detected Role": role,
                "Data Type": str(cleaned_data[column].dtype),
                "Missing Values": int(raw_data[column].isna().sum()),
                "Unique Values": int(raw_data[column].nunique(dropna=True)),
            }
        )

    return pd.DataFrame(profile_rows)


st.markdown(
    """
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
    """,
    unsafe_allow_html=True,
)

st.title("Universal Dataset Analysis Dashboard")
st.caption("Upload any CSV for analysis, forecasting, and Power BI export.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Go to",
        ["Dashboard", "Forecast", "Power BI Integration", "Dataset Preview"],
    )

    st.header("Upload Data")
    uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

try:
    raw_data = clean_column_names(load_data(uploaded_file))
except Exception as error:
    st.error(f"Could not load this CSV file: {error}")
    st.stop()

if raw_data.empty:
    st.error("The dataset is empty. Please upload a CSV file with rows and columns.")
    st.stop()

cleaned_data, date_columns = preprocess_data(raw_data)
numeric_columns = cleaned_data.select_dtypes(include="number").columns.tolist()
categorical_columns = [
    column
    for column in cleaned_data.columns
    if column not in numeric_columns and column not in date_columns
]

default_metric = get_default_column(
    numeric_columns,
    [],
)
default_date = get_default_column(
    date_columns,
    ["Date"],
)
default_category = get_default_column(
    categorical_columns,
    [],
)

with st.sidebar:
    st.header("Analysis Controls")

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

if page == "Dashboard":
    st.markdown('<div class="section-title">Dataset Overview</div>', unsafe_allow_html=True)
    overview_col1, overview_col2, overview_col3, overview_col4 = st.columns(4)
    overview_col1.metric("Rows", f"{cleaned_data.shape[0]:,}")
    overview_col2.metric("Columns", f"{cleaned_data.shape[1]:,}")
    overview_col3.metric("Missing Values", f"{raw_missing_values:,}")
    overview_col4.metric("Duplicate Rows", f"{duplicate_rows:,}")

    if metric_column:
        st.markdown('<div class="section-title">Metric Summary</div>', unsafe_allow_html=True)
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
        st.subheader("Trend Analysis")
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
                    color="#2563eb",
                )
                st.pyplot(trend_fig)
            else:
                st.info("No valid date values available for trend analysis.")
        else:
            st.info("Select a numeric metric and date column to show a trend chart.")

    with chart_col2:
        st.subheader("Category Analysis")
        if metric_column and category_column:
            category_summary = create_category_summary(
                cleaned_data, category_column, metric_column, aggregation
            )
            category_fig = plot_bar_chart(
                category_summary,
                category_column,
                "Value",
                f"Top {category_column} by {metric_column}",
                color="#16a34a",
            )
            st.pyplot(category_fig)
        else:
            st.info("Select a numeric metric and category column to show a bar chart.")

    chart_col3, chart_col4 = st.columns(2)

    with chart_col3:
        st.subheader("Distribution")
        if metric_column:
            st.pyplot(plot_histogram(cleaned_data, metric_column))
        else:
            st.info("No numeric column available for distribution analysis.")

    with chart_col4:
        st.subheader("Correlation")
        if len(numeric_columns) >= 2:
            st.pyplot(plot_correlation_heatmap(cleaned_data, numeric_columns))
        else:
            st.info("At least two numeric columns are needed for correlation analysis.")

elif page == "Forecast":
    st.markdown('<div class="section-title">Forecast</div>', unsafe_allow_html=True)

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

    st.dataframe(display_forecast, use_container_width=True)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(
        forecast_summary[x_column],
        forecast_summary["Value"],
        marker="o",
        label=f"Actual {metric_column}",
        color="#2563eb",
    )
    ax.plot(
        forecast[x_column],
        forecast[forecast_label],
        marker="o",
        linestyle="--",
        label=forecast_label,
        color="#dc2626",
    )
    ax.set_title(f"Actual vs Forecasted {metric_column}")
    ax.set_xlabel(x_column)
    ax.set_ylabel(metric_column)
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)

elif page == "Power BI Integration":
    st.markdown('<div class="section-title">Export Cleaned Data</div>', unsafe_allow_html=True)
    st.write("Download the cleaned CSV and import it into Power BI Desktop.")
    st.download_button(
        label="Download Cleaned Dataset for Power BI",
        data=make_downloadable_csv(cleaned_data),
        file_name="cleaned_dataset_for_power_bi.csv",
        mime="text/csv",
    )

    st.markdown('<div class="section-title">Embed Power BI Dashboard</div>', unsafe_allow_html=True)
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

    power_bi_url = st.text_input("Paste your Power BI embed URL here")
    if power_bi_url:
        components.iframe(power_bi_url, height=600, scrolling=True)

else:
    st.markdown('<div class="section-title">Dataset Preview</div>', unsafe_allow_html=True)
    st.subheader("Cleaned Data")
    st.dataframe(cleaned_data.head(50), use_container_width=True)

    st.subheader("Column Profile")
    column_profile = make_column_profile(
        raw_data, cleaned_data, date_columns, numeric_columns
    )
    st.dataframe(column_profile, use_container_width=True)

    if numeric_columns:
        st.subheader("Numeric Summary")
        st.dataframe(cleaned_data[numeric_columns].describe().T, use_container_width=True)
