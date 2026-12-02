"""
analysis.py
===========
This file does all the "thinking" of the project:

  PART 1 - Checking vital signs      -> is each reading normal or abnormal?
  PART 2 - Risk level                -> Low, Medium or High risk
  PART 3 - Statistics                -> pandas and NumPy calculations
  PART 4 - Charts                    -> Matplotlib graphs

It does NOT save or load data (that is done in patient_data.py)
and it does NOT draw the screens (that is done in app.py).
"""

import matplotlib
matplotlib.use("Agg")        # draw charts in memory (needed for web apps)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


# =====================================================================
# PART 1 - CHECKING VITAL SIGNS
# =====================================================================
# Normal ranges for a healthy adult at rest.
NORMAL_RANGES = {
    "temperature": "36.1 - 37.9 °C",
    "blood_pressure": "90/60 - 139/89 mmHg",
    "heart_rate": "60 - 100 beats per minute",
    "spo2": "95 - 100 %",
}

# What each abnormal result could mean (the "disease risk").
POSSIBLE_RISKS = {
    "Fever": "Possible infection",
    "High fever": "Serious infection - needs urgent attention",
    "Low temperature": "Risk of hypothermia",
    "High BP": "Risk of heart disease and stroke (hypertension)",
    "Very high BP": "Hypertensive emergency - needs urgent attention",
    "Low BP": "Risk of dizziness, dehydration or shock",
    "Fast heart rate": "Heart under strain (infection, dehydration or anxiety)",
    "Slow heart rate": "Possible heart rhythm problem",
    "Low oxygen": "Possible breathing or lung problem",
    "Very low oxygen": "Breathing emergency - needs urgent attention",
}

# Statuses that are so serious that the patient is always High risk.
DANGER_STATUSES = ["High fever", "Very high BP", "Very low oxygen"]


def check_temperature(temp):
    if temp >= 39.5:
        return "High fever"
    elif temp >= 38.0:
        return "Fever"
    elif temp < 36.1:
        return "Low temperature"
    else:
        return "Normal"


def check_blood_pressure(systolic, diastolic):
    if systolic >= 180 or diastolic >= 120:
        return "Very high BP"
    elif systolic >= 140 or diastolic >= 90:
        return "High BP"
    elif systolic < 90 or diastolic < 60:
        return "Low BP"
    else:
        return "Normal"


def check_heart_rate(hr):
    if hr > 100:
        return "Fast heart rate"
    elif hr < 60:
        return "Slow heart rate"
    else:
        return "Normal"


def check_spo2(spo2):
    if spo2 < 90:
        return "Very low oxygen"
    elif spo2 < 95:
        return "Low oxygen"
    else:
        return "Normal"


# =====================================================================
# PART 2 - RISK LEVEL
# =====================================================================
def check_reading(temperature, systolic, diastolic, heart_rate, spo2):
    """
    Check all four vital signs of ONE reading and decide the risk level.

    Rule:
      - any danger value             -> High risk
      - otherwise count the abnormal vital signs:
            0 abnormal -> Low,  1 abnormal -> Medium,  2 or more -> High
    """
    statuses = {
        "Temperature": check_temperature(temperature),
        "Blood pressure": check_blood_pressure(systolic, diastolic),
        "Heart rate": check_heart_rate(heart_rate),
        "Oxygen (SpO2)": check_spo2(spo2),
    }

    # list of the statuses that are not "Normal"
    abnormal = [s for s in statuses.values() if s != "Normal"]

    if any(s in DANGER_STATUSES for s in abnormal):
        risk = "High"
    elif len(abnormal) == 0:
        risk = "Low"
    elif len(abnormal) == 1:
        risk = "Medium"
    else:
        risk = "High"

    risks = [POSSIBLE_RISKS[s] for s in abnormal]

    return {
        "statuses": statuses,
        "abnormal_count": len(abnormal),
        "risk_level": risk,
        "possible_risks": risks,
    }


def add_check_columns(vitals):
    """
    Check every reading in the table and add the results as new columns.
    Input : vitals DataFrame (one row per reading)
    Output: the same table plus columns for each status, abnormal_count and risk_level
    """
    df = vitals.copy()
    temp_s, bp_s, hr_s, spo2_s, counts, risks = [], [], [], [], [], []

    for _, row in df.iterrows():               # go through the rows one by one
        result = check_reading(row["temperature"], row["systolic_bp"], row["diastolic_bp"],
                               row["heart_rate"], row["spo2"])
        temp_s.append(result["statuses"]["Temperature"])
        bp_s.append(result["statuses"]["Blood pressure"])
        hr_s.append(result["statuses"]["Heart rate"])
        spo2_s.append(result["statuses"]["Oxygen (SpO2)"])
        counts.append(result["abnormal_count"])
        risks.append(result["risk_level"])

    df["temp_status"] = temp_s
    df["bp_status"] = bp_s
    df["hr_status"] = hr_s
    df["spo2_status"] = spo2_s
    df["abnormal_count"] = counts
    df["risk_level"] = risks
    return df


# =====================================================================
# PART 3 - STATISTICS (pandas and NumPy)
# =====================================================================
VITAL_NAMES = {
    "temperature": "Temperature (°C)",
    "systolic_bp": "Systolic BP (mmHg)",
    "diastolic_bp": "Diastolic BP (mmHg)",
    "heart_rate": "Heart rate (bpm)",
    "spo2": "Oxygen SpO2 (%)",
}


def latest_readings(checked):
    """Keep only the newest reading of each patient (their current condition)."""
    checked = checked.sort_values("date_time")
    return checked.drop_duplicates(subset="patient_id", keep="last")


def summary_statistics(vitals):
    """Mean, median, standard deviation, minimum, maximum and percentiles with NumPy."""
    rows = []
    for column, name in VITAL_NAMES.items():
        values = vitals[column].to_numpy()          # pandas column -> NumPy array
        rows.append({
            "Vital sign": name,
            "Mean": round(np.mean(values), 1),
            "Median": round(np.median(values), 1),
            "Std deviation": round(np.std(values), 1),
            "Minimum": np.min(values),
            "Maximum": np.max(values),
            "25th percentile": np.percentile(values, 25),
            "75th percentile": np.percentile(values, 75),
        })
    return pd.DataFrame(rows)


def abnormal_counts(checked):
    """How many readings were abnormal for each vital sign."""
    total = len(checked)
    rows = []
    for name, column in [("Temperature", "temp_status"), ("Blood pressure", "bp_status"),
                         ("Heart rate", "hr_status"), ("Oxygen (SpO2)", "spo2_status")]:
        abnormal = (checked[column] != "Normal").sum()
        rows.append({"Vital sign": name, "Abnormal readings": abnormal,
                     "Percentage": round(abnormal / total * 100, 1)})
    return pd.DataFrame(rows)


def risk_counts(latest):
    """Number of patients in each risk level."""
    return latest["risk_level"].value_counts().reindex(["Low", "Medium", "High"], fill_value=0)


def average_by_group(checked, group_column):
    """Average vital signs for each group, e.g. per gender or per age group (groupby)."""
    df = checked.copy()
    if group_column == "age_group":
        df["age_group"] = pd.cut(df["age"], bins=[0, 39, 59, 120], labels=["Under 40", "40-59", "60+"],
                                 include_lowest=True)
    table = df.groupby(group_column, observed=True)[list(VITAL_NAMES.keys())].mean().round(1)
    return table.reset_index()


# =====================================================================
# PART 4 - CHARTS (Matplotlib)
# Every function creates a figure and RETURNS it; app.py shows it.
# =====================================================================
RISK_COLOURS = {"Low": "#16A34A", "Medium": "#F59E0B", "High": "#DC2626"}
MAIN_COLOUR = "#0E7490"

# (lowest normal, highest normal) for each vital sign - used to shade trend charts
NORMAL_LIMITS = {
    "temperature": (36.1, 37.9),
    "systolic_bp": (90, 139),
    "diastolic_bp": (60, 89),
    "heart_rate": (60, 100),
    "spo2": (95, 100),
}


def risk_bar_chart(counts):
    fig, ax = plt.subplots(figsize=(5, 3.5))
    bars = ax.bar(counts.index, counts.values, color=[RISK_COLOURS[r] for r in counts.index])
    ax.bar_label(bars)
    ax.set_title("Patients by current risk level")
    ax.set_ylabel("Number of patients")
    fig.tight_layout()
    return fig


def abnormal_bar_chart(table):
    fig, ax = plt.subplots(figsize=(5, 3.5))
    bars = ax.barh(table["Vital sign"], table["Percentage"], color=MAIN_COLOUR)
    ax.bar_label(bars, fmt="%.1f%%")
    ax.set_title("Abnormal readings by vital sign")
    ax.set_xlabel("% of all readings")
    ax.set_xlim(0, 100)
    fig.tight_layout()
    return fig


def histogram(vitals, column):
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.hist(vitals[column], bins=15, color=MAIN_COLOUR, edgecolor="white")
    mean = vitals[column].mean()
    ax.axvline(mean, color="#F97316", linestyle="--", label=f"Mean = {mean:.1f}")
    ax.set_title(f"Distribution of {VITAL_NAMES[column]}")
    ax.set_xlabel(VITAL_NAMES[column])
    ax.set_ylabel("Number of readings")
    ax.legend()
    fig.tight_layout()
    return fig


def group_bar_chart(table, group_column, value_column):
    fig, ax = plt.subplots(figsize=(6, 3.5))
    bars = ax.bar(table[group_column].astype(str), table[value_column], color=MAIN_COLOUR)
    ax.bar_label(bars)
    ax.set_title(f"Average {VITAL_NAMES[value_column]} by {group_column.replace('_', ' ')}")
    ax.set_ylabel(VITAL_NAMES[value_column])
    fig.tight_layout()
    return fig


def trend_chart(patient_vitals, column, normal_low, normal_high):
    """Line chart of one vital sign over time for one patient; green band = normal range."""
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.axhspan(normal_low, normal_high, color="green", alpha=0.1, label="Normal range")
    ax.plot(patient_vitals["date_time"], patient_vitals[column], marker="o", color=MAIN_COLOUR)
    ax.set_title(f"{VITAL_NAMES[column]} over time")
    ax.set_ylabel(VITAL_NAMES[column])
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    return fig
