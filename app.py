import base64
import os
import re

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dhruv Rathod's Dashboard", page_icon="📊", layout="wide")

NAVY = "#12315F"
BLUE_COLORS = ["#1E4E9C", "#3B82D6", "#7FB3E8", "#C9A227", "#A8D0F0",
               "#0F2D5E", "#E0B84C", "#5B9BD5"]
BLUE = "#2F6FB5"
GOLD = "#C9A227"
FINANCE_COLUMNS = ["Date", "Type", "Category", "Amount"]
EMPLOYEE_COLUMNS = ["Employee ID", "Department", "Region", "Salary (INR)"]

APP_DIR = os.path.dirname(os.path.abspath(__file__))


# ---------- Look and feel ----------
def find_background():
    """Finds an image in the app folder. Files starting with 'background' are preferred."""
    exts = (".png", ".jpg", ".jpeg", ".webp")
    files = [fn for fn in os.listdir(APP_DIR) if fn.lower().endswith(exts)]
    files.sort(key=lambda n: (not n.lower().startswith("background"), n.lower()))
    return files[0] if files else None


def background_css() -> str:
    name = find_background()
    if name:
        ext = name.rsplit(".", 1)[1].lower().replace("jpg", "jpeg")
        with open(os.path.join(APP_DIR, name), "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode()
        return (f"background-image: url('data:image/{ext};base64,{b64}');"
                "background-size: cover; background-position: center; "
                "background-attachment: fixed;")
    return ("background: linear-gradient(135deg, #dcecfb 0%, #fdf8ec 50%, "
            "#cfe3f8 100%); background-attachment: fixed;")


st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Poppins:wght@400;500;600&display=swap');

    .stApp {{ {background_css()} }}
    html, body, [class*="css"], .stMarkdown, p, label, span {{ font-family: 'Poppins', sans-serif; }}
    .stApp, .stApp p, .stApp label, .stApp span, .stApp li {{ color: {NAVY}; }}
    header[data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stAppViewContainer"] {{ background: transparent; }}

    [data-testid="stSidebar"] {{
        background: rgba(255, 255, 255, 0.78);
        backdrop-filter: blur(6px);
        border-right: 2px solid #E0B84C55;
    }}

    .hero {{
        text-align: center;
        padding: 26px 20px 20px 20px;
        margin-bottom: 18px;
        background: rgba(255, 255, 255, 0.74);
        border: 1px solid #E0B84C88;
        border-radius: 22px;
        box-shadow: 0 8px 30px rgba(30, 78, 156, 0.15);
    }}
    .hero h1 {{
        font-family: 'Playfair Display', serif;
        font-size: 2.3rem;
        letter-spacing: 2px;
        color: {NAVY};
        margin: 0 !important; padding: 0 !important; line-height: 1.2 !important;
    }}
    .hero .line {{
        width: 120px; height: 3px; margin: 10px auto;
        background: linear-gradient(90deg, transparent, #C9A227, transparent);
    }}
    .hero p {{ margin: 0; font-size: 1rem; color: #3B5C8F; }}

    [data-testid="stMetric"] {{
        background: rgba(255, 255, 255, 0.85);
        border: 1px solid #E0B84C66;
        border-left: 6px solid #3B82D6;
        border-radius: 16px;
        padding: 14px 18px;
        box-shadow: 0 4px 16px rgba(30, 78, 156, 0.12);
    }}
    [data-testid="stMetricValue"] {{ color: {NAVY}; font-weight: 600; font-size: 1.6rem !important; }}
    [data-testid="stMetricValue"] * {{
        overflow: visible !important; text-overflow: clip !important; white-space: nowrap !important;
    }}

    [data-testid="stPlotlyChart"] {{
        background: rgba(255, 255, 255, 0.85);
        border-radius: 16px;
        padding: 8px;
        box-shadow: 0 4px 16px rgba(30, 78, 156, 0.10);
    }}

    h2, h3 {{
        font-family: 'Playfair Display', serif; color: {NAVY};
        display: inline-block;
        background: rgba(255, 255, 255, 0.78);
        padding: 4px 14px !important;
        border-radius: 12px;
    }}
    hr {{ border-color: #E0B84C66; }}

    /* Sidebar: always light and readable */
    [data-testid="stSidebar"], [data-testid="stSidebar"] * {{ color: {NAVY}; }}
    [data-testid="stSidebar"] [data-baseweb="input"],
    [data-testid="stSidebar"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] [data-baseweb="base-input"],
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="select"] > div > div,
    [data-testid="stSidebar"] [data-testid="stDateInput"] div[data-baseweb] {{
        background-color: #FFFFFF !important; border-color: #9DC3EC !important;
    }}
    [data-testid="stSidebar"] input {{
        color: {NAVY} !important; -webkit-text-fill-color: {NAVY} !important;
        background-color: #FFFFFF !important;
    }}
    [data-testid="stSidebar"] [data-baseweb="select"] svg,
    [data-testid="stSidebar"] [data-testid="stDateInput"] svg {{ fill: {NAVY} !important; color: {NAVY} !important; }}
    [data-testid="stSidebar"] [data-baseweb="tag"] {{ background-color: #1E4E9C !important; }}
    [data-testid="stSidebar"] [data-baseweb="tag"] * {{ color: #FFFFFF !important; fill: #FFFFFF !important; }}
    [data-testid="stSidebar"] [data-testid="stAlertContainer"],
    [data-testid="stSidebar"] [data-testid="stAlert"],
    [data-testid="stSidebar"] [role="alert"] {{
        background-color: #EAF3FC !important; border: 1px solid #3B82D6 !important; border-radius: 12px !important;
    }}
    [data-testid="stSidebar"] [data-testid="stAlertContainer"] *,
    [data-testid="stSidebar"] [role="alert"] * {{ color: {NAVY} !important; }}
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
        background-color: #EAF3FC !important; border: 1.5px dashed #3B82D6 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] * {{ color: {NAVY} !important; }}
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {{
        background-color: #FFFFFF !important; border: 1px solid #3B82D6 !important;
    }}
    [data-baseweb="popover"] *, [data-baseweb="calendar"] * {{ color: {NAVY} !important; }}
    [data-baseweb="popover"] ul, [data-baseweb="popover"] li,
    [data-baseweb="calendar"], [data-baseweb="calendar"] div {{ background-color: #FFFFFF !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)


def style_fig(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Poppins, sans-serif", color=NAVY, size=13),
        legend=dict(font=dict(color=NAVY), title_font=dict(color=NAVY)),
        colorway=BLUE_COLORS,
        margin=dict(l=10, r=10, t=30, b=10),
    )
    axis = dict(gridcolor="rgba(30,78,156,0.15)", tickfont=dict(color=NAVY),
                title_font=dict(color=NAVY), linecolor="rgba(30,78,156,0.35)")
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


def show(fig):
    st.plotly_chart(style_fig(fig), width="stretch")


def money(x: float) -> str:
    return f"₹{x:,.0f}"


def short_money(x: float) -> str:
    """Compact rupee format: 1.2 Cr, 45.3 L, 12.5 K."""
    a = abs(x)
    if a >= 1e7:
        return f"₹{x / 1e7:.2f} Cr"
    if a >= 1e5:
        return f"₹{x / 1e5:.2f} L"
    if a >= 1e3:
        return f"₹{x / 1e3:.1f} K"
    return f"₹{x:,.0f}"


# ---------- Loading data ----------
def detect_kind(df: pd.DataFrame):
    cols = {str(c).strip().lower() for c in df.columns}
    if {c.lower() for c in EMPLOYEE_COLUMNS} <= cols:
        return "employee"
    if {c.lower() for c in FINANCE_COLUMNS} <= cols:
        return "finance"
    return None


def load_upload(uploaded):
    """Returns (dataframe, kind). For Excel files, finds the sheet that holds the data."""
    if uploaded.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded)
        return df, detect_kind(df)
    sheets = pd.read_excel(uploaded, sheet_name=None)
    for name, df in sheets.items():
        kind = detect_kind(df)
        if kind:
            return df, kind
    first = next(iter(sheets.values()))
    return first, None


def make_sample_finance() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    rows = []
    months = pd.date_range("2026-01-01", "2026-12-01", freq="MS")
    plan = {"Rent": (15000, 15000), "Groceries": (5000, 8000), "Transport": (1500, 3000),
            "Dining Out": (1500, 5000), "Utilities": (1800, 3200),
            "Entertainment": (800, 3500), "Shopping": (1000, 7000), "Health": (500, 3000)}
    for m in months:
        rows.append([m, "Income", "Salary", 60000, "Monthly salary"])
        if rng.random() < 0.4:
            rows.append([m + pd.Timedelta(days=int(rng.integers(5, 25))), "Income",
                         "Freelance", int(rng.integers(3000, 12000)), "Side project"])
        for cat, (low, high) in plan.items():
            n = 1 if cat in ("Rent", "Utilities") else int(rng.integers(2, 5))
            for _ in range(n):
                amt = int(rng.integers(low, high + 1)) if cat in ("Rent", "Utilities") else \
                    int(rng.integers(low // n, high // n + 1))
                rows.append([m + pd.Timedelta(days=int(rng.integers(1, 28))), "Expense", cat, amt,
                             f"{cat} payment"])
    return pd.DataFrame(rows, columns=["Date", "Type", "Category", "Amount", "Description"])


def clean_finance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().title() for c in df.columns]
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").abs()
    df["Type"] = df["Type"].astype(str).str.strip().str.title()
    df["Type"] = df["Type"].replace({"Expenses": "Expense", "Spending": "Expense"})
    df = df.dropna(subset=["Date", "Amount"])
    df = df[df["Type"].isin(["Income", "Expense"])]
    if "Description" not in df.columns:
        df["Description"] = ""
    return df.sort_values("Date").reset_index(drop=True)


def clean_employee(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    # make column names match regardless of capitalisation
    lower = {c.lower(): c for c in df.columns}
    rename = {}
    for want in ["Employee ID", "Employee Name", "Department", "Region", "Salary (INR)",
                 "Date of Joining", "Age", "Q1 Sales", "Q2 Sales", "Q3 Sales", "Q4 Sales",
                 "Bonus %", "Performance Rating", "Loan Amount (INR)", "Interest Rate (%)",
                 "Total Sales", "Total Compensation", "Performance Category"]:
        if want.lower() in lower and lower[want.lower()] != want:
            rename[lower[want.lower()]] = want
    df = df.rename(columns=rename)

    for c in ["Salary (INR)", "Age", "Q1 Sales", "Q2 Sales", "Q3 Sales", "Q4 Sales", "Bonus %",
              "Performance Rating", "Loan Amount (INR)", "Interest Rate (%)",
              "Total Sales", "Total Compensation"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    if "Date of Joining" in df.columns:
        df["Date of Joining"] = pd.to_datetime(df["Date of Joining"], errors="coerce")
        df["Joining Year"] = df["Date of Joining"].dt.year

    qcols = [c for c in ["Q1 Sales", "Q2 Sales", "Q3 Sales", "Q4 Sales"] if c in df.columns]
    if "Total Sales" not in df.columns and qcols:
        df["Total Sales"] = df[qcols].sum(axis=1)
    if "Total Compensation" not in df.columns and "Bonus %" in df.columns:
        df["Total Compensation"] = df["Salary (INR)"] * (1 + df["Bonus %"] / 100)
    if "Performance Category" not in df.columns and "Performance Rating" in df.columns:
        df["Performance Category"] = np.where(df["Performance Rating"] > 4.5,
                                              "Excellent", "Needs Improvement")
    df = df.dropna(subset=["Salary (INR)"])
    if "Employee ID" in df.columns:
        df = df.drop_duplicates(subset="Employee ID")
    return df.reset_index(drop=True)


# ---------- Sidebar: data ----------
st.sidebar.header("📂 Data")
uploaded = st.sidebar.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])

kind = "finance"
if uploaded is not None:
    raw, kind = load_upload(uploaded)
    if kind is None:
        st.markdown('<div class="hero"><h1>DHRUV RATHOD\'S DASHBOARD</h1></div>',
                    unsafe_allow_html=True)
        st.error("I couldn't find a sheet with the right columns. "
                 "Finance data needs: Date, Type, Category, Amount. "
                 "Employee data needs: Employee ID, Department, Region, Salary (INR).")
        st.stop()
    st.sidebar.success(f"Using your uploaded {kind} data")
else:
    raw = make_sample_finance()
    st.sidebar.info("Showing sample finance data. Upload a finance file "
                    "(Date, Type, Category, Amount) or an employee sheet "
                    "(Employee ID, Department, Region, Salary...).")

if not find_background():
    st.sidebar.caption(f"🖼️ No background image found. Save one as background.png in: {APP_DIR}")


def banner(subtitle: str):
    st.markdown(
        f"""
        <div class="hero">
            <h1>DHRUV RATHOD'S DASHBOARD</h1>
            <div class="line"></div>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def bold_html(line: str) -> str:
    return re.sub(r"[*][*](.+?)[*][*]", r"<b>\1</b>", line)


def insights_box(lines):
    st.markdown(
        "<div style='background:rgba(255,255,255,0.85);border-radius:16px;padding:14px 22px;"
        "border:1px solid #E0B84C66;'>"
        + "".join(f"<p>• {bold_html(x)}</p>" for x in lines) + "</div>",
        unsafe_allow_html=True,
    )


# =====================================================================
#  EMPLOYEE / SALES DASHBOARD
# =====================================================================
if kind == "employee":
    df = clean_employee(raw)

    st.sidebar.header("🔎 Filters")
    depts = sorted(df["Department"].dropna().unique())
    regions = sorted(df["Region"].dropna().unique())
    sel_depts = st.sidebar.multiselect("Department", depts, default=depts)
    sel_regions = st.sidebar.multiselect("Region", regions, default=regions)

    f = df[df["Department"].isin(sel_depts) & df["Region"].isin(sel_regions)]

    if "Performance Rating" in f.columns and f["Performance Rating"].notna().any():
        lo, hi = float(df["Performance Rating"].min()), float(df["Performance Rating"].max())
        rating = st.sidebar.slider("Performance rating", lo, hi, (lo, hi), step=0.1)
        f = f[f["Performance Rating"].between(*rating)]
    if "Joining Year" in f.columns and f["Joining Year"].notna().any():
        y0, y1 = int(df["Joining Year"].min()), int(df["Joining Year"].max())
        if y0 < y1:
            years = st.sidebar.slider("Joining year", y0, y1, (y0, y1))
            f = f[f["Joining Year"].between(*years)]

    banner("Employee Sales &amp; Compensation Analytics")

    if f.empty:
        st.warning("No employees match the selected filters.")
        st.stop()

    n_emp = len(f)
    avg_salary = f["Salary (INR)"].mean()
    total_sales = f["Total Sales"].sum() if "Total Sales" in f else 0
    avg_rating = f["Performance Rating"].mean() if "Performance Rating" in f else float("nan")
    total_comp = f["Total Compensation"].sum() if "Total Compensation" in f else 0
    pct_excellent = ((f["Performance Category"] == "Excellent").mean() * 100
                     if "Performance Category" in f else float("nan"))
    avg_bonus = f["Bonus %"].mean() if "Bonus %" in f else float("nan")
    avg_loan = f["Loan Amount (INR)"].mean() if "Loan Amount (INR)" in f else float("nan")

    r1 = st.columns(4)
    r1[0].metric("Employees", f"{n_emp:,}")
    r1[1].metric("Average Salary", short_money(avg_salary))
    r1[2].metric("Total Sales", short_money(total_sales))
    r1[3].metric("Avg Performance Rating", f"{avg_rating:.2f} / 5")
    r2 = st.columns(4)
    r2[0].metric("Total Compensation", short_money(total_comp))
    r2[1].metric("Excellent Performers", f"{pct_excellent:.1f}%")
    r2[2].metric("Average Bonus", f"{avg_bonus:.1f}%")
    r2[3].metric("Average Loan", short_money(avg_loan))

    st.write("")

    left, right = st.columns(2)
    with left:
        st.subheader("Average salary by department")
        d = f.groupby("Department")["Salary (INR)"].mean().reset_index().sort_values("Salary (INR)")
        fig = px.bar(d, x="Salary (INR)", y="Department", orientation="h",
                     color_discrete_sequence=[BLUE])
        show(fig)
    with right:
        st.subheader("Total sales by region")
        d = f.groupby("Region")["Total Sales"].sum().reset_index().sort_values("Total Sales")
        fig = px.bar(d, x="Total Sales", y="Region", orientation="h",
                     color_discrete_sequence=[GOLD])
        fig.update_layout(height=420)
        show(fig)

    left, right = st.columns(2)
    qcols = [c for c in ["Q1 Sales", "Q2 Sales", "Q3 Sales", "Q4 Sales"] if c in f.columns]
    with left:
        st.subheader("Quarterly sales trend")
        q = f[qcols].sum().reset_index()
        q.columns = ["Quarter", "Sales"]
        q["Quarter"] = q["Quarter"].str.replace(" Sales", "")
        fig = px.line(q, x="Quarter", y="Sales", markers=True)
        fig.update_traces(line_color=NAVY, marker_color=GOLD, marker_size=10, line_width=3)
        show(fig)
    with right:
        st.subheader("Quarterly sales by department")
        q = f.groupby("Department")[qcols].sum().reset_index().melt(
            id_vars="Department", var_name="Quarter", value_name="Sales")
        q["Quarter"] = q["Quarter"].str.replace(" Sales", "")
        fig = px.bar(q, x="Quarter", y="Sales", color="Department", barmode="stack",
                     color_discrete_sequence=BLUE_COLORS)
        show(fig)

    left, right = st.columns(2)
    with left:
        st.subheader("Performance categories")
        d = f["Performance Category"].value_counts().reset_index()
        d.columns = ["Category", "Employees"]
        fig = px.pie(d, names="Category", values="Employees", hole=0.5,
                     color_discrete_sequence=[BLUE, GOLD])
        show(fig)
    with right:
        st.subheader("Performance rating distribution")
        fig = px.histogram(f, x="Performance Rating", nbins=20,
                           color_discrete_sequence=[BLUE])
        fig.update_layout(bargap=0.05, yaxis_title="Employees")
        show(fig)

    left, right = st.columns(2)
    with left:
        st.subheader("Salary vs total sales")
        fig = px.scatter(f, x="Salary (INR)", y="Total Sales", color="Department",
                         hover_data=["Employee Name"] if "Employee Name" in f else None,
                         opacity=0.75, color_discrete_sequence=BLUE_COLORS)
        show(fig)
    with right:
        st.subheader("Headcount by joining year")
        if "Joining Year" in f.columns:
            d = f.groupby("Joining Year").size().reset_index(name="Employees")
            fig = px.bar(d, x="Joining Year", y="Employees", color_discrete_sequence=[BLUE])
            show(fig)

    st.subheader("Average salary and compensation by region")
    d = f.groupby("Region")[["Salary (INR)", "Total Compensation"]].mean().reset_index().melt(
        id_vars="Region", var_name="Measure", value_name="Amount")
    fig = px.bar(d, x="Region", y="Amount", color="Measure", barmode="group",
                 color_discrete_sequence=[BLUE, GOLD])
    show(fig)

    # ---- top performers ----
    st.subheader("🏆 Top 10 by total sales")
    cols = [c for c in ["Employee ID", "Employee Name", "Department", "Region", "Total Sales",
                        "Performance Rating", "Salary (INR)"] if c in f.columns]
    top = f.sort_values("Total Sales", ascending=False).head(10)[cols].reset_index(drop=True)
    top.index = top.index + 1
    st.dataframe(top, width="stretch")

    # ---- insights ----
    st.subheader("💡 Quick insights")
    by_dept_sales = f.groupby("Department")["Total Sales"].sum()
    by_dept_salary = f.groupby("Department")["Salary (INR)"].mean()
    by_region_sales = f.groupby("Region")["Total Sales"].sum()
    qs = f[qcols].sum()
    insights = [
        f"**{by_dept_sales.idxmax()}** has the highest total sales ({short_money(by_dept_sales.max())}).",
        f"**{by_dept_salary.idxmax()}** pays the highest average salary ({short_money(by_dept_salary.max())}).",
        f"**{by_region_sales.idxmax()}** is the top region by sales ({short_money(by_region_sales.max())}); "
        f"**{by_region_sales.idxmin()}** is the lowest ({short_money(by_region_sales.min())}).",
        f"The strongest quarter is **{qs.idxmax().replace(' Sales', '')}** "
        f"({short_money(qs.max())} in sales).",
        f"{pct_excellent:.1f}% of employees are rated Excellent (rating above 4.5).",
    ]
    corr = f["Salary (INR)"].corr(f["Total Sales"])
    if pd.notna(corr):
        strength = "weak" if abs(corr) < 0.3 else "moderate" if abs(corr) < 0.6 else "strong"
        insights.append(f"Salary and total sales show a **{strength}** relationship (correlation {corr:.2f}).")
    insights_box(insights)

    st.write("")
    with st.expander("View / download data"):
        st.dataframe(f, width="stretch")
        st.download_button("Download filtered data (CSV)",
                           f.to_csv(index=False).encode("utf-8"),
                           "filtered_employee_data.csv", "text/csv")

# =====================================================================
#  FINANCE DASHBOARD
# =====================================================================
else:
    df = clean_finance(raw)

    st.sidebar.header("🔎 Filters")
    min_d, max_d = df["Date"].min().date(), df["Date"].max().date()
    date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = date_range
    else:
        start, end = min_d, max_d
    all_cats = sorted(df["Category"].unique())
    cats = st.sidebar.multiselect("Categories", all_cats, default=all_cats)

    f = df[(df["Date"].dt.date >= start) & (df["Date"].dt.date <= end) & (df["Category"].isin(cats))]

    banner("Personal Finance &nbsp;•&nbsp; Income, expenses, savings and spending patterns")

    if f.empty:
        st.warning("No data for the selected filters.")
        st.stop()

    income_df = f[f["Type"] == "Income"]
    expense_df = f[f["Type"] == "Expense"]
    total_income = income_df["Amount"].sum()
    total_expense = expense_df["Amount"].sum()
    savings = total_income - total_expense
    savings_rate = (savings / total_income * 100) if total_income > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Income", money(total_income))
    c2.metric("Total Expenses", money(total_expense))
    c3.metric("Net Savings", money(savings))
    c4.metric("Savings Rate", f"{savings_rate:.1f}%")
    st.write("")

    f = f.assign(Month=f["Date"].dt.to_period("M").dt.to_timestamp())
    monthly = (
        f.pivot_table(index="Month", columns="Type", values="Amount", aggfunc="sum", fill_value=0)
        .reindex(columns=["Income", "Expense"], fill_value=0).reset_index()
    )
    monthly["Savings"] = monthly["Income"] - monthly["Expense"]
    monthly["Cumulative Savings"] = monthly["Savings"].cumsum()

    left, right = st.columns(2)
    with left:
        st.subheader("Income vs Expenses (monthly)")
        fig = px.bar(monthly.melt(id_vars="Month", value_vars=["Income", "Expense"],
                                  var_name="Type", value_name="Amount"),
                     x="Month", y="Amount", color="Type", barmode="group",
                     color_discrete_map={"Income": BLUE, "Expense": GOLD})
        show(fig)
    with right:
        st.subheader("Savings over time")
        fig = px.line(monthly, x="Month", y="Cumulative Savings", markers=True)
        fig.update_traces(line_color=NAVY, marker_color=GOLD, line_width=3)
        show(fig)

    by_cat = expense_df.groupby("Category")["Amount"].sum().sort_values(ascending=False).reset_index()
    left, right = st.columns(2)
    with left:
        st.subheader("Where your money goes")
        if by_cat.empty:
            st.info("No expenses in this selection.")
        else:
            show(px.pie(by_cat, names="Category", values="Amount", hole=0.45,
                        color_discrete_sequence=BLUE_COLORS))
    with right:
        st.subheader("Spending by category")
        if not by_cat.empty:
            fig = px.bar(by_cat, x="Amount", y="Category", orientation="h",
                         color_discrete_sequence=[BLUE])
            fig.update_layout(yaxis={"categoryorder": "total ascending"})
            show(fig)

    st.subheader("Daily spending pattern")
    daily = expense_df.groupby(expense_df["Date"].dt.date)["Amount"].sum().reset_index()
    daily.columns = ["Date", "Amount"]
    if not daily.empty:
        show(px.area(daily, x="Date", y="Amount", color_discrete_sequence=["#5B9BD5"]))

    st.subheader("💡 Quick insights")
    insights = []
    if not by_cat.empty:
        top = by_cat.iloc[0]
        insights.append(f"Your biggest spending category is **{top['Category']}** "
                        f"({money(top['Amount'])}, {top['Amount'] / total_expense * 100:.0f}% of expenses).")
    worst = monthly.loc[monthly["Expense"].idxmax()]
    best = monthly.loc[monthly["Savings"].idxmax()]
    insights.append(f"Highest-spending month: **{worst['Month']:%B %Y}** ({money(worst['Expense'])}).")
    insights.append(f"Best savings month: **{best['Month']:%B %Y}** ({money(best['Savings'])}).")
    if savings_rate >= 20:
        insights.append("Your savings rate is 20% or above, which is a healthy level.")
    elif savings_rate >= 0:
        insights.append("Your savings rate is below 20%. Look at your top categories to find room to cut.")
    else:
        insights.append("You are spending more than you earn in this period.")
    insights_box(insights)

    st.write("")
    with st.expander("View / download data"):
        st.dataframe(f.drop(columns="Month"), width="stretch")
        st.download_button("Download filtered data (CSV)",
                           f.drop(columns="Month").to_csv(index=False).encode("utf-8"),
                           "filtered_finance_data.csv", "text/csv")