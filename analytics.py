"""Pure data transformations for the retail dashboard."""
import math
import sqlite3

import pandas as pd

REQUIRED = {'date', 'product', 'category', 'outlet', 'quantity', 'unit_price'}

def parse_transaction_dates(values):
    """Keep each transaction's local date and time, including mixed offsets."""
    try:
        parsed = pd.to_datetime(values, format='mixed', errors='coerce')
        if isinstance(parsed.dtype, pd.DatetimeTZDtype):
            return parsed.dt.tz_localize(None)
        if pd.api.types.is_datetime64_any_dtype(parsed.dtype):
            return parsed
    except ValueError:
        pass  # Mixed offsets require parsing each value independently.

    def local_timestamp(value):
        timestamp = pd.to_datetime(value, format='mixed', errors='coerce')
        if pd.isna(timestamp):
            return pd.NaT
        return timestamp.tz_localize(None) if timestamp.tzinfo else timestamp
    return pd.to_datetime(values.map(local_timestamp), errors='coerce')

def prepare(frame):
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError(f'Missing columns: {sorted(missing)}')
    data = frame.copy()
    data['date'] = parse_transaction_dates(data['date'])
    for column in ['quantity', 'unit_price']:
        data[column] = pd.to_numeric(data[column], errors='coerce').astype(float)
    if data[list(REQUIRED)].isna().any().any():
        raise ValueError('Required fields cannot be empty or invalid')
    if not all(math.isfinite(value) for col in ['quantity', 'unit_price'] for value in data[col]):
        raise ValueError('Quantity and price must be finite')
    if (data[['quantity', 'unit_price']] < 0).any().any():
        raise ValueError('Quantity and price must be nonnegative')
    data['revenue'] = data['quantity'] * data['unit_price']
    if not all(math.isfinite(value) for value in data['revenue']):
        raise ValueError('Revenue must be finite')
    return data

def summarize(data, dimension):
    if dimension not in {'product', 'category', 'outlet'}:
        raise ValueError('Unsupported dimension')
    # Dimension names come from the fixed allowlist above.
    with sqlite3.connect(':memory:') as connection:
        data.to_sql('sales', connection, index=False)
        return pd.read_sql_query(
            f'SELECT {dimension}, SUM(revenue) AS revenue, SUM(quantity) AS units '
            f'FROM sales GROUP BY {dimension} ORDER BY revenue DESC, {dimension} ASC',
            connection,
        )

def monthly(data):
    return data.groupby(data['date'].dt.to_period('M').astype(str))['revenue'].sum().sort_index()


def filter_dates(data, start, end):
    """Return transactions on both boundary dates and between them."""
    if start > end:
        raise ValueError('Start date must not follow end date')
    dates = data['date'].dt.date
    return data.loc[(dates >= start) & (dates <= end)].copy()
