from io import BytesIO
import pandas as pd

REQUIRED_SALES = ["order_date", "order_id", "item", "quantity", "unit_price"]
REQUIRED_COST = ["item", "unit_cost"]

def load_sales_file(file_bytes, filename):
    stream = BytesIO(file_bytes)
    if filename.lower().endswith(".xlsx"):
        return pd.read_excel(stream)
    return pd.read_csv(stream)

def load_cost_file(file_bytes):
    return pd.read_csv(BytesIO(file_bytes))

def prepare_business_data(raw_df, cost_df=None):
    original = raw_df.copy()
    missing_columns = [c for c in REQUIRED_SALES if c not in original.columns]
    if missing_columns:
        raise ValueError("Sales file is missing required columns: " + ", ".join(missing_columns))
    total_rows = len(original)
    missing_values = int(original[REQUIRED_SALES].isna().sum().sum())
    parsed_dates = pd.to_datetime(original["order_date"], errors="coerce")
    numeric_quantity = pd.to_numeric(original["quantity"], errors="coerce")
    numeric_price = pd.to_numeric(original["unit_price"], errors="coerce")
    invalid_dates = int(parsed_dates.isna().sum())
    invalid_quantities = int((numeric_quantity.isna() | (numeric_quantity <= 0)).sum())
    invalid_prices = int((numeric_price.isna() | (numeric_price < 0)).sum())
    duplicates = int(original.duplicated().sum())

    df = original.copy()
    df["order_date"] = parsed_dates
    df["quantity"] = numeric_quantity
    df["unit_price"] = numeric_price
    df["item"] = df["item"].astype("string").str.strip()
    df["order_id"] = df["order_id"].astype("string").str.strip()
    df = df.dropna(subset=REQUIRED_SALES)
    df = df[(df["quantity"] > 0) & (df["unit_price"] >= 0)]
    df = df[(df["item"].str.len() > 0) & (df["order_id"].str.len() > 0)]
    df = df.drop_duplicates().copy()
    df["revenue"] = df["quantity"] * df["unit_price"]

    findings = {
        "Missing required values": missing_values,
        "Invalid dates": invalid_dates,
        "Invalid quantities": invalid_quantities,
        "Invalid prices": invalid_prices,
        "Duplicate rows": duplicates,
    }
    valid_rows = len(df)
    removed = total_rows - valid_rows
    score = (valid_rows / total_rows * 100) if total_rows else 0
    status = "Excellent" if score >= 95 else ("Needs attention" if score >= 80 else "Critical")
    quality = {
        "total_rows": total_rows, "valid_rows": valid_rows,
        "removed_rows": removed, "score": score,
        "status": status, "findings": findings,
    }
    if df.empty:
        raise ValueError("No valid sales records remain after cleaning.")

    cost_available = cost_df is not None
    if cost_available:
        costs = cost_df.copy()
        missing_cost = [c for c in REQUIRED_COST if c not in costs.columns]
        if missing_cost:
            raise ValueError("Cost file is missing required columns: " + ", ".join(missing_cost))
        costs["item"] = costs["item"].astype("string").str.strip()
        costs["unit_cost"] = pd.to_numeric(costs["unit_cost"], errors="coerce")
        costs = costs.dropna(subset=REQUIRED_COST)
        costs = costs[costs["unit_cost"] >= 0]
        costs = costs.groupby("item", as_index=False)["unit_cost"].mean()
        df = df.merge(costs, on="item", how="left")
        df["total_cost"] = df["quantity"] * df["unit_cost"]
        df["gross_profit"] = df["revenue"] - df["total_cost"]
    return {"df": df, "quality": quality, "cost_available": cost_available}
