# VENTUREMIND

Your business data. Your next big decision.

VENTUREMIND is a Streamlit business-intelligence application for restaurants and cafes. It analyses sales records, optional ingredient costs, menu performance, trends and decision opportunities.

## Included workspaces

- Home dashboard
- Sales Analytics
- Menu Intelligence
- Profitability
- Decision Centre
- Decision Simulator
- Data Quality
- AI Analyst

## Files

- `app.py`: application shell, navigation and workspace rendering
- `data_engine.py`: upload parsing, validation and cleaning
- `analytics.py`: shared business calculations
- `decisions.py`: decision findings and scenario simulator
- `ai_engine.py`: Gemini integration
- `requirements.txt`: dependencies
- `sample_sales.csv`: sample sales records
- `sample_costs.csv`: sample ingredient costs

## Run on Streamlit Community Cloud

1. Upload all project files to the root of your GitHub repository.
2. Ensure `requirements.txt` is included.
3. In Streamlit Community Cloud, deploy the repository and select `app.py`.
4. In the app's Settings > Secrets, add:

```toml
GEMINI_API_KEY = "your-key"
```

Never commit your API key to GitHub. AI Analyst features require a Gemini key; the non-AI dashboard works without it.

## Sales file format

Required columns:

`order_date, order_id, item, quantity, unit_price`

Supported formats: CSV and XLSX.

## Optional cost file format

Required columns:

`item, unit_cost`

Cost values should represent ingredient cost per sold unit for the matching menu item. Profitability calculations only deduct these supplied costs. They do not calculate net profit or account for rent, wages, utilities, taxes, delivery fees or other operating expenses.

## Important notes

- The simulator shows hypothetical estimates, not predictions.
- Sales patterns describe the uploaded records and do not prove why a change happened.
- Do not upload personal or sensitive customer information.
- Test the app with your own sample data before using it for business decisions.
