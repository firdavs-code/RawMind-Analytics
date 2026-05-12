"""
data_pipeline.py
----------------
Core pipeline: load raw data, clean it, run basic stats, export.
Built around pandas and numpy — nothing fancy, just what works.
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path
from datetime import datetime


# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
EXPORTS_DIR = BASE_DIR / "data" / "exports"


def load_data(filename: str) -> pd.DataFrame:
    """Load a CSV or Excel file from the raw data folder."""
    path = RAW_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if filename.endswith(".csv"):
        df = pd.read_csv(path)
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(path)
    else:
        raise ValueError("Only CSV and Excel files supported right now.")

    print(f"Loaded: {filename}  |  Shape: {df.shape}")
    return df


def quick_profile(df: pd.DataFrame) -> None:
    """Print a quick profile of the dataframe — types, nulls, basic stats."""
    print("\n── Data Profile ──────────────────────────────────")
    print(f"Rows: {len(df):,}  |  Columns: {df.shape[1]}")
    print("\nColumn types:")
    print(df.dtypes.to_string())
    print("\nNull counts:")
    null_counts = df.isnull().sum()
    print(null_counts[null_counts > 0].to_string() or "  No nulls found.")
    print("\nNumerical summary:")
    print(df.describe().round(2).to_string())
    print("──────────────────────────────────────────────────\n")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standard cleaning steps I run on almost every dataset.
    Adjust per project as needed.
    """
    original_len = len(df)

    # Strip whitespace from column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Drop fully empty rows and columns
    df.dropna(how="all", inplace=True)
    df.dropna(axis=1, how="all", inplace=True)

    # Remove duplicate rows
    df.drop_duplicates(inplace=True)

    # Convert obvious date columns
    for col in df.columns:
        if "date" in col or "time" in col:
            try:
                df[col] = pd.to_datetime(df[col], infer_datetime_format=True)
            except Exception:
                pass  # leave as-is if it fails

    removed = original_len - len(df)
    print(f"Cleaning done. Removed {removed:,} rows.")
    return df


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add derived columns — date parts, Z-scores for numerical columns, etc.
    Extend this for each specific dataset.
    """
    # Date features from any datetime column
    date_cols = df.select_dtypes(include=["datetime64"]).columns
    for col in date_cols:
        df[f"{col}_year"] = df[col].dt.year
        df[f"{col}_month"] = df[col].dt.month
        df[f"{col}_weekday"] = df[col].dt.day_name()

    # Z-score for all numeric columns
    num_cols = df.select_dtypes(include=[np.number]).columns
    for col in num_cols:
        col_std = df[col].std()
        if col_std > 0:
            df[f"{col}_zscore"] = (df[col] - df[col].mean()) / col_std

    return df


def export_results(df: pd.DataFrame, name: str = "output") -> None:
    """Export cleaned data to both CSV and Excel."""
    timestamp = datetime.now().strftime("%Y%m%d")

    csv_path = EXPORTS_DIR / f"{name}_{timestamp}.csv"
    xlsx_path = EXPORTS_DIR / f"{name}_{timestamp}.xlsx"

    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False, engine="openpyxl")

    print(f"Exported: {csv_path.name}")
    print(f"Exported: {xlsx_path.name}")


def run_pipeline(filename: str) -> pd.DataFrame:
    """Full pipeline from raw file to export."""
    df = load_data(filename)
    quick_profile(df)
    df = clean_dataframe(df)
    df = add_features(df)
    export_results(df, name=filename.split(".")[0])
    return df


if __name__ == "__main__":
    # Example usage — swap in your actual filename
    # df = run_pipeline("sales_data.csv")
    print("Pipeline ready. Call run_pipeline('your_file.csv') to start.")
