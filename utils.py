"""
Utility functions for the Spend Intelligence Agent
Handles data loading, validation, and formatting operations
"""

import pandas as pd
from datetime import datetime


def load_spend_data(file_source):
    """
    Load spending data from CSV file or uploaded file object.
    Returns cleaned dataframe or None if something goes wrong.
    """
    try:
        if isinstance(file_source, str):
            # it's a file path
            spend_df = pd.read_csv(file_source)
        else:
            # probably a streamlit UploadedFile object
            spend_df = pd.read_csv(file_source)

        return spend_df
    except Exception as err:
        print(f"Couldn't load the data: {err}")
        return None


def validate_columns(df):
    """
    Check if the dataframe has all required columns.
    Returns tuple: (is_valid, missing_columns)
    """
    required_cols = ['invoice_id', 'vendor', 'category', 'amount', 'date']
    actual_cols = [col.lower().strip() for col in df.columns]

    missing = []
    for col in required_cols:
        if col not in actual_cols:
            missing.append(col)

    if missing:
        return False, missing
    return True, []


def clean_dataframe(df):
    """
    Basic cleaning - standardize column names, handle missing values,
    convert date column to datetime, etc.
    """
    # lowercase all column names for consistency
    df.columns = [c.lower().strip() for c in df.columns]

    # remove rows where amount is missing or zero (those are useless for analysis)
    df = df[df['amount'].notna()]
    df = df[df['amount'] > 0]

    # convert date to datetime if it isn't already
    if df['date'].dtype == 'object':
        df['date'] = pd.to_datetime(df['date'], errors='coerce')

    # strip whitespace from vendor names (common issue in real data)
    df['vendor'] = df['vendor'].str.strip()
    df['category'] = df['category'].str.strip()

    return df.reset_index(drop=True)


def format_currency(amount):
    """
    Format amount as Indian Rupees with proper comma placement.
    Indian numbering: 1,00,000 instead of 100,000
    """
    if amount >= 10000000:  # 1 crore+
        return f"₹{amount/10000000:.2f} Cr"
    elif amount >= 100000:  # 1 lakh+
        return f"₹{amount/100000:.2f} L"
    else:
        # just show with commas
        return f"₹{amount:,.0f}"


def format_inr_full(amount):
    """
    Full format with proper Indian number system commas.
    This is trickier than it looks...
    """
    if amount < 0:
        return "-" + format_inr_full(abs(amount))

    amount_str = str(int(amount))

    if len(amount_str) <= 3:
        return f"₹{amount_str}"

    # last 3 digits stay together, rest grouped in 2s
    last_three = amount_str[-3:]
    remaining = amount_str[:-3]

    # add commas every 2 digits for the remaining part
    result = ""
    while len(remaining) > 2:
        result = "," + remaining[-2:] + result
        remaining = remaining[:-2]
    result = remaining + result

    return f"₹{result},{last_three}"


def get_date_range(df):
    """
    Get the date range of the dataset for display purposes
    """
    min_date = df['date'].min()
    max_date = df['date'].max()

    # handle if dates couldn't be parsed
    if pd.isna(min_date) or pd.isna(max_date):
        return "Date range unavailable"

    return f"{min_date.strftime('%b %Y')} to {max_date.strftime('%b %Y')}"


def calculate_percentage(part, whole):
    """Simple percentage calculation with safety check"""
    if whole == 0:
        return 0
    return round((part / whole) * 100, 1)
