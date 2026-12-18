import pandas as pd
import pytest
from analytics import prepare, summarize, monthly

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
