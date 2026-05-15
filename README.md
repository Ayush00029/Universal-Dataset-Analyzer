# Universal Dataset Analysis Dashboard

A beginner-friendly Streamlit dashboard that can analyze almost any CSV dataset. It automatically detects date, numeric, and category/text columns, then creates KPI cards, charts, basic forecasting, cleaned data export, and a Power BI embedding section.

The app does not require domain-specific columns. It works with any CSV that has at least one numeric column for metric analysis, and it adds trend/forecast charts when a usable date column exists.

## Features

- Upload any CSV dataset.
- Automatically detect:
  - Date columns
  - Numeric columns
  - Category/text columns
- Clean missing values.
- Convert number-like text values such as `1,200` or `45%`.
- Show dataset overview metrics:
  - Rows
  - Columns
  - Missing values
  - Duplicate rows
- Show metric KPI cards:
  - Total selected metric
  - Average selected metric
  - Maximum selected metric
- Create visualizations:
  - Trend chart when a date column exists
  - Top category bar chart
  - Numeric distribution histogram
  - Correlation heatmap for numeric columns
- Forecast future values using Scikit-learn Linear Regression.
- Export cleaned dataset as CSV for Power BI.
- Include a Power BI iframe embedding example.

## Project Structure

```text
universal-dataset-dashboard/
|-- app.py
|-- requirements.txt
|-- README.md
|-- dataset/
|   |-- sample_dataset.csv
```

## How It Works

1. Upload any CSV file, or use the included neutral sample dataset.
2. The app cleans column names and missing values.
3. It detects useful column types.
4. You choose the metric, date column, category column, aggregation, and forecast period from the sidebar.
5. The dashboard updates automatically.

## How To Run

1. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the Streamlit app:

```bash
streamlit run app.py
```

4. Open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

## Forecasting Approach

The forecasting section uses a simple Linear Regression model:

- If a date column exists, the app groups the selected metric by month.
- If no date column exists, the app forecasts using row order.
- The selected numeric metric becomes the prediction target.
- Future values are predicted for the selected number of periods.

This keeps the project simple and easy to explain in interviews. For advanced forecasting, you can later add ARIMA, Prophet, XGBoost, or other time-series models.

## Exact Universal Replacements

The dashboard was made dataset-independent with these replacements:

```python
SAMPLE_DATA_PATH = "dataset/sample_dataset.csv"
```

```python
def format_metric_value(value):
    return f"{value:,.2f}"
```

```python
default_metric = get_default_column(numeric_columns, [])
default_date = get_default_column(date_columns, ["Date"])
default_category = get_default_column(categorical_columns, [])
```

These changes remove sales-specific metric priority, currency formatting assumptions, and the Superstore sample dependency from the app logic.

## Power BI Integration

Use the **Power BI Integration** page inside the Streamlit app to download the cleaned dataset as:

```text
cleaned_dataset_for_power_bi.csv
```

Import that CSV into Power BI Desktop to create a professional dashboard. After publishing a Power BI report, replace the placeholder iframe with your own report embed URL:

```html
<iframe
    title="Power BI Dashboard"
    width="100%"
    height="600"
    src="https://app.powerbi.com/reportEmbed?reportId=YOUR_REPORT_ID&groupId=YOUR_GROUP_ID"
    frameborder="0"
    allowFullScreen="true">
</iframe>
```

## Resume-Ready Project Description

Built a universal CSV analysis dashboard using Python, Streamlit, Pandas, Matplotlib, and Scikit-learn. Implemented automatic column detection, data cleaning, KPI metrics, trend analysis, category analysis, distribution charts, correlation heatmap, Linear Regression forecasting, cleaned dataset export, and Power BI embed support.

## GitHub Project Description

Universal dataset analysis and forecasting dashboard built with Streamlit, Pandas, Matplotlib, and Scikit-learn. Upload any CSV, auto-detect column types, explore KPIs and charts, forecast future values, export cleaned data, and connect with Power BI.

## Suggested GitHub Topics

```text
streamlit, data-analysis, machine-learning, linear-regression, pandas, matplotlib, powerbi, csv-dashboard, data-science-project
```
