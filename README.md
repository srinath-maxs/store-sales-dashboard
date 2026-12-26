# Store Sales Dashboard

A Streamlit dashboard that cleans a store's order file and shows sales, best products and repeat customers.

**Aurelle Jewellery is a fictional store and every order in `sample_orders.csv` is made up.**

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```

## Pages
- **Overview:** revenue, orders, average order, repeat customers, monthly trend
- **Products:** revenue by product, units by category and month
- **Customers:** how many come back, revenue by country
- **Data check:** what was fixed in the file, and the cleaned file to download

You can upload another CSV with the same column names in the sidebar.

## Deploy it
Push this folder to GitHub, then on share.streamlit.io choose the repo and set the main file to `app.py`.
