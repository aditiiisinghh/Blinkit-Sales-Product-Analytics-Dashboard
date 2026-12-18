from pathlib import Path
import pandas as pd
import streamlit as st
from analytics import prepare, summarize, monthly, filter_dates

st.set_page_config(page_title='Retail Sales Analytics', layout='wide')
st.title('Retail sales analytics')
st.caption('Independent demonstration using synthetic retail transactions')
uploaded = st.file_uploader('Optional CSV with the sample column layout', type='csv')
try:
    data = prepare(pd.read_csv(uploaded if uploaded else Path(__file__).parent / 'data/sales.csv'))
except (ValueError, pd.errors.ParserError) as exc:
    st.error(str(exc))
    st.stop()
if data.empty:
    st.info('The CSV contains no transactions.')
    st.stop()
first_date, last_date = data.date.min().date(), data.date.max().date()
dates = st.sidebar.date_input('Transaction dates', value=(first_date, last_date), min_value=first_date, max_value=last_date)
categories = st.sidebar.multiselect('Category', sorted(data.category.unique()), default=sorted(data.category.unique()))
outlets = st.sidebar.multiselect('Outlet', sorted(data.outlet.unique()), default=sorted(data.outlet.unique()))
if len(dates) != 2:
    st.info('Select both a start and an end date.')
    st.stop()
filtered = filter_dates(data, dates[0], dates[1])
filtered = filtered[filtered.category.isin(categories) & filtered.outlet.isin(outlets)]
if filtered.empty:
    st.info('Select at least one category and outlet with matching sales.')
    st.stop()
left, right = st.columns(2)
left.metric('Revenue', f'{filtered.revenue.sum():,.2f}')
right.metric('Units sold', f'{filtered.quantity.sum():,.0f}')
st.download_button('Download filtered transactions', filtered.to_csv(index=False).encode('utf-8'), 'filtered-sales.csv', 'text/csv')
st.subheader('Monthly revenue')
st.line_chart(monthly(filtered))
for dimension in ['category', 'outlet', 'product']:
    st.subheader(f'Revenue by {dimension}')
    table = summarize(filtered, dimension)
    st.bar_chart(table.set_index(dimension)['revenue'])
    st.dataframe(table, hide_index=True)
leader = summarize(filtered, 'category').iloc[0]
st.info(f"Leading category: {leader['category']} ({leader['revenue']:,.2f} revenue).")
