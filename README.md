# Retail Sales & Product Analytics

Explore sales, products, categories and outlets using a Streamlit dashboard and the existing Power BI report.

![Original Power BI dashboard preview](BlinkIT_Dashboard.png)

The original report notes are preserved in [POWERBI.md](POWERBI.md).

## Getting started

Prerequisites include Python 3.12 or newer. Run the following from the repository root.

```sh
python -m pip install -r requirements.txt
streamlit run app.py
```

## Usage

The included CSV is synthetic and released under this repository’s MIT license. Upload a CSV with date, product, category, outlet, quantity and unit_price columns. Revenue is quantity multiplied by unit price. The Power BI report and preview are retained from the original project.

Dates and timestamps are grouped by their source calendar day. Explicit timezone offsets are preserved as local wall time when assigning transactions to days.

Use the sidebar to select a date range, categories and outlets. The download button exports the matching transactions as CSV, including computed revenue.

## Architecture

analytics.py validates transactions and runs grouped SQL queries in an in-memory SQLite database. app.py renders the dashboard. data/sales.csv supplies synthetic transactions. tests/ covers aggregation and validation.

## Verification

```sh
python -m pytest
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for local checks and issue guidance.

## License and attribution

Code is available under the [MIT License](LICENSE). Dependencies retain their respective licenses. This is an independent educational implementation by Aditi Singh.
