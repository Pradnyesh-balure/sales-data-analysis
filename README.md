# Sales Data Analysis Dashboard

An interactive sales dashboard built with Python, Pandas, and Streamlit. The project generates sample sales data, cleans it, calculates revenue and profit metrics, and displays the results in a browser dashboard.

## Author

Built by [Balure Pradnyesh Piraji](https://github.com/Pradnyesh-balure).

## Features

- Reproducible sample sales data
- Data quality checks and cleaning
- Revenue, cost, profit, and profit-margin calculations
- Dashboard filters for dates, categories, regions, cities, and payment methods
- Charts and filtered CSV download

## Run locally

From the project directory, create and activate a virtual environment, then install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Generate and process the sample data:

```powershell
python -m src.generate_dataset
python -m src.data_cleaning
python -m src.sales_analysis
```

Start the dashboard:

```powershell
python -m streamlit run dashboard\app.py
```

Streamlit opens the dashboard in your browser, usually at `http://localhost:8501`.

The CSV files in `dataset/` contain generated sample data. Do not commit real customer or other sensitive data.
