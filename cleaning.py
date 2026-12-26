import pandas as pd

REQUIRED = ["Order ID", "Order Date", "Customer ID", "Country", "Channel", "Product", "Category", "Quantity", "Unit Price", "Discount %"]

def clean(raw: pd.DataFrame):
    """Return the cleaned orders and a short log of what was fixed."""
    missing = [c for c in REQUIRED if c not in raw.columns]
    if missing:
        raise ValueError("The file is missing these columns: " + ", ".join(missing))
    df, log = raw.copy(), {}
    before = len(df); df = df.drop_duplicates(); log["Duplicate rows removed"] = before - len(df)

    def tidy(col):
        """Match values whatever their capitals or spaces, keeping the most common spelling."""
        key = df[col].astype("string").str.strip().str.lower()
        best = df[col].astype("string").str.strip().groupby(key).agg(lambda s: s.value_counts().index[0])
        new = key.map(best); n = int((new != df[col]).fillna(False).sum()); df[col] = new
        return n
    log["Channel names tidied"] = tidy("Channel")
    log["Product names tidied"] = tidy("Product")
    price = pd.to_numeric(df["Unit Price"].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce")
    log["Prices turned into numbers"] = int(df["Unit Price"].astype(str).str.contains("[^\\d.]").sum()); df["Unit Price"] = price
    log["Missing countries marked Unknown"] = int(df["Country"].isna().sum()); df["Country"] = df["Country"].fillna("Unknown")
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    bad = df[["Order Date", "Unit Price", "Quantity"]].isna().any(axis=1)
    log["Unreadable rows dropped"] = int(bad.sum()); df = df[~bad].copy()
    df["Revenue"] = df["Quantity"] * df["Unit Price"] * (1 - df["Discount %"].fillna(0) / 100)
    return df.sort_values("Order Date").reset_index(drop=True), log
