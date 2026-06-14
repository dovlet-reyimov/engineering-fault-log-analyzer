"""
Engineering Fault Log Analyzer
================================
Analyzes PLC and commissioning fault logs from cleanroom/industrial environments.
Categorizes faults, detects repeat occurrences, and generates trend reports.

Author: Dovlet Reyimov
Background: Commissioning Engineer — Intel Fab 34, Leixlip (AMHS / Cleanroom Automation)
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from collections import Counter
from datetime import datetime
import os
import sys


# ── Fault category mapping based on real commissioning experience ──────────────
FAULT_CATEGORIES = {
    "E-STOP":        "Safety",
    "OVERLOAD":      "Safety",
    "DOOR_OPEN":     "Safety",
    "COMM_TIMEOUT":  "Communication",
    "COMM_LOSS":     "Communication",
    "BUS_FAULT":     "Communication",
    "AXIS_ERROR":    "Motion",
    "POSITION_ERR":  "Motion",
    "HOME_FAILED":   "Motion",
    "SENSOR_FAIL":   "Sensor",
    "SENSOR_DIRTY":  "Sensor",
    "BEAM_BLOCKED":  "Sensor",
    "LOW_PRESSURE":  "Process",
    "HIGH_TEMP":     "Process",
    "FLOW_FAULT":    "Process",
    "PLC_WATCHDOG":  "Control",
    "IO_FAULT":      "Control",
    "PROG_ERROR":    "Control",
}


def load_log(filepath: str) -> pd.DataFrame:
    """Load fault log CSV. Expected columns: timestamp, equipment_id, fault_code, description."""
    df = pd.read_csv(filepath, parse_dates=["timestamp"])
    df.columns = df.columns.str.strip().str.lower()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["fault_code"] = df["fault_code"].str.upper().str.strip()
    df["category"] = df["fault_code"].map(FAULT_CATEGORIES).fillna("Unknown")
    return df


def detect_repeats(df: pd.DataFrame, threshold: int = 3) -> pd.DataFrame:
    """Flag faults occurring more than `threshold` times on the same equipment."""
    counts = df.groupby(["equipment_id", "fault_code"]).size().reset_index(name="count")
    repeats = counts[counts["count"] >= threshold].sort_values("count", ascending=False)
    return repeats


def top_faults(df: pd.DataFrame, n: int = 10) -> pd.Series:
    return df["fault_code"].value_counts().head(n)


def faults_by_category(df: pd.DataFrame) -> pd.Series:
    return df["category"].value_counts()


def daily_fault_trend(df: pd.DataFrame) -> pd.Series:
    df = df.copy()
    df["date"] = df["timestamp"].dt.date
    return df.groupby("date").size()


def generate_report(df: pd.DataFrame, output_dir: str = ".") -> None:
    os.makedirs(output_dir, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Engineering Fault Log Analysis", fontsize=16, fontweight="bold")

    # 1. Top faults
    top = top_faults(df)
    axes[0, 0].barh(top.index[::-1], top.values[::-1], color="#2563EB")
    axes[0, 0].set_title("Top Fault Codes")
    axes[0, 0].set_xlabel("Occurrences")

    # 2. By category
    cats = faults_by_category(df)
    colors = ["#DC2626", "#D97706", "#2563EB", "#16A34A", "#7C3AED", "#0891B2"]
    axes[0, 1].pie(cats.values, labels=cats.index, autopct="%1.0f%%",
                   colors=colors[:len(cats)], startangle=140)
    axes[0, 1].set_title("Faults by Category")

    # 3. Daily trend
    trend = daily_fault_trend(df)
    axes[1, 0].plot(pd.to_datetime(list(trend.index)), trend.values,
                    marker="o", color="#2563EB", linewidth=2)
    axes[1, 0].set_title("Daily Fault Trend")
    axes[1, 0].set_xlabel("Date")
    axes[1, 0].set_ylabel("Fault Count")
    axes[1, 0].tick_params(axis="x", rotation=45)

    # 4. Repeat offenders
    repeats = detect_repeats(df)
    if not repeats.empty:
        labels = repeats.head(8).apply(
            lambda r: f"{r['equipment_id']}\n{r['fault_code']}", axis=1)
        axes[1, 1].bar(range(len(labels)), repeats.head(8)["count"], color="#DC2626")
        axes[1, 1].set_xticks(range(len(labels)))
        axes[1, 1].set_xticklabels(labels, fontsize=7)
        axes[1, 1].set_title("Repeat Fault Offenders (≥3 occurrences)")
        axes[1, 1].set_ylabel("Count")
    else:
        axes[1, 1].text(0.5, 0.5, "No repeat faults detected",
                        ha="center", va="center", transform=axes[1, 1].transAxes)
        axes[1, 1].set_title("Repeat Fault Offenders")

    plt.tight_layout()
    out_path = os.path.join(output_dir, "fault_report.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"[✓] Chart saved → {out_path}")

    # CSV summary
    summary_path = os.path.join(output_dir, "fault_summary.csv")
    detect_repeats(df).to_csv(summary_path, index=False)
    print(f"[✓] Summary CSV → {summary_path}")

    # Console output
    print("\n── Fault Analysis Summary ──────────────────────")
    print(f"  Total faults logged : {len(df)}")
    print(f"  Unique fault codes  : {df['fault_code'].nunique()}")
    print(f"  Equipment affected  : {df['equipment_id'].nunique()}")
    print(f"  Date range          : {df['timestamp'].min().date()} → {df['timestamp'].max().date()}")
    print(f"\n  Top category        : {faults_by_category(df).idxmax()}")
    print(f"  Most common fault   : {top_faults(df).idxmax()} ({top_faults(df).max()} times)")
    print(f"  Repeat fault pairs  : {len(detect_repeats(df))}")
    print("────────────────────────────────────────────────\n")


def main():
    log_file = sys.argv[1] if len(sys.argv) > 1 else "sample_faults.csv"
    if not os.path.exists(log_file):
        print(f"[!] File not found: {log_file}")
        print("    Usage: python fault_analyzer.py <your_fault_log.csv>")
        print("    Running with sample data instead...\n")
        log_file = generate_sample_data()

    print(f"[→] Loading: {log_file}")
    df = load_log(log_file)
    generate_report(df, output_dir="output")


def generate_sample_data(path: str = "sample_faults.csv") -> str:
    """Generate realistic sample fault log for demo purposes."""
    import random
    from datetime import timedelta

    equipment = ["AMHS-01", "AMHS-02", "STOCKER-A", "STOCKER-B", "OHT-03", "OHT-07"]
    fault_codes = list(FAULT_CATEGORIES.keys())
    descriptions = {k: k.replace("_", " ").title() for k in fault_codes}

    rows = []
    base = datetime(2024, 1, 15, 6, 0, 0)
    for i in range(300):
        ts = base + timedelta(hours=random.expovariate(0.5) * i * 0.1)
        eq = random.choices(equipment, weights=[3, 2, 2, 2, 1, 1])[0]
        fc = random.choices(fault_codes, weights=[1, 1, 2, 4, 3, 2, 5, 3, 2, 4, 3, 2, 2, 2, 1, 3, 2, 1])[0]
        rows.append({"timestamp": ts, "equipment_id": eq,
                     "fault_code": fc, "description": descriptions[fc]})

    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"[✓] Sample data generated → {path}")
    return path


if __name__ == "__main__":
    main()
