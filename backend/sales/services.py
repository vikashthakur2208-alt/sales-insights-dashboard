import pandas as pd

REQUIRED_COLUMNS = {"date", "region", "product", "quantity", "amount", "currency"}


class CSVValidationError(Exception):
    pass


def clean_sales_csv(file_obj):
    """CSV read karke clean DataFrame return karta hai."""
    try:
        df = pd.read_csv(file_obj)
    except Exception as exc:
        raise CSVValidationError(f"CSV read nahi ho paayi: {exc}")

    df.columns = [c.strip().lower() for c in df.columns]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise CSVValidationError(f"Missing columns: {', '.join(sorted(missing))}")

    df = df[list(REQUIRED_COLUMNS)].copy()

    # Basic cleaning
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["region"] = df["region"].astype(str).str.strip().str.title()
    df["product"] = df["product"].astype(str).str.strip().str.title()
    df["currency"] = df["currency"].astype(str).str.strip().str.upper()

    df = df.dropna(subset=["date", "quantity", "amount"])
    df = df[(df["quantity"] > 0) & (df["amount"] >= 0)]
    df = df.drop_duplicates()

    if df.empty:
        raise CSVValidationError("CSV me koi valid row nahi mili.")

    return df


def monthly_trend(queryset):
    """Har month ka total sales amount."""
    df = pd.DataFrame(queryset.values("date", "amount"))
    if df.empty:
        return []
    df["date"] = pd.to_datetime(df["date"])
    monthly = df.groupby(df["date"].dt.to_period("M"))["amount"].sum()
    return [
        {"month": str(period), "total": round(float(total), 2)}
        for period, total in monthly.items()
    ]


def region_summary(queryset):
    """Region-wise total sales."""
    df = pd.DataFrame(queryset.values("region", "amount"))
    if df.empty:
        return []
    grouped = df.groupby("region")["amount"].sum().sort_values(ascending=False)
    return [
        {"region": region, "total": round(float(total), 2)}
        for region, total in grouped.items()
    ]
