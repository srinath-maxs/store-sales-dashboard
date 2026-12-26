import pandas as pd, plotly.express as px, streamlit as st
from cleaning import clean

st.set_page_config(page_title="Store Sales Dashboard", page_icon="💍", layout="wide")
st.markdown("<style>.block-container{padding-top:2.6rem;padding-bottom:1rem} "
            "[data-testid=stMetric]{background:#EEF6FC;border-radius:12px;padding:12px 16px}</style>", unsafe_allow_html=True)
BLUE, PALE = "#1F6FB2", "#A9D3F0"

@st.cache_data
def load(file):
    return clean(pd.read_csv(file))

with st.sidebar:
    st.title("Aurelle Jewellery")
    st.caption("Fictional store. Sample data, not real sales.")
    page = st.radio("Page", ["Overview", "Products", "Customers", "Data check"])
    up = st.file_uploader("Try your own CSV", type="csv")
try:
    data, log = load(up if up is not None else "sample_orders.csv")
except ValueError as e:
    st.error(str(e)); st.stop()

with st.sidebar:
    lo, hi = data["Order Date"].min().date(), data["Order Date"].max().date()
    dates = st.date_input("Dates", (lo, hi), lo, hi)
    chans = st.multiselect("Channel", sorted(data["Channel"].dropna().unique()), placeholder="All channels")
if len(dates) != 2:
    st.info("Pick an end date."); st.stop()
df = data[data["Order Date"].dt.date.between(*dates)]
if chans:
    df = df[df["Channel"].isin(chans)]
if df.empty:
    st.warning("No orders match these filters."); st.stop()

rs = lambda v: f"${v:,.0f}"
def style(fig, h=300, money=None):
    fig.update_layout(height=h, margin=dict(l=8, r=8, t=44, b=8), plot_bgcolor="white", showlegend=False,
                      xaxis_title=None, yaxis_title=None, font=dict(size=13), title_font_size=16)
    if money: fig.update_layout({f"{money}axis": dict(tickprefix="$", tickformat="~s", gridcolor="#E6EDF3")})
    return fig
def show(col, fig): col.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

orders = df["Order ID"].nunique(); rev = df["Revenue"].sum()
per_cust = df.groupby("Customer ID")["Order ID"].nunique()

if page == "Overview":
    st.subheader("Sales overview")
    a, b, c, d = st.columns(4)
    a.metric("Revenue", rs(rev)); b.metric("Orders", f"{orders:,}")
    c.metric("Average order", rs(rev / orders)); d.metric("Repeat customers", f"{(per_cust > 1).mean():.0%}")
    m = df.set_index("Order Date")["Revenue"].resample("MS").sum().reset_index()
    show(st, style(px.area(m, x="Order Date", y="Revenue", title="Revenue by month", color_discrete_sequence=[BLUE]), 250, "y"))
    l, r = st.columns(2)
    t = df.groupby("Product")["Revenue"].sum().nlargest(5).sort_values().reset_index()
    show(l, style(px.bar(t, x="Revenue", y="Product", orientation="h", title="Top 5 products", color_discrete_sequence=[BLUE]), 240, "x"))
    t = df.groupby("Channel")["Revenue"].sum().sort_values().reset_index()
    show(r, style(px.bar(t, x="Revenue", y="Channel", orientation="h", title="Where sales come from", color_discrete_sequence=[BLUE]), 240, "x"))
elif page == "Products":
    st.subheader("What sells")
    l, r = st.columns(2)
    t = df.groupby("Product")["Revenue"].sum().sort_values().reset_index()
    show(l, style(px.bar(t, x="Revenue", y="Product", orientation="h", title="Revenue by product", color_discrete_sequence=[BLUE]), 420, "x"))
    t = df.assign(Month=df["Order Date"].dt.strftime("%Y-%m")).pivot_table(index="Category", columns="Month", values="Quantity", aggfunc="sum", fill_value=0)
    t.columns = [pd.Timestamp(c).strftime("%b") if df["Order Date"].dt.year.nunique() == 1 else c for c in t.columns]
    show(r, style(px.imshow(t, title="Units sold by category and month", color_continuous_scale=["#F3F9FD", BLUE], aspect="auto", text_auto=True), 420).update_coloraxes(showscale=False))
    t = df.groupby(["Product", "Category"]).agg(Units=("Quantity", "sum"), Orders=("Order ID", "nunique"), Revenue=("Revenue", "sum")).reset_index().sort_values("Revenue", ascending=False)
    st.dataframe(t, hide_index=True, width="stretch", height=180, column_config={"Revenue": st.column_config.NumberColumn(format="dollar")})
elif page == "Customers":
    st.subheader("Who comes back")
    cr = df.groupby("Customer ID")["Revenue"].sum()
    rep = per_cust[per_cust > 1].index
    a, b, c = st.columns(3)
    a.metric("Customers", f"{len(per_cust):,}"); b.metric("Bought more than once", f"{len(rep):,}")
    c.metric("Revenue from repeat customers", f"{cr[rep].sum() / rev:.0%}")
    l, r = st.columns(2)
    t = per_cust.clip(upper=5).value_counts().sort_index().rename_axis("n").reset_index(name="Customers")
    t["Orders placed"] = t["n"].map(lambda n: "5+" if n == 5 else str(n))
    show(l, style(px.bar(t, x="Orders placed", y="Customers", title="Customers by number of orders", color_discrete_sequence=[BLUE], text_auto=True).update_xaxes(type="category"), 330))
    t = df.groupby("Country")["Revenue"].sum().sort_values().reset_index()
    show(r, style(px.bar(t, x="Revenue", y="Country", orientation="h", title="Revenue by country", color_discrete_sequence=[BLUE]), 330, "x"))
else:
    st.subheader("What was fixed in the file")
    st.dataframe(pd.DataFrame(log.items(), columns=["Fix", "Rows"]), hide_index=True, width="stretch")
    st.download_button("Download the cleaned file", data.to_csv(index=False).encode("utf-8-sig"), "cleaned_orders.csv", "text/csv")
