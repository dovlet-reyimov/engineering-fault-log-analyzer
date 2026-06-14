# Engineering Fault Log Analyzer

A Python tool for analyzing PLC and commissioning fault logs from industrial and cleanroom environments.

Built from hands-on experience commissioning **Automated Material Handling Systems (AMHS)** inside Intel's ISO-class semiconductor cleanroom at Leixlip, Co. Kildare — where fault isolation, repeat-fault detection, and structured documentation were core daily responsibilities.

---

## What it does

- **Loads** fault log CSVs from PLC/SCADA systems or manual commissioning records
- **Categorizes** fault codes into Safety, Communication, Motion, Sensor, Process, and Control
- **Detects repeat offenders** — equipment/fault pairs exceeding a configurable threshold
- **Generates a 4-panel visual report** (PNG) with trend charts, category breakdown, and top faults
- **Exports a CSV summary** of all repeat fault pairs

---

## Usage

```bash
pip install -r requirements.txt
python fault_analyzer.py your_fault_log.csv
```

No log file? Run it without arguments to auto-generate sample data:

```bash
python fault_analyzer.py
```

---

## Input format

Your CSV should have these columns:

| Column | Format | Example |
|---|---|---|
| `timestamp` | ISO datetime | `2024-03-15 09:42:11` |
| `equipment_id` | String | `AMHS-01` |
| `fault_code` | String | `COMM_TIMEOUT` |
| `description` | String | `Communication Timeout` |

---

## Output

- `output/fault_report.png` — 4-panel analysis chart
- `output/fault_summary.csv` — repeat fault pairs ranked by frequency
- Console summary with key statistics

---

## Requirements

```
pandas
matplotlib
```

Install with:
```bash
pip install -r requirements.txt
```

---

## Background

Developed by **Dovlet Reyimov**, Mechanical & Process Engineer with experience in:
- AMHS commissioning (Intel Fab 34, Leixlip — Europe's first EUV lithography site)
- PLC fault isolation across multi-system integration (AMHS / MCS / MES)
- IQ / OQ / PQ protocol execution and commissioning documentation

[LinkedIn](https://www.linkedin.com/in/dovlet-reyimov-3a10522aa/) · [GitHub](https://github.com/dovlet-reyimov)
