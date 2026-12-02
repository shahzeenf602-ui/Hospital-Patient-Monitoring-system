"""
patient_data.py
===============
This file saves and loads all the data. Data is stored in two CSV files
inside the "data" folder, so nothing is lost when the app is closed:

    data/patients.csv  -> one row per patient
    data/vitals.csv    -> one row per vital-sign reading

We use pandas to read the CSV files into DataFrames (tables), change them,
and write them back. The four basic operations are called CRUD:
    Create -> add_patient(), add_reading()
    Read   -> load_patients(), load_vitals(), search_patients()
    Update -> update_patient()
    Delete -> delete_patient()
"""

import os
import pandas as pd

# The data folder is next to this file, so the app works from any location.
DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PATIENTS_FILE = os.path.join(DATA_FOLDER, "patients.csv")
VITALS_FILE = os.path.join(DATA_FOLDER, "vitals.csv")

PATIENT_COLUMNS = ["patient_id", "name", "age", "gender", "blood_group",
                   "phone", "ward", "admission_date", "medical_history"]
VITAL_COLUMNS = ["patient_id", "date_time", "temperature", "systolic_bp",
                 "diastolic_bp", "heart_rate", "spo2"]


# ---------------------------------------------------------------------
# Reading and writing the CSV files
# ---------------------------------------------------------------------
def load_patients():
    """Read all patients from patients.csv into a DataFrame."""
    if not os.path.exists(PATIENTS_FILE):                 # first run: empty table
        return pd.DataFrame(columns=PATIENT_COLUMNS)
    return pd.read_csv(PATIENTS_FILE, dtype={"phone": str}).fillna("")


def save_patients(patients):
    os.makedirs(DATA_FOLDER, exist_ok=True)
    patients.to_csv(PATIENTS_FILE, index=False)


def load_vitals():
    """Read all readings from vitals.csv; the date column becomes real dates."""
    if not os.path.exists(VITALS_FILE):
        return pd.DataFrame(columns=VITAL_COLUMNS)
    vitals = pd.read_csv(VITALS_FILE)
    vitals["date_time"] = pd.to_datetime(vitals["date_time"])
    return vitals


def save_vitals(vitals):
    os.makedirs(DATA_FOLDER, exist_ok=True)
    vitals.to_csv(VITALS_FILE, index=False)


# ---------------------------------------------------------------------
# Patients
# ---------------------------------------------------------------------
def next_patient_id(patients):
    """Create the next ID: if the last patient is P0030, the next one is P0031."""
    if len(patients) == 0:
        return "P0001"
    numbers = patients["patient_id"].str[1:].astype(int)   # "P0030" -> 30
    return f"P{numbers.max() + 1:04d}"                     # 31 -> "P0031"


def add_patient(info):
    """Add a new patient. info is a dictionary like {"name": ..., "age": ...}."""
    patients = load_patients()
    new_id = next_patient_id(patients)
    info["patient_id"] = new_id
    new_row = pd.DataFrame([info])             # one-row table
    patients = pd.concat([patients, new_row])  # stick it under the old table
    save_patients(patients)
    return new_id


def update_patient(patient_id, info):
    """Change the details of an existing patient."""
    patients = load_patients()
    row = patients["patient_id"] == patient_id            # True only for this patient
    for column, value in info.items():
        patients.loc[row, column] = value
    save_patients(patients)


def delete_patient(patient_id):
    """Delete a patient AND all of their readings."""
    patients = load_patients()
    save_patients(patients[patients["patient_id"] != patient_id])
    vitals = load_vitals()
    save_vitals(vitals[vitals["patient_id"] != patient_id])


def search_patients(text):
    """Find patients whose ID, name or ward contains the text (not case-sensitive)."""
    patients = load_patients()
    text = text.strip().lower()
    match = (patients["patient_id"].str.lower().str.contains(text)
             | patients["name"].str.lower().str.contains(text)
             | patients["ward"].str.lower().str.contains(text))
    return patients[match]


# ---------------------------------------------------------------------
# Vital-sign readings
# ---------------------------------------------------------------------
def add_reading(reading):
    """Add one vital-sign reading (a dictionary with the VITAL_COLUMNS keys)."""
    vitals = load_vitals()
    new_row = pd.DataFrame([reading])
    new_row["date_time"] = pd.to_datetime(new_row["date_time"])
    vitals = pd.concat([vitals, new_row])
    save_vitals(vitals)


def vitals_with_patient_details():
    """
    Join the two tables (like a SQL JOIN) so that every reading also has the
    patient's name, age, gender and ward. pandas merge() does this.
    """
    vitals = load_vitals()
    patients = load_patients()[["patient_id", "name", "age", "gender", "ward"]]
    merged = vitals.merge(patients, on="patient_id")
    merged["age"] = merged["age"].astype(int)
    return merged.sort_values("date_time")
