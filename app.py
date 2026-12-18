from pathlib import Path
import pandas as pd
import streamlit as st
from analytics import prepare, summarize, monthly

st.set_page_config(page_title='Retail Sales Analytics', layout='wide')
st.title('Retail sales analytics')
st.caption('Independent demonstration using synthetic retail transactions')
uploaded = st.file_uploader('Optional CSV with the sample column layout', type='csv')
try:
    data = prepare(pd.read_csv(uploaded if uploaded else Path(__file__).parent / 'data/sales.csv'))
except (ValueError, pd.errors.ParserError) as exc:
    st.error(str(exc))
    st.stop()
categories = st.sidebar.multiselect('Category', sorted(data.category.unique()), default=sorted(data.category.unique()))
outlets = st.sidebar.multiselect('Outlet', sorted(data.outlet.unique()), default=sorted(data.outlet.unique()))
filtered = data[data.category.isin(categories) & data.outlet.isin(outlets)]
if filtered.empty:
    st.info('Select at least one category and outlet with matching sales.')
    st.stop()
left, right = st.columns(2)
left.metric('Revenue', f'{filtered.revenue.sum():,.2f}')
right.metric('Units sold', f'{filtered.quantity.sum():,.0f}')
st.subheader('Monthly revenue')
st.line_chart(monthly(filtered))
for dimension in ['category', 'outlet', 'product']:
    st.subheader(f'Revenue by {dimension}')
    table = summarize(filtered, dimension)
    st.bar_chart(table.set_index(dimension)['revenue'])
    st.dataframe(table, hide_index=True)
leader = summarize(filtered, 'category').iloc[0]
st.info(f"Leading category: {leader['category']} ({leader['revenue']:,.2f} revenue).")
