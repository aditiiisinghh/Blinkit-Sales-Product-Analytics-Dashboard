import pandas as pd
import pytest
from datetime import date
from analytics import prepare, summarize, monthly, filter_dates

def test_revenue_and_groups():
    raw = pd.DataFrame([['2025-01-02','Milk','Dairy','A',2,5], ['2025-02-02','Milk','Dairy','B',3,5]], columns=['date','product','category','outlet','quantity','unit_price'])
    data = prepare(raw)
    assert data.revenue.sum() == 25
    assert summarize(data, 'category').iloc[0].units == 5
    assert monthly(data).tolist() == [10, 15]

def test_invalid_input():
    with pytest.raises(ValueError):
        prepare(pd.DataFrame({'date': []}))
    raw = pd.read_csv('data/sales.csv')
    raw.loc[0, 'quantity'] = -1
    with pytest.raises(ValueError):
        prepare(raw)
    raw['quantity'] = raw['quantity'].astype(object)
    raw.loc[0, 'quantity'] = 'bad'
    with pytest.raises(ValueError):
        prepare(raw)

def test_summary_rejects_unknown_dimension():
    data = prepare(pd.read_csv('data/sales.csv'))
    with pytest.raises(ValueError):
        summarize(data, 'unknown')


def test_filter_dates_includes_entire_boundary_days():
    data = prepare(pd.DataFrame([
        ['2025-01-01 23:59:00', 'A', 'C', 'X', 1, 2],
        ['2025-01-02 23:59:00', 'B', 'C', 'X', 1, 3],
        ['2025-01-03 00:00:00', 'C', 'C', 'X', 1, 4],
    ], columns=['date', 'product', 'category', 'outlet', 'quantity', 'unit_price']))
    result = filter_dates(data, date(2025, 1, 1), date(2025, 1, 2))
    assert result['product'].tolist() == ['A', 'B']
    assert filter_dates(data, date(2025, 2, 1), date(2025, 2, 2)).empty
    with pytest.raises(ValueError):
        filter_dates(data, date(2025, 1, 2), date(2025, 1, 1))
