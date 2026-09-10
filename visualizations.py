import matplotlib.pyplot as plt
import pandas as pd


def plot_line_chart(data, x_column, y_column, title, color="#2563eb"):
    """Plot line chart for trend analysis over time or sequence steps."""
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
    """Plot bar chart for categorical metrics."""
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(data[x_column].astype(str), data[y_column], color=color)
    ax.set_title(title)
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    return fig


def plot_histogram(data, metric_column):
    """Plot histogram distribution for a selected numerical column."""
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.hist(data[metric_column].dropna(), bins=25, color="#7c3aed", edgecolor="white")
    ax.set_title(f"{metric_column} Distribution")
    ax.set_xlabel(metric_column)
    ax.set_ylabel("Frequency")
    plt.tight_layout()
    return fig


def plot_correlation_heatmap(data, numeric_columns):
    """Plot annotated correlation matrix for numeric columns."""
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


def plot_forecast_chart(forecast_summary, forecast, x_column, metric_column, forecast_label):
    """Plot actual vs predicted metric values."""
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
    return fig
