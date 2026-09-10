import pandas as pd
from sklearn.linear_model import LinearRegression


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
    """Train Linear Regression and predict future values."""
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
