# Universal Dataset Analysis & Forecasting Dashboard

A modern, domain-agnostic Streamlit analytics dashboard that can ingest and analyze almost any CSV dataset. It automatically cleans dirty data, detects date, numeric, and categorical columns, and renders interactive KPI cards, exploratory visualizations, time-series forecasting, and Power BI export capabilities.

The app works with any uploaded CSV file containing at least one numeric column for metric analysis, dynamically adjusting trend and forecast models based on the detected schema.

---

## ✨ Features

- **CSV File Ingestion:** Upload any standard CSV file (supports multi-encoding reads like `UTF-8`, `Latin-1`, and `CP1252`).
- **Automated Schema Classification:**
  - Date / Timestamp columns
  - Numerical Metric columns (with automatic string cleaning for `$`, `%`, and `,`)
  - Categorical / Text columns
- **Robust Data Cleaning:** Missing value imputation, spaces trimming, and duplicate column header resolution.
- **Dataset Overview Metrics:** Rows, Columns, Missing Values count, and Duplicate Rows count.
- **Dynamic KPI Tracking:** Total, Average, and Maximum aggregations for any selected metric.
- **Exploratory Visualizations:**
  - Time-series trend chart (with monthly resampling)
  - Top-10 category breakdown bar chart
  - Numerical value distribution histogram
  - Annotated correlation matrix heatmap
- **Machine Learning Forecasting:** Time-series forecasting using Scikit-learn's `LinearRegression` model across user-selected monthly horizons or row index steps.
- **Power BI Integration:** Cleaned CSV data exporter and built-in iframe report viewer.

---

## 📁 Project Structure

```text
universal-dataset-analyzer/
│── app.py                 # Streamlit UI presentation layer & page routing
│── config.py              # Centralized settings, constants & dark-mode CSS styling
│── data_processor.py      # Multi-encoding ingestion, schema detection & data cleaning
│── forecasting.py         # Data summary aggregations & Scikit-learn Linear Regression model
│── visualizations.py      # Matplotlib plotting engine (Line, Bar, Histogram, Heatmap, Forecast)
│── utils.py               # Reusable helper utilities (Formatting, column picker, CSV export stream)
│── requirements.txt       # Project dependencies
└── README.md              # Project documentation
```

---

## ⚙️ How It Works

1. Upload any CSV file using the file uploader in the sidebar.
2. The data processing engine cleans column headers, handles missing values, and strips text formatting from numeric-like strings.
3. Automatically classifies column types into Dates, Metrics, and Categories.
4. Select desired metrics, date ranges, aggregations (`sum`, `mean`, `count`), and forecast horizons from the sidebar controls.
5. The dashboard dynamically updates all charts and machine learning predictions.

---

## 🚀 How To Run

1. **Create and activate a virtual environment:**

   ```bash
   py -3 -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Start the Streamlit application:**

   ```bash
   py -3 -m streamlit run app.py
   ```

4. **Open the local URL shown in your terminal:**

   ```text
   http://localhost:8501
   ```

---

## 🔮 Forecasting Approach

The forecasting module uses Scikit-learn's `LinearRegression`:

- **Date-Based Datasets:** Aggregates the target metric monthly and predicts future values across user-selected calendar months.
- **Non-Date Datasets:** Aggregates by row order (`Step`) and projects predictions across future sequence steps.

---

## 🔌 Power BI Integration

Use the **Power BI Integration** page to export sanitized CSV datasets (`cleaned_dataset_for_power_bi.csv`) ready for Power BI Desktop ingestion. You can also paste your published Power BI embed URL into the app to view live reports directly inside the dashboard viewport.

---

## 📄 Resume Description

> Built a universal CSV analysis and forecasting dashboard using Python, Streamlit, Pandas, Matplotlib, and Scikit-learn. Implemented automated schema classification, encoding fallback ingestion, dynamic EDA visualizations, Linear Regression time-series forecasting, and Power BI integration.

---

## 🏷️ GitHub Topics

```text
streamlit, data-analysis, machine-learning, linear-regression, pandas, matplotlib, powerbi, csv-dashboard, data-science
```
