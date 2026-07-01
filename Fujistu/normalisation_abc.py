#!/usr/bin/env python3
"""
Validate columns B and C against server_description.

Improvements:
- Vectorized normalization using pandas string methods
- CLI for input/output paths and options
- Logging and basic error handling
- Small, testable functions and type hints
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import List

import pandas as pd


def normalize_series(s: pd.Series) -> pd.Series:
    """
    Normalize a pandas Series to uppercase, collapse whitespace, and trim.
    NaN -> empty string.
    """
    return (
        s.fillna("")
        .astype(str)
        .str.upper()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def compute_status(norm_values: pd.Series, server_values: pd.Series) -> List[str]:
    """
    For each pair (value, server) return Missing / Matched / Not Matched.
    Uses simple substring membership: 'value in server'.
    """
    server_values = server_values.fillna("")
    return [
        "Missing" if nv == "" else ("Matched" if nv in server else "Not Matched")
        for nv, server in zip(norm_values, server_values)
    ]


def validate_dataframe(
    df: pd.DataFrame,
    b_col: str = "B",
    c_col: str = "C",
    server_col: str = "server_description",
    keep_helpers: bool = False,
) -> pd.DataFrame:
    """
    Add B_Status and C_Status to the dataframe.
    Raises KeyError if required columns are missing.
    """
    missing = {col for col in (b_col, c_col, server_col) if col not in df.columns}
    if missing:
        raise KeyError(f"Missing expected column(s): {', '.join(sorted(missing))}")

    df = df.copy()
    df["B_norm"] = normalize_series(df[b_col])
    df["C_norm"] = normalize_series(df[c_col])
    df["server_norm"] = normalize_series(df[server_col])

    df["B_Status"] = compute_status(df["B_norm"], df["server_norm"])
    df["C_Status"] = compute_status(df["C_norm"], df["server_norm"])

    if not keep_helpers:
        df.drop(columns=["B_norm", "C_norm", "server_norm"], inplace=True)

    return df


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Validate B/C against server_description")
    p.add_argument("-i", "--input", default="fujistu.csv", help="Input CSV file path")
    p.add_argument("-o", "--output", default="validated_output.csv", help="Output CSV file path")
    p.add_argument(
        "--keep-helpers",
        action="store_true",
        help="Keep helper normalization columns in output",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    input_path = Path(args.input)

    if not input_path.exists():
        logging.error("Input file %s does not exist", input_path)
        sys.exit(2)

    try:
        df = pd.read_csv(input_path)
    except Exception as exc:
        logging.exception("Failed to read input CSV: %s", exc)
        sys.exit(3)

    try:
        out_df = validate_dataframe(df, keep_helpers=args.keep_helpers)
    except KeyError as exc:
        logging.error("Validation error: %s", exc)
        sys.exit(4)
    except Exception as exc:
        logging.exception("Unexpected error during validation: %s", exc)
        sys.exit(5)

    try:
        out_df.to_csv(args.output, index=False)
        logging.info("Output file created: %s", args.output)
    except Exception as exc:
        logging.exception("Failed to write output CSV: %s", exc)
        sys.exit(6)


if __name__ == "__main__":
    main()
