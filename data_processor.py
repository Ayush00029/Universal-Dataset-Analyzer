import pandas as pd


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
    """Load uploaded CSV file."""
    if uploaded_file is not None:
        return read_csv_with_fallback(uploaded_file)
    return None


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


def make_column_profile(raw_data, cleaned_data, date_columns, numeric_columns):
    """Create a simple profile table for every dataset column."""
    profile_rows = []

    for column in cleaned_data.columns:
        if column in date_columns:
            role = "Date"
        elif column in numeric_columns:
            role = "Numeric Metric"
        else:
            role = "Category / Text"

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
