import io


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
