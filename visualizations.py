import matplotlib.pyplot as plt
import pandas as pd


def set_chart_style(ax, fig):
    """Apply consistent modern dark theme styling to Matplotlib figures."""
    bg_color = "#0f172a"
    plot_bg = "#1e293b"

    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(plot_bg)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#334155")
    ax.spines["bottom"].set_color("#334155")

    ax.tick_params(colors="#94a3b8", labelsize=9)
    ax.xaxis.label.set_color("#cbd5e1")
    ax.yaxis.label.set_color("#cbd5e1")
    ax.title.set_color("#f8fafc")
    ax.title.set_fontsize(11)
    ax.title.set_weight("bold")
    ax.grid(True, linestyle="--", alpha=0.15, color="#94a3b8")


def plot_line_chart(data, x_column, y_column, title, color="#38bdf8"):
    """Plot line chart with gradient fill for trend analysis."""
    fig, ax = plt.subplots(figsize=(10, 4.2))
    set_chart_style(ax, fig)

    ax.plot(
        data[x_column],
        data[y_column],
        marker="o",
        markersize=6,
        color=color,
        linewidth=2.5,
        label=y_column,
    )
    ax.fill_between(data[x_column], data[y_column], color=color, alpha=0.15)

    ax.set_title(title, pad=12)
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    return fig


def plot_bar_chart(data, x_column, y_column, title, color="#10b981"):
    """Plot rounded bar chart for categorical metrics."""
    fig, ax = plt.subplots(figsize=(9, 4.2))
    set_chart_style(ax, fig)

    bars = ax.bar(
        data[x_column].astype(str),
        data[y_column],
        color=color,
        width=0.55,
        edgecolor="none",
        alpha=0.9,
    )

    ax.set_title(title, pad=12)
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    return fig


def plot_histogram(data, metric_column):
    """Plot histogram distribution for a numerical column."""
    fig, ax = plt.subplots(figsize=(9, 4.2))
    set_chart_style(ax, fig)

    ax.hist(
        data[metric_column].dropna(),
        bins=25,
        color="#a855f7",
        edgecolor="#1e293b",
        alpha=0.85,
    )

    ax.set_title(f"{metric_column} Distribution", pad=12)
    ax.set_xlabel(metric_column)
    ax.set_ylabel("Frequency")
    plt.tight_layout()
    return fig


def plot_correlation_heatmap(data, numeric_columns):
    """Plot annotated correlation heatmap with modern dark styling."""
    display_columns = numeric_columns[:8]
    correlation = data[display_columns].corr()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    set_chart_style(ax, fig)

    heatmap = ax.imshow(correlation, cmap="mako", vmin=-1, vmax=1)
    ax.set_xticks(range(len(display_columns)))
    ax.set_yticks(range(len(display_columns)))
    ax.set_xticklabels(display_columns, rotation=30, ha="right", color="#94a3b8")
    ax.set_yticklabels(display_columns, color="#94a3b8")

    for row in range(len(display_columns)):
        for col in range(len(display_columns)):
            value = correlation.iloc[row, col]
            label = "" if pd.isna(value) else f"{value:.2f}"
            ax.text(col, row, label, ha="center", va="center", fontsize=8.5, color="#f8fafc")

    ax.set_title("Correlation Heatmap", pad=12)
    cbar = fig.colorbar(heatmap, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.yaxis.set_tick_params(color="#cbd5e1", labelcolor="#cbd5e1")
    plt.tight_layout()
    return fig


def plot_forecast_chart(forecast_summary, forecast, x_column, metric_column, forecast_label):
    """Plot actual vs predicted metric values with modern styling."""
    fig, ax = plt.subplots(figsize=(10, 4.2))
    set_chart_style(ax, fig)

    ax.plot(
        forecast_summary[x_column],
        forecast_summary["Value"],
        marker="o",
        markersize=6,
        label=f"Historical {metric_column}",
        color="#38bdf8",
        linewidth=2.5,
    )
    ax.plot(
        forecast[x_column],
        forecast[forecast_label],
        marker="s",
        markersize=6,
        linestyle="--",
        label=forecast_label,
        color="#f43f5e",
        linewidth=2.5,
    )

    ax.set_title(f"Actual vs Predicted {metric_column}", pad=12)
    ax.set_xlabel(x_column)
    ax.set_ylabel(metric_column)

    legend = ax.legend(facecolor="#0f172a", edgecolor="#334155", fontsize=9)
    for text in legend.get_texts():
        text.set_color("#f8fafc")

    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    return fig
