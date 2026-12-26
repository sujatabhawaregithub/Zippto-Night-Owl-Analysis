# Zippto Night Owl Analysis

An end-to-end data analysis of Zippto's late-night grocery delivery operations across four cities.

## Objective
Evaluate late-night profitability, customer behaviour and the impact of free delivery.

## Tools
Python, Pandas, NumPy, SciPy, Plotly, Streamlit and Jupyter Notebook.

## Key Findings
- Day contribution margin: **₹94.86/order**
- Night contribution margin: **−₹24.16/order**
- Free delivery increased order frequency by **14.79%**.
- Free delivery reduced contribution margin per assigned user by **₹19.16**.

## Recommendation
Avoid blanket free delivery. Focus on improving late-night operational efficiency and profitability.

## Project Files
- `notebooks/` – Data analysis
- `dashboard/` – Streamlit dashboard
- `reports/` – CFO memo
- `data/` – Local datasets (not included in the public repository)

## Run Dashboard

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```
