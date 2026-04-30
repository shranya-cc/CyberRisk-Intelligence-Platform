# 🌸 CyberRisk Intelligence Platform

> *Because understanding risk shouldn't require a PhD — it should be clear, visual, and actionable.*

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-ff4b4b?style=flat-square&logo=streamlit)
![XGBoost](https://img.shields.io/badge/XGBoost-Risk%20Scoring-orange?style=flat-square)
![NIST](https://img.shields.io/badge/NIST-CSF%202.0-purple?style=flat-square)
![Azure](https://img.shields.io/badge/Azure-Cloud%20Ready-0078D4?style=flat-square&logo=microsoftazure)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## What is this?

The **CyberRisk Intelligence Platform** is an end-to-end machine learning system that detects network anomalies, quantifies cyber risk, and delivers consulting-grade PDF risk reports — all wrapped in a beautiful, interactive Streamlit dashboard.

It was built to bridge three worlds that rarely talk to each other: **cybersecurity**, **GRC (Governance, Risk & Compliance)**, and **data science**. The result is a platform that a security analyst, a GRC manager, and a data scientist can all sit down with and actually use.

Think of it as your personal cyber risk analyst — one that never sleeps, never misses an anomaly, and always explains its reasoning. 🌸

---

## What it does

- Detects abnormal network traffic using an **Isolation Forest** (unsupervised — no labels needed)
- Scores every network flow with a risk probability using **XGBoost**
- Explains every prediction with **SHAP** — so you know *why*, not just *what*
- Displays everything on a **Streamlit dashboard** with an interactive, filterable interface
- Auto-generates a **consulting-grade PDF risk report** at the click of a button
- Maps all findings to the **NIST Cybersecurity Framework (CSF) 2.0**
- Designed for **Azure deployment** via Docker

---

## The stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Anomaly Detection | Isolation Forest (scikit-learn) |
| Risk Scoring | XGBoost Classifier |
| Explainability | SHAP (TreeExplainer) |
| Dashboard | Streamlit |
| PDF Reports | fpdf2 |
| Cloud Storage | Azure Blob Storage |
| Containerization | Docker |
| Dataset | CICIDS 2017 (University of New Brunswick) |
| Framework | NIST CSF 2.0 |

---

## Project structure

```
CyberRisk-Intelligence-Platform/
├── dashboard/
│   └── app.py                  # Streamlit dashboard — the face of the platform
├── src/
│   ├── report_generator.py     # Auto PDF report generation
│   └── azure_uploader.py       # Azure Blob Storage integration
├── models/
│   ├── isolation_forest.joblib # Trained anomaly detection model
│   ├── xgboost_risk_scorer.joblib # Trained risk scoring model
│   ├── scaler.joblib           # StandardScaler for feature normalization
│   └── selected_features.json  # Top 20 features used for modelling
├── notebooks/
│   └── CyberRisk_Intelligence_Platform_EDA_Modeling.ipynb
├── reports/
│   └── figures/                # EDA and SHAP plots
├── docs/
│   └── SRS_CyberRisk_Platform.docx  # Software Requirements Specification
├── Dockerfile                  # Container definition for deployment
├── requirements.txt            # All Python dependencies
├── .gitignore
└── README.md
```

---

## How to run it locally

**1. Clone the repo**
```bash
git clone https://github.com/shranya-cc/CyberRisk-Intelligence-Platform.git
cd CyberRisk-Intelligence-Platform
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the dashboard**
```bash
python -m streamlit run dashboard/app.py
```

**4. Open in browser**
```
http://localhost:8501
```

That's it. No complicated setup, no configuration files to hunt down. Just run and go. 🌸

---

## The dataset

This platform was built on the **CICIDS 2017** dataset from the University of New Brunswick — one of the most widely used network intrusion detection datasets in cybersecurity research.

The Friday capture files were used, containing four traffic types:

| Traffic Type | Count | % of Total |
|---|---|---|
| BENIGN | 394,777 | 64.1% |
| DDoS | 128,014 | 20.8% |
| PortScan | 90,694 | 14.7% |
| Bot | 1,948 | 0.3% |

**Dataset sources:**
- Official: https://www.unb.ca/cic/datasets/ids-2017.html
- Kaggle mirror: https://www.kaggle.com/datasets/chethuhn/network-intrusion-dataset

---

## How the models work

### Model 1 — Isolation Forest (Anomaly Detection)
Trained exclusively on benign traffic — it learns what "normal" looks like, then flags anything that deviates. No attack labels needed. This is the "something feels off" detector.

- Contamination: 0.05
- n_estimators: 100
- Benign Recall: 0.95

### Model 2 — XGBoost Risk Scorer
Trained on all four traffic classes to assign a precise risk probability to every network flow. Output is a score between 0.0 and 1.0, mapped to four risk levels:

| Risk Score | Risk Level | Action |
|---|---|---|
| 0.00 – 0.30 | Low | Monitor |
| 0.31 – 0.60 | Medium | Investigate |
| 0.61 – 0.85 | High | Respond |
| 0.86 – 1.00 | Critical | Contain & Recover |

- Overall Accuracy: 1.00
- AUC-ROC: > 0.99
- Bot F1-Score: 0.75 (limited by class size)

### SHAP Explainability
Every prediction comes with a reason. SHAP values show which features drove the risk score — making the model transparent enough for GRC audits and analyst review.

Top features driving risk classification:
1. Fwd Packet Length Max
2. Init_Win_bytes_forward
3. Bwd Packet Length Mean
4. PSH Flag Count
5. Packet Length Variance

---

## NIST CSF 2.0 Alignment

One of the things I'm most proud of in this project is that it's not just an ML model — it's a framework-aligned system.

| NIST Function | Platform Component |
|---|---|
| Govern | SRS Document + config management |
| Identify | EDA + Feature Engineering |
| Protect | Docker + Azure credential management |
| Detect | Isolation Forest anomaly detection |
| Respond | XGBoost risk scoring + dashboard alerts |
| Recover | PDF reports + Azure Blob Storage |

---

## Honest limitations

I believe good data science means being upfront about what your model can and can't do. So here's what you should know:

**CICIDS 2017 is synthetic.** The attack traffic was generated by tools like LOIC (for DDoS) and Nmap (for PortScan), which produce unnaturally uniform packet streams. DDoS and PortScan features show near-zero variance (std ≈ 0.005), which is why the model achieves near-perfect scores. Real-world traffic would be messier and performance would differ.

**The model is decisive by design.** Most flows are classified as either Low or Critical — very few fall in Medium or High. This reflects the bimodal nature of the dataset, not overconfidence in the model.

**No real-time capture.** The platform works on pre-processed CSV data. Live pcap integration and streaming inference are marked as future enhancements.

These aren't failures — they're documented, understood, and accounted for. That's what responsible ML looks like. 🌸

---

## What's next

- [ ] Validate on real-world pcap captures
- [ ] Add concept drift monitoring
- [ ] SMOTE oversampling for Bot class
- [ ] Microsoft Sentinel integration for live alerting
- [ ] Periodic model retraining pipeline

---

## Running with Docker

```bash
# Build the image
docker build -t cyberrisk-platform .

# Run the container
docker run -p 8501:8501 cyberrisk-platform
```

Access the dashboard at `http://localhost:8501`

---

## Azure deployment

The platform is designed for deployment on **Azure Container Instance (ACI)**. Models and reports are stored in **Azure Blob Storage**. Configure your credentials in a `.env` file:

```
AZURE_CONNECTION_STRING=your_connection_string_here
```

Then run `src/azure_uploader.py` to upload models and reports to Azure.

---

## Documentation

A full **Software Requirements Specification (SRS)** document is included in the repository under `docs/SRS_CyberRisk_Platform.docx`. It covers:

- Functional and non-functional requirements
- ML architecture and model specifications
- NIST CSF 2.0 alignment mapping
- Azure cloud architecture
- Risk register and mitigation strategies
- Testing strategy

---

## A note from the builder 🌸

This project started as a portfolio piece and turned into something I'm genuinely proud of. It sits at the intersection of three things I care about — data science, cybersecurity, and making complex risk concepts accessible to people who need them.

If you're reading this as a recruiter, interviewer, or fellow builder — thank you for taking the time. I'd love to talk about the technical decisions, the honest limitations, and where this goes next.

---

*Built with curiosity, caffeine, and a lot of late nights* ☕🌧️

---

**⭐ If you found this useful, a star on the repo goes a long way!**
