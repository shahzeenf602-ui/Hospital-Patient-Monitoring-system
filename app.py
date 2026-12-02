"""
app.py  -  the screens of the application (made with Streamlit)
================================================================
Run it with:   python -m streamlit run app.py

How Streamlit works: every time you click a button or change a value,
Streamlit runs this whole file again from top to bottom and redraws the page.

This file only shows things on the screen. It uses:
    patient_data.py -> to save and load patients and readings (CSV files)
    analysis.py     -> to check vital signs, calculate statistics and draw charts
"""

from datetime import datetime

import matplotlib.pyplot as plt
import streamlit as st

import analysis
import patient_data

st.set_page_config(page_title="Hospital Patient Monitoring", page_icon="🏥", layout="wide")


# ---------------------------------------------------------------------
# Small helper functions
# ---------------------------------------------------------------------
def show_chart(fig):
    """Show a Matplotlib figure on the page, then close it to free memory."""
    st.pyplot(fig)
    plt.close(fig)


def show_status(label, value_text, status):
    """Show one vital sign in a green box if Normal, otherwise in a red box."""
    if status == "Normal":
        st.success(f"**{label}**  \n{value_text}  \n✔ Normal")
    else:
        st.error(f"**{label}**  \n{value_text}  \n⚠ {status}")


def show_risk(result):
    """Show the risk level and the possible health risks of one reading."""
    risk = result["risk_level"]
    message = f"### Risk level: {risk}  \nAbnormal vital signs: {result['abnormal_count']} of 4"
    if risk == "High":
        st.error(message)
    elif risk == "Medium":
        st.warning(message)
    else:
        st.success(message)
    if result["possible_risks"]:
        st.write("**Possible health risks:**")
        for item in result["possible_risks"]:
            st.write("- " + item)


def show_reading_result(temperature, systolic, diastolic, heart_rate, spo2):
    """Check one reading and show the four vital signs and the risk level."""
    result = analysis.check_reading(temperature, systolic, diastolic, heart_rate, spo2)
    s = result["statuses"]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        show_status("Temperature", f"{temperature} °C", s["Temperature"])
    with c2:
        show_status("Blood pressure", f"{systolic}/{diastolic} mmHg", s["Blood pressure"])
    with c3:
        show_status("Heart rate", f"{heart_rate} bpm", s["Heart rate"])
    with c4:
        show_status("Oxygen (SpO2)", f"{spo2} %", s["Oxygen (SpO2)"])
    show_risk(result)


def choose_patient(patients, label="Choose a patient"):
    """Drop-down list of patients; returns the chosen patient_id."""
    options = patients["patient_id"] + " - " + patients["name"]
    choice = st.selectbox(label, options)
    return choice.split(" - ")[0]                 # "P0031 - Hina Rauf" -> "P0031"


# ---------------------------------------------------------------------
# PAGE 1 - Dashboard
# ---------------------------------------------------------------------
def dashboard_page():
    st.title("🏥 Dashboard")
    st.write("Current condition of all patients, based on their latest vital signs.")

    vitals = patient_data.vitals_with_patient_details()
    if len(vitals) == 0:
        st.info("No readings yet. Add a patient and record their vital signs first.")
        return
    checked = analysis.add_check_columns(vitals)
    latest = analysis.latest_readings(checked)
    counts = analysis.risk_counts(latest)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Patients", len(patient_data.load_patients()))
    c2.metric("Readings", len(vitals))
    c3.metric("High-risk patients", counts["High"])
    c4.metric("Medium-risk patients", counts["Medium"])

    st.subheader("Patients who need attention")
    attention = latest[latest["risk_level"] != "Low"].sort_values("abnormal_count", ascending=False)
    st.dataframe(attention[["patient_id", "name", "ward", "temperature", "systolic_bp", "diastolic_bp",
                            "heart_rate", "spo2", "abnormal_count", "risk_level"]], hide_index=True)

    left, right = st.columns(2)
    with left:
        show_chart(analysis.risk_bar_chart(counts))
    with right:
        show_chart(analysis.abnormal_bar_chart(analysis.abnormal_counts(checked)))


# ---------------------------------------------------------------------
# PAGE 2 - Patients (add, search, edit, delete)
# ---------------------------------------------------------------------
def patients_page():
    st.title("👤 Patient Records")
    tab_add, tab_manage = st.tabs(["Add new patient", "Search, edit or delete"])

    with tab_add:
        with st.form("add_patient_form", clear_on_submit=True):
            name = st.text_input("Full name")
            age = st.number_input("Age", min_value=0, max_value=120, value=30)
            gender = st.selectbox("Gender", ["Female", "Male"])
            blood_group = st.selectbox("Blood group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
            phone = st.text_input("Phone")
            ward = st.selectbox("Ward", ["General Ward", "Cardiology", "Pulmonology", "Medicine", "ICU"])
            history = st.text_input("Medical history")
            submitted = st.form_submit_button("Add patient")

        if submitted:
            if len(name.strip()) < 3:
                st.error("Please enter the patient's full name (at least 3 letters).")
            else:
                new_id = patient_data.add_patient({
                    "name": name.strip(), "age": age, "gender": gender, "blood_group": blood_group,
                    "phone": phone, "ward": ward, "medical_history": history,
                    "admission_date": datetime.now().strftime("%Y-%m-%d"),
                })
                st.success(f"Patient added with ID {new_id}.")

    with tab_manage:
        text = st.text_input("Search by ID, name or ward")
        results = patient_data.search_patients(text) if text else patient_data.load_patients()
        st.write(f"{len(results)} patient(s) found")
        st.dataframe(results, hide_index=True)
        if len(results) == 0:
            return

        patient_id = choose_patient(results, "Choose a patient to edit or delete")
        patients = patient_data.load_patients()
        patient = patients[patients["patient_id"] == patient_id].iloc[0]

        with st.form("edit_form"):
            new_name = st.text_input("Full name", value=patient["name"])
            new_age = st.number_input("Age", min_value=0, max_value=120, value=int(patient["age"]))
            new_phone = st.text_input("Phone", value=patient["phone"])
            new_ward = st.text_input("Ward", value=patient["ward"])
            new_history = st.text_input("Medical history", value=patient["medical_history"])
            save = st.form_submit_button("Save changes")
        if save:
            patient_data.update_patient(patient_id, {"name": new_name, "age": new_age, "phone": new_phone,
                                                     "ward": new_ward, "medical_history": new_history})
            st.success("Changes saved.")

        confirm = st.checkbox("I want to delete this patient and all their readings")
        if st.button("Delete patient", disabled=not confirm):
            patient_data.delete_patient(patient_id)
            st.success(f"Patient {patient_id} deleted.")


# ---------------------------------------------------------------------
# PAGE 3 - Record vital signs
# ---------------------------------------------------------------------
def record_vitals_page():
    st.title("🩺 Record Vital Signs")
    patients = patient_data.load_patients()
    if len(patients) == 0:
        st.info("Add a patient first.")
        return
    patient_id = choose_patient(patients)

    with st.form("vitals_form"):
        c1, c2, c3, c4, c5 = st.columns(5)
        temperature = c1.number_input("Temperature (°C)", 30.0, 45.0, 37.0, step=0.1)
        systolic = c2.number_input("Systolic BP", 50, 250, 120)
        diastolic = c3.number_input("Diastolic BP", 30, 150, 80)
        heart_rate = c4.number_input("Heart rate (bpm)", 20, 220, 75)
        spo2 = c5.number_input("Oxygen SpO2 (%)", 50, 100, 98)
        submitted = st.form_submit_button("Save and check")

    if submitted:
        if diastolic >= systolic:
            st.error("Diastolic BP must be lower than systolic BP. Please check the numbers.")
            return
        patient_data.add_reading({
            "patient_id": patient_id,
            "date_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "temperature": round(temperature, 1), "systolic_bp": systolic, "diastolic_bp": diastolic,
            "heart_rate": heart_rate, "spo2": spo2,
        })
        st.success("Reading saved.")
        show_reading_result(round(temperature, 1), systolic, diastolic, heart_rate, spo2)


# ---------------------------------------------------------------------
# PAGE 4 - Report for one patient
# ---------------------------------------------------------------------
def patient_report_page():
    st.title("📄 Patient Report")
    patients = patient_data.load_patients()
    patient_id = choose_patient(patients)
    patient = patients[patients["patient_id"] == patient_id].iloc[0]
    st.write(f"**{patient['name']}** · {patient['age']} years · {patient['gender']} · {patient['ward']} · "
             f"History: {patient['medical_history']}")

    vitals = patient_data.vitals_with_patient_details()
    history = vitals[vitals["patient_id"] == patient_id]
    if len(history) == 0:
        st.info("No readings for this patient yet.")
        return

    last = history.iloc[-1]
    st.subheader(f"Latest reading ({last['date_time']:%d %b %Y, %H:%M})")
    show_reading_result(last["temperature"], last["systolic_bp"], last["diastolic_bp"],
                        last["heart_rate"], last["spo2"])

    st.subheader("Change over time")
    column = st.selectbox("Vital sign", list(analysis.VITAL_NAMES.keys()),
                          format_func=lambda c: analysis.VITAL_NAMES[c])
    low, high = analysis.NORMAL_LIMITS[column]
    show_chart(analysis.trend_chart(history, column, low, high))
    change = history[column].iloc[-1] - history[column].iloc[0]
    st.write(f"Change from first to latest reading: **{change:+.1f}**")

    st.subheader("All readings")
    checked = analysis.add_check_columns(history)
    st.dataframe(checked[["date_time", "temperature", "systolic_bp", "diastolic_bp", "heart_rate", "spo2",
                          "temp_status", "bp_status", "hr_status", "spo2_status", "risk_level"]],
                 hide_index=True)


# ---------------------------------------------------------------------
# PAGE 5 - Statistics and charts
# ---------------------------------------------------------------------
def statistics_page():
    st.title("📊 Statistics and Reports")
    vitals = patient_data.vitals_with_patient_details()
    if len(vitals) == 0:
        st.info("No readings yet.")
        return
    checked = analysis.add_check_columns(vitals)

    st.subheader("Summary statistics (NumPy)")
    st.dataframe(analysis.summary_statistics(checked), hide_index=True)

    st.subheader("Abnormal readings")
    table = analysis.abnormal_counts(checked)
    left, right = st.columns(2)
    with left:
        st.dataframe(table, hide_index=True)
    with right:
        show_chart(analysis.abnormal_bar_chart(table))

    st.subheader("Distribution of a vital sign")
    column = st.selectbox("Vital sign", list(analysis.VITAL_NAMES.keys()),
                          format_func=lambda c: analysis.VITAL_NAMES[c])
    show_chart(analysis.histogram(checked, column))

    st.subheader("Compare groups (pandas groupby)")
    group = st.radio("Group by", ["gender", "age_group", "ward"], horizontal=True)
    group_table = analysis.average_by_group(checked, group)
    st.dataframe(group_table, hide_index=True)
    show_chart(analysis.group_bar_chart(group_table, group, column))

    st.subheader("Download report")
    latest = analysis.latest_readings(checked)
    st.download_button("Download current status of all patients (CSV)",
                       latest.to_csv(index=False), "patient_report.csv", "text/csv")


# ---------------------------------------------------------------------
# Sidebar menu - choose which page to show
# ---------------------------------------------------------------------
st.sidebar.title("🏥 Patient Monitor")
page = st.sidebar.radio("Menu", ["Dashboard", "Patient Records", "Record Vital Signs",
                                 "Patient Report", "Statistics and Reports"])
st.sidebar.caption("Educational project - not for real medical use.")

if page == "Dashboard":
    dashboard_page()
elif page == "Patient Records":
    patients_page()
elif page == "Record Vital Signs":
    record_vitals_page()
elif page == "Patient Report":
    patient_report_page()
else:
    statistics_page()
