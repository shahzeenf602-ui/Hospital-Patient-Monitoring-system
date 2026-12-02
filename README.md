<p align="center">
  <img src="docs/images/banner.png" alt="Hospital Patient Monitoring and Disease Risk Analysis System" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/pandas-data-150458?logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/NumPy-statistics-013243?logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/Matplotlib-charts-11557C" alt="Matplotlib">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License">
</p>

<p align="center">
  A web application that keeps patient records, checks vital signs, flags abnormal readings,<br>
  estimates a risk level and turns the data into statistical reports and charts.
</p>

## 🚀 Live Demo

Try the deployed Hospital Patient Monitoring and Disease Risk Analysis System:

[**Open the live Streamlit app**](https://hospital-patient-monitoring-system-abtcoyhwvl47d5wveksdtt.streamlit.app/)

The app opens in your browser—no local installation is needed.
---

## Table of contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [How it works](#how-it-works)
- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Usage](#usage)
- [Results on the sample data](#results-on-the-sample-data)
- [Documentation](#documentation)
- [Limitations and future work](#limitations-and-future-work)
- [Team](#team)
- [License](#license)

---

## Overview

Hospital staff measure patients' vital signs many times a day. On paper, records are slow to search, an
abnormal value is easy to miss among hundreds of readings, and it is hard to see trends or decide who needs
attention first.

This project solves that with a simple, fully working application:

- **Patient records** are stored permanently and can be added, searched, edited and deleted.
- Every **vital-sign reading** (temperature, blood pressure, heart rate, oxygen saturation) is checked
  instantly against normal adult ranges.
- Each reading gets a **risk level** (Low, Medium or High) and a list of **possible health risks**.
- **Statistics and charts** summarise the whole hospital and each individual patient.

> **Note:** This is an educational project. All patients are fictional and the app is not a medical device.

## Features

| | Feature | Description |
|---|---|---|
| 👤 | **Patient records** | Add, search (by ID, name or ward), edit and delete patients |
| 🩺 | **Vital-sign entry** | Record temperature, blood pressure, heart rate and SpO₂ with input validation |
| ⚠️ | **Abnormality detection** | Each value is labelled Normal or abnormal (e.g. *Fever*, *High BP*, *Low oxygen*) |
| 🚦 | **Risk assessment** | Low / Medium / High risk, plus possible health risks for every abnormal value |
| 📄 | **Patient report** | Latest check, trend chart over time and the full reading history of one patient |
| 📊 | **Statistics** | Mean, median, standard deviation, percentiles, abnormal rates and group comparisons |
| 📈 | **Visualisations** | Bar charts, histogram, group comparison and trend line charts |
| 🏥 | **Dashboard** | Hospital totals and a list of patients who need attention, worst first |
| 💾 | **Persistent storage** | Data saved in CSV files, so nothing is lost when the app closes |
| ⬇️ | **CSV report** | Download the current status of all patients |

## Screenshots

| Dashboard | Patient report |
|:---:|:---:|
| <img src="docs/images/dashboard.png" alt="Dashboard" width="420"> | <img src="docs/images/patient-report.png" alt="Patient report" width="420"> |
| **Recording vital signs** | **Statistics and reports** |
| <img src="docs/images/record-vitals.png" alt="Recording vital signs" width="420"> | <img src="docs/images/statistics.png" alt="Statistics" width="420"> |

## How it works

<p align="center"><img src="docs/images/workflow.svg" alt="Workflow" width="100%"></p>

### Normal ranges used

| Vital sign | Normal | Abnormal | Danger (always High risk) |
|---|---|---|---|
| Temperature | 36.1 – 37.9 °C | below 36.1 → *Low temperature*; 38.0+ → *Fever* | 39.5 °C or more |
| Blood pressure | 90/60 – 139/89 mmHg | 140/90+ → *High BP*; below 90/60 → *Low BP* | 180/120 or more |
| Heart rate | 60 – 100 bpm | above 100 → *Fast*; below 60 → *Slow* | – |
| Oxygen (SpO₂) | 95 – 100 % | 90 – 94 % → *Low oxygen* | below 90 % |

### Risk level

The rule is deliberately simple: **count the abnormal vital signs.**

| Abnormal vital signs | Risk level |
|---|---|
| 0 | 🟢 Low |
| 1 | 🟡 Medium |
| 2 or more, **or** any danger value | 🔴 High |

## Architecture

<p align="center"><img src="docs/images/architecture.svg" alt="Architecture" width="100%"></p>

The code is split into **three files, each with a single responsibility**:

| File | Responsibility |
|---|---|
| [`app.py`](app.py) | User interface: the sidebar menu and five pages built with Streamlit |
| [`patient_data.py`](patient_data.py) | Data layer: loads and saves the CSV files with pandas (create, read, update, delete) |
| [`analysis.py`](analysis.py) | Analysis layer: vital-sign checks, risk level, NumPy statistics and Matplotlib charts |

## Tech stack

| Technology | Used for |
|---|---|
| **Python 3.10+** | Programming language |
| **Streamlit** | Web interface: forms, buttons, tables, charts |
| **pandas** | Reading and writing CSV files, filtering, merging, grouping |
| **NumPy** | Statistics: mean, median, standard deviation, min, max, percentiles |
| **Matplotlib** | All charts |
| **CSV files** | Simple, persistent data storage |

## Project structure

```
hospital-patient-monitoring/
├── app.py                  # Streamlit user interface (5 pages)
├── patient_data.py         # Load / save / add / update / delete data (pandas + CSV)
├── analysis.py             # Vital-sign checks, risk level, statistics, charts
├── requirements.txt        # Python dependencies
├── 1_install.bat           # Windows: install dependencies (double-click)
├── 2_run_app.bat           # Windows: start the app (double-click)
├── data/
│   ├── patients.csv        # 30 fictional patients
│   └── vitals.csv          # 205 vital-sign readings
├── docs/
│   ├── USER_GUIDE.md       # How to use every page
│   └── images/             # Screenshots and diagrams used in this README
├── presentation/
│   ├── Hospital_Patient_Monitoring_Slides.pdf
│   └── Hospital_Patient_Monitoring_Slides.pptx
├── LICENSE
└── README.md
```

## Getting started

### Prerequisites

- Python **3.10 or newer** ([python.org](https://www.python.org/downloads/) or Anaconda)

### Installation

```bash
git clone https://github.com/ZenabNoor/hospital-patient-monitoring.git
cd hospital-patient-monitoring
pip install -r requirements.txt
```

### Run the app

```bash
python -m streamlit run app.py
```

The app opens in your browser at **https://hospital-patient-monitoring-system-abtcoyhwvl47d5wveksdtt.streamlit.app/**.

> **Windows shortcut:** double-click `1_install.bat` once, then `2_run_app.bat` every time you want to start the app.

## Usage

1. **Dashboard:** see totals and the patients who need attention.
2. **Patient Records:** add a new patient, or search, edit and delete existing ones.
3. **Record Vital Signs:** choose a patient, enter the four vital signs and click *Save and check*.
4. **Patient Report:** view one patient's latest check, trend chart and full history.
5. **Statistics and Reports:** summary statistics, abnormal rates, distributions, group comparisons and a CSV download.

A step-by-step guide with screenshots is in [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

### Example

Recording **38.6 °C, 104/66 mmHg, 118 bpm, 93 % SpO₂** for a patient gives:

| Vital sign | Result |
|---|---|
| Temperature | ⚠️ Fever |
| Blood pressure | ✅ Normal |
| Heart rate | ⚠️ Fast heart rate |
| Oxygen | ⚠️ Low oxygen |
| **Risk level** | **High** (3 abnormal values) |

## Results on the sample data

The repository includes 30 fictional patients and 205 readings.

| Measure | Value |
|---|---|
| Patients by current risk | 17 Low · 8 Medium · 5 High |
| Readings with at least one abnormal value | 49 % |
| Most often abnormal | Blood pressure (24.4 %) and heart rate (23.9 %) |
| Mean temperature / heart rate / SpO₂ | 37.1 °C / 83.6 bpm / 96.6 % |

## Documentation

| Document | Contents |
|---|---|
| [User guide](docs/USER_GUIDE.md) | How to install, run and use each page, troubleshooting |
| [Presentation (PDF)](presentation/Hospital_Patient_Monitoring_Slides.pdf) | Project presentation slides |

## Limitations and future work

| Current limitation | Possible improvement |
|---|---|
| Educational prototype, not clinically validated | Validate the rules with doctors and anonymised real data |
| Same normal ranges for every adult | Age- and condition-specific ranges (children, elderly, pregnancy) |
| Readings are typed in by hand | Automatic readings from medical devices (IoT) |
| No login or access control | User accounts and roles for doctors and nurses |
| CSV storage suits small data only | A database such as SQLite or PostgreSQL |
| Rule-based risk assessment | Machine-learning risk prediction trained on real hospital data |

## Team

Developed as a group project for the **BS Artificial Intelligence** programme.

| Name | Registration no. | Main contribution |
|---|---|---|
| **Zenab Noor** | BSAI51S25R001 | Patient records and data storage (`patient_data.py`), application structure |
| **Saba Maryam** | BSAI51S25R005 | Vital-sign checks and risk assessment (`analysis.py`, parts 1–2), patient report |
| **Shahzeen Fatima** | BSAI51S25R009 | Statistics and visualisations (`analysis.py`, parts 3–4), dashboard |

## License

This project is licensed under the [MIT License](LICENSE).

> **Disclaimer:** For educational purposes only. The risk levels are simple rule-based hints, not medical advice.
> All patient data in this repository is fictional.
