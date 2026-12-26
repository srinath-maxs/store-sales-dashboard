"""Creates a made-up orders file for a fictional jewellery store. No real customers or sales."""
import numpy as np, pandas as pd

rng = np.random.default_rng(7)
PRODUCTS = [  # name, category, price in dollars, popularity
    ("Mini Hoops", "Hoops", 16, 16), ("Twist Hoops", "Hoops", 20, 12), ("Chunky Hoops", "Hoops", 24, 8),
    ("Pearl Studs", "Studs", 14, 15), ("Star Studs", "Studs", 12, 10), ("Knot Studs", "Studs", 15, 7),
    ("Leaf Drops", "Drops", 22, 9), ("Bar Drops", "Drops", 19, 6),
    ("Ear Cuff", "Cuffs", 13, 8), ("Everyday Set of 3", "Sets", 39, 9),
]
CHANNELS, CP = ["Instagram", "Website", "WhatsApp", "Pop-up stall"], [.44, .29, .17, .10]
CITIES, CI = ["United States", "United Kingdom", "Canada", "Australia", "Germany", "India"], [.34, .21, .14, .12, .10, .09]
SEASON = {1: .85, 2: 1.15, 3: .95, 4: .9, 5: .95, 6: .8, 7: .85, 8: 1.1, 9: 1.05, 10: 1.5, 11: 1.6, 12: 1.35}

rows, customers, oid, cid = [], [], 1001, 1
pop = np.array([p[3] for p in PRODUCTS], float); pop /= pop.sum()
for i, day in enumerate(pd.date_range("2025-01-01", "2025-12-31")):
    rate = 3.6 * SEASON[day.month] * (1 + .55 * i / 365) * (1.25 if day.dayofweek >= 5 else 1)
    for _ in range(rng.poisson(rate)):
        if customers and rng.random() < .27:
            c = customers[rng.integers(len(customers))]
        else:
            c = (f"C{cid:04d}", str(rng.choice(CITIES, p=CI))); customers.append(c); cid += 1
        ch = str(rng.choice(CHANNELS, p=CP))
        disc = int(rng.choice([0, 10, 15], p=[.72, .18, .10]))
        for k in rng.choice(len(PRODUCTS), size=int(rng.choice([1, 2, 3], p=[.66, .26, .08])), replace=False, p=pop):
            n, cat, price, _ = PRODUCTS[k]
            q = int(rng.choice([1, 2], p=[.9, .1]))
            rows.append([f"#{oid}", day.date().isoformat(), c[0], c[1], ch, n, cat, q, price, disc])
        oid += 1
cols = ["Order ID", "Order Date", "Customer ID", "Country", "Channel", "Product", "Category", "Quantity", "Unit Price", "Discount %"]
df = pd.DataFrame(rows, columns=cols)

# Make it messy on purpose, the way a real export is
df = df.astype({"Unit Price": object})
i = rng.choice(len(df), 140, replace=False); df.loc[i, "Channel"] = df.loc[i, "Channel"].str.lower() + " "
i = rng.choice(len(df), 120, replace=False); df.loc[i, "Product"] = df.loc[i, "Product"].str.upper()
i = rng.choice(len(df), 90, replace=False); df.loc[i, "Unit Price"] = df.loc[i, "Unit Price"].map(lambda v: f"${v}")
i = rng.choice(len(df), 40, replace=False); df.loc[i, "Country"] = np.nan
df = pd.concat([df, df.sample(35, random_state=7)]).sample(frac=1, random_state=7)
df.to_csv("sample_orders.csv", index=False)
print(len(df), "rows written")
