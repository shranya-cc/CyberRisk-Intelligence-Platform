import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import joblib
import json
import os
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CyberRisk Intelligence Platform",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Theme & CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Jost:wght@300;400;500&display=swap');

/* ── Rain animation ── */
@keyframes rain {
    0%   { transform: translateY(-100vh) translateX(0px);   opacity: 0; }
    10%  { opacity: 0.6; }
    90%  { opacity: 0.4; }
    100% { transform: translateY(110vh)  translateX(40px);  opacity: 0; }
}
@keyframes sway {
    0%, 100% { transform: rotate(-1deg); }
    50%       { transform: rotate(1deg); }
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0);    }
}
@keyframes pulse-rose {
    0%, 100% { box-shadow: 0 0 0 0 rgba(196, 132, 142, 0.18); }
    50%       { box-shadow: 0 0 18px 4px rgba(196, 132, 142, 0.28); }
}

/* ── Rain drops layer ── */
.rain-container {
    position: fixed; top: 0; left: 0;
    width: 100vw; height: 100vh;
    pointer-events: none; z-index: 0; overflow: hidden;
}
.drop {
    position: absolute; top: -20px;
    width: 1px; background: linear-gradient(to bottom, transparent, rgba(196,172,184,0.35));
    border-radius: 2px; animation: rain linear infinite;
}

/* ── Global background ── */
.stApp {
    background: linear-gradient(160deg, #1a1518 0%, #221d20 40%, #1e1a1c 70%, #1a1518 100%) !important;
    font-family: 'Jost', sans-serif;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e1619 0%, #241e21 100%) !important;
    border-right: 1px solid rgba(196, 132, 142, 0.2) !important;
}
[data-testid="stSidebar"] * { color: #e8d5d8 !important; }

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }

/* ── Typography ── */
h1, h2, h3 { font-family: 'Cormorant Garamond', serif !important; }

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(42,32,36,0.95) 0%, rgba(52,38,43,0.95) 100%) !important;
    border: 1px solid rgba(196, 132, 142, 0.25) !important;
    border-radius: 16px !important;
    padding: 1.2rem 1.4rem !important;
    animation: fadeIn 0.6s ease both, pulse-rose 4s ease-in-out infinite;
    backdrop-filter: blur(8px);
}
[data-testid="stMetricLabel"]  { color: #c4848e !important; font-family: 'Jost', sans-serif !important; font-size: 0.78rem !important; letter-spacing: 0.12em !important; text-transform: uppercase !important; }
[data-testid="stMetricValue"]  { color: #f0e6e8 !important; font-family: 'Cormorant Garamond', serif !important; font-size: 2.1rem !important; font-weight: 300 !important; }
[data-testid="stMetricDelta"]  { color: #a87a84 !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(196, 132, 142, 0.2) !important;
    border-radius: 12px !important;
    overflow: hidden;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #7a3f48 0%, #9e5460 100%) !important;
    color: #f9eef0 !important;
    border: none !important;
    border-radius: 30px !important;
    padding: 0.55rem 2rem !important;
    font-family: 'Jost', sans-serif !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.1em !important;
    transition: all 0.3s ease !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #9e5460 0%, #b8687a 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(196, 132, 142, 0.3) !important;
}

/* ── Selectbox / slider ── */
.stSelectbox > div > div, .stMultiSelect > div > div {
    background: rgba(42,32,36,0.9) !important;
    border: 1px solid rgba(196,132,142,0.3) !important;
    border-radius: 10px !important;
    color: #e8d5d8 !important;
}

/* ── Divider rose ── */
.rose-divider {
    text-align: center; margin: 1.2rem 0;
    color: rgba(196,132,142,0.5); font-size: 1.1rem; letter-spacing: 0.5em;
}

/* ── Section card ── */
.section-card {
    background: linear-gradient(135deg, rgba(38,28,32,0.97) 0%, rgba(48,35,40,0.97) 100%);
    border: 1px solid rgba(196,132,142,0.18);
    border-radius: 20px; padding: 1.6rem 2rem; margin-bottom: 1.4rem;
    animation: fadeIn 0.7s ease both;
    backdrop-filter: blur(10px);
}

/* ── Risk badges ── */
.badge-low      { background: rgba(100,160,120,0.2); color: #8ecfa8; border: 1px solid rgba(100,160,120,0.4); border-radius: 20px; padding: 2px 12px; font-size:0.78rem; }
.badge-medium   { background: rgba(200,160,80,0.2);  color: #e8c87a; border: 1px solid rgba(200,160,80,0.4);  border-radius: 20px; padding: 2px 12px; font-size:0.78rem; }
.badge-high     { background: rgba(200,110,70,0.2);  color: #e8a07a; border: 1px solid rgba(200,110,70,0.4);  border-radius: 20px; padding: 2px 12px; font-size:0.78rem; }
.badge-critical { background: rgba(196,84,94,0.2);   color: #e87a84; border: 1px solid rgba(196,84,94,0.4);   border-radius: 20px; padding: 2px 12px; font-size:0.78rem; }

/* ── Header banner ── */
.hero-banner {
    background: linear-gradient(135deg, rgba(74,44,52,0.7) 0%, rgba(42,28,34,0.7) 100%);
    border: 1px solid rgba(196,132,142,0.25);
    border-radius: 24px; padding: 2rem 2.5rem; margin-bottom: 1.8rem;
    backdrop-filter: blur(12px);
    animation: fadeIn 0.5s ease both;
}
</style>
""", unsafe_allow_html=True)

# ── Rain drops (JS generated) ────────────────────────────────────────────────
rain_drops = ""
for i in range(60):
    left   = np.random.randint(0, 100)
    height = np.random.randint(60, 160)
    delay  = round(np.random.uniform(0, 6), 2)
    dur    = round(np.random.uniform(1.4, 3.2), 2)
    opacity= round(np.random.uniform(0.2, 0.55), 2)
    rain_drops += f'<div class="drop" style="left:{left}%;height:{height}px;animation-delay:{delay}s;animation-duration:{dur}s;opacity:{opacity};"></div>\n'

st.markdown(f'<div class="rain-container">{rain_drops}</div>', unsafe_allow_html=True)

# ── Rain audio ───────────────────────────────────────────────────────────────
st.markdown("""
<audio autoplay loop style="display:none">
  <source src="https://www.soundjay.com/nature/sounds/rain-03.mp3" type="audio/mpeg">
</audio>
""", unsafe_allow_html=True)

# ── Load data & models ────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results_path = os.path.join(base, 'models', 'results.csv')
    features_path = os.path.join(base, 'models', 'selected_features.json')
    df = pd.read_csv(results_path)
    with open(features_path) as f:
        features = json.load(f)
    return df, features

@st.cache_resource
def load_models():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    iso   = joblib.load(os.path.join(base, 'models', 'isolation_forest.joblib'))
    xgb   = joblib.load(os.path.join(base, 'models', 'xgboost_risk_scorer.joblib'))
    scaler= joblib.load(os.path.join(base, 'models', 'scaler.joblib'))
    return iso, xgb, scaler

df, selected_features = load_data()
iso_forest, xgb_model, scaler = load_models()

# ── Colour palette ────────────────────────────────────────────────────────────
PALETTE = {
    'Low':      '#8ecfa8',
    'Medium':   '#e8c87a',
    'High':     '#e8a07a',
    'Critical': '#e87a84',
    'BENIGN':   '#a8c4d4',
    'DDoS':     '#e87a84',
    'PortScan': '#c4a0d4',
    'Bot':      '#e8c87a',
}
plt.rcParams.update({
    'figure.facecolor': '#1e1a1c',
    'axes.facecolor':   '#241e21',
    'axes.edgecolor':   '#3a2d31',
    'axes.labelcolor':  '#c4a0a8',
    'xtick.color':      '#a08088',
    'ytick.color':      '#a08088',
    'text.color':       '#e8d5d8',
    'grid.color':       '#2e2428',
    'grid.alpha':       0.5,
})

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 0.5rem;'>
        <div style='font-size:2.2rem;'>🌸</div>
        <div style='font-family:Cormorant Garamond,serif; font-size:1.1rem;
                    color:#c4848e; letter-spacing:0.08em;'>CyberRisk</div>
        <div style='font-family:Jost,sans-serif; font-size:0.7rem;
                    color:#7a5c62; letter-spacing:0.18em; text-transform:uppercase;'>
            Intelligence Platform</div>
    </div>
    <hr style='border-color:rgba(196,132,142,0.2); margin:0.8rem 0;'>
    """, unsafe_allow_html=True)

    page = st.radio("Navigate", ["🏠  Overview", "📊  Risk Analysis", "🔍  Flow Explorer", "📄  Generate Report"], label_visibility="collapsed")

    st.markdown("<hr style='border-color:rgba(196,132,142,0.15);'>", unsafe_allow_html=True)

    # Filters
    st.markdown("<p style='font-size:0.72rem;letter-spacing:0.15em;text-transform:uppercase;color:#7a5c62;'>Filters</p>", unsafe_allow_html=True)
    risk_filter   = st.multiselect("Risk Level",   ['Low','Medium','High','Critical'], default=['Low','Medium','High','Critical'])
    label_filter  = st.multiselect("Traffic Type", df['Actual_Label'].unique().tolist(), default=df['Actual_Label'].unique().tolist())

    st.markdown("<hr style='border-color:rgba(196,132,142,0.15);'>", unsafe_allow_html=True)
    st.markdown(f"<p style='font-size:0.68rem;color:#5a4448;text-align:center;'>NIST CSF 2.0 Aligned<br>Dataset: CICIDS 2017<br>Updated: {datetime.now().strftime('%d %b %Y')}</p>", unsafe_allow_html=True)

# ── Filter data ───────────────────────────────────────────────────────────────
filtered = df[df['Risk_Level'].isin(risk_filter) & df['Actual_Label'].isin(label_filter)]

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: OVERVIEW
# ─────────────────────────────────────────────────────────────────────────────
if "Overview" in page:
    # Hero
    st.markdown(f"""
    <div class="hero-banner">
        <div style='font-family:Cormorant Garamond,serif; font-size:2.4rem; font-weight:300;
                    color:#e8d0d4; line-height:1.1;'>
            CyberRisk Intelligence Platform
        </div>
        <div style='font-family:Jost,sans-serif; font-size:0.85rem; color:#9a7a80;
                    letter-spacing:0.12em; margin-top:0.4rem; text-transform:uppercase;'>
            Network Anomaly Detection · Risk Scoring · NIST CSF 2.0
        </div>
        <div style='margin-top:1rem; display:flex; gap:1rem; flex-wrap:wrap;'>
            <span style='font-size:0.75rem; color:#c4848e; background:rgba(196,132,142,0.1);
                         padding:4px 14px; border-radius:20px; border:1px solid rgba(196,132,142,0.25);'>
                🌸 Isolation Forest
            </span>
            <span style='font-size:0.75rem; color:#c4848e; background:rgba(196,132,142,0.1);
                         padding:4px 14px; border-radius:20px; border:1px solid rgba(196,132,142,0.25);'>
                🌸 XGBoost + SHAP
            </span>
            <span style='font-size:0.75rem; color:#c4848e; background:rgba(196,132,142,0.1);
                         padding:4px 14px; border-radius:20px; border:1px solid rgba(196,132,142,0.25);'>
                🌸 Azure Deployed
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # KPI cards
    total       = len(filtered)
    critical    = len(filtered[filtered['Risk_Level'] == 'Critical'])
    anomalies   = len(filtered[filtered['Risk_Level'].isin(['High','Critical'])])
    avg_risk    = filtered['Risk_Score'].mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Flows Analysed", f"{total:,}")
    c2.metric("Critical Risk Flows",  f"{critical:,}", delta=f"{critical/total*100:.1f}% of total" if total else "0%")
    c3.metric("High + Critical",      f"{anomalies:,}")
    c4.metric("Avg Risk Score",       f"{avg_risk:.3f}")

    st.markdown('<div class="rose-divider">🌸 ✦ 🌸</div>', unsafe_allow_html=True)

    # Charts row
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Traffic Distribution")
        fig, ax = plt.subplots(figsize=(5, 4))
        counts  = filtered['Actual_Label'].value_counts()
        colors  = [PALETTE.get(l, '#c4848e') for l in counts.index]
        wedges, texts, autotexts = ax.pie(
            counts.values, labels=counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90,
            wedgeprops={'edgecolor': '#1e1a1c', 'linewidth': 2},
            textprops={'color': '#e8d5d8', 'fontsize': 9}
        )
        for at in autotexts: at.set_color('#1e1a1c'); at.set_fontweight('bold')
        ax.set_facecolor('#241e21'); fig.patch.set_facecolor('#1e1a1c')
        st.pyplot(fig); plt.close()

    with col2:
        st.markdown("#### Risk Level Breakdown")
        fig, ax = plt.subplots(figsize=(5, 4))
        rl      = filtered['Risk_Level'].value_counts().reindex(['Low','Medium','High','Critical']).fillna(0)
        colors  = [PALETTE[r] for r in rl.index]
        bars    = ax.bar(rl.index, rl.values, color=colors, edgecolor='#1e1a1c', linewidth=1.5, width=0.55)
        for bar, val in zip(bars, rl.values):
            if val > 0:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(rl.values)*0.02,
                        f'{int(val):,}', ha='center', va='bottom', fontsize=8, color='#c4a0a8')
        ax.set_ylabel("Flows", fontsize=9); ax.grid(axis='y', alpha=0.3)
        ax.spines[['top','right']].set_visible(False)
        fig.patch.set_facecolor('#1e1a1c'); ax.set_facecolor('#241e21')
        st.pyplot(fig); plt.close()

    # Risk score histogram
    st.markdown("#### Risk Score Distribution")
    fig, ax = plt.subplots(figsize=(11, 3.5))
    for label in filtered['Actual_Label'].unique():
        subset = filtered[filtered['Actual_Label'] == label]['Risk_Score']
        ax.hist(subset, bins=60, alpha=0.65, label=label,
                color=PALETTE.get(label, '#c4848e'), edgecolor='none')
    ax.axvline(0.30, color='#8ecfa8', linestyle='--', linewidth=1, alpha=0.7, label='Low threshold')
    ax.axvline(0.60, color='#e8c87a', linestyle='--', linewidth=1, alpha=0.7, label='Medium threshold')
    ax.axvline(0.85, color='#e87a84', linestyle='--', linewidth=1, alpha=0.7, label='High threshold')
    ax.set_xlabel("Risk Score", fontsize=9); ax.set_ylabel("Flows", fontsize=9)
    ax.legend(fontsize=8, framealpha=0.3, facecolor='#2a1e22')
    ax.spines[['top','right']].set_visible(False); ax.grid(axis='y', alpha=0.3)
    fig.patch.set_facecolor('#1e1a1c'); ax.set_facecolor('#241e21')
    st.pyplot(fig); plt.close()

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: RISK ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
elif "Risk Analysis" in page:
    st.markdown("""
    <div style='font-family:Cormorant Garamond,serif; font-size:2rem; color:#e8d0d4; margin-bottom:0.2rem;'>
        Risk Analysis
    </div>
    <div style='font-size:0.75rem; color:#7a5c62; letter-spacing:0.15em; text-transform:uppercase; margin-bottom:1.5rem;'>
        NIST CSF Mapping · Model Performance · Feature Insights
    </div>
    """, unsafe_allow_html=True)

    # NIST CSF table
    st.markdown("#### NIST CSF 2.0 Alignment")
    nist_data = {
        'CSF Function': ['Govern','Identify','Protect','Detect','Respond','Recover'],
        'Platform Component': ['SRS + config.yaml','EDA + Feature Engineering','Docker + Azure Security',
                               'Isolation Forest','XGBoost Risk Scorer','PDF Report + Azure Blob'],
        'Status': ['✅ Complete','✅ Complete','✅ Complete','✅ Complete','✅ Complete','✅ Complete']
    }
    nist_df = pd.DataFrame(nist_data)
    st.dataframe(nist_df, use_container_width=True, hide_index=True)

    st.markdown('<div class="rose-divider">🌸 ✦ 🌸</div>', unsafe_allow_html=True)

    # Model performance
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Isolation Forest Performance")
        perf_if = pd.DataFrame({
            'Class':     ['Benign','Attack'],
            'Precision': [0.73, 0.80],
            'Recall':    [0.95, 0.37],
            'F1-Score':  [0.82, 0.50]
        })
        st.dataframe(perf_if, use_container_width=True, hide_index=True)
        st.caption("Unsupervised — trained on benign traffic only")

    with col2:
        st.markdown("#### XGBoost Risk Scorer Performance")
        perf_xgb = pd.DataFrame({
            'Class':     ['BENIGN','Bot','DDoS','PortScan'],
            'Precision': [1.00, 0.82, 1.00, 1.00],
            'Recall':    [1.00, 0.69, 1.00, 0.99],
            'F1-Score':  [1.00, 0.75, 1.00, 1.00]
        })
        st.dataframe(perf_xgb, use_container_width=True, hide_index=True)
        st.caption("Supervised — 4-class classification")

    st.markdown('<div class="rose-divider">🌸 ✦ 🌸</div>', unsafe_allow_html=True)

    # SHAP plot
    st.markdown("#### SHAP Feature Importance")
    shap_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             'reports', 'figures', 'shap_bar.png')
    if os.path.exists(shap_path):
        st.image(shap_path, use_column_width=True)
    else:
        st.info("SHAP plot not found — run the notebook first.")

    # Known limitations
    st.markdown("#### ⚠️ Known Limitations")
    st.markdown("""
    <div class="section-card">
        <p style='color:#e8d5d8; font-size:0.88rem; line-height:1.7;'>
        <b style='color:#c4848e;'>Synthetic Dataset Caveat:</b> CICIDS 2017 is a lab-generated dataset.
        DDoS and PortScan attack features show near-zero variance (std ≈ 0.005),
        indicating uniform tool-generated traffic. This explains the model's near-perfect scores
        and means performance on real-world heterogeneous traffic may differ significantly.<br><br>
        <b style='color:#c4848e;'>Recommendation:</b> Validate against real-world pcap captures
        and implement concept drift monitoring before production deployment.
        </p>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: FLOW EXPLORER
# ─────────────────────────────────────────────────────────────────────────────
elif "Flow Explorer" in page:
    st.markdown("""
    <div style='font-family:Cormorant Garamond,serif; font-size:2rem; color:#e8d0d4; margin-bottom:0.2rem;'>
        Flow Explorer
    </div>
    <div style='font-size:0.75rem; color:#7a5c62; letter-spacing:0.15em; text-transform:uppercase; margin-bottom:1.5rem;'>
        Browse · Filter · Investigate
    </div>
    """, unsafe_allow_html=True)

    # Summary row
    c1, c2, c3 = st.columns(3)
    c1.metric("Filtered Flows",    f"{len(filtered):,}")
    c2.metric("Avg Risk Score",    f"{filtered['Risk_Score'].mean():.4f}")
    c3.metric("Critical Detected", f"{len(filtered[filtered['Risk_Level']=='Critical']):,}")

    st.markdown('<div class="rose-divider">🌸 ✦ 🌸</div>', unsafe_allow_html=True)

    # Risk score slider
    min_score = st.slider("Minimum Risk Score", 0.0, 1.0, 0.0, 0.01)
    display_df = filtered[filtered['Risk_Score'] >= min_score][
        ['Actual_Label','Predicted_Label','Risk_Score','Risk_Level']
    ].sort_values('Risk_Score', ascending=False).head(500)

    st.dataframe(display_df, use_container_width=True, hide_index=True)
    st.caption(f"Showing top 500 of {len(filtered[filtered['Risk_Score'] >= min_score]):,} filtered flows")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: GENERATE REPORT
# ─────────────────────────────────────────────────────────────────────────────
elif "Report" in page:
    st.markdown("""
    <div style='font-family:Cormorant Garamond,serif; font-size:2rem; color:#e8d0d4; margin-bottom:0.2rem;'>
        Generate Risk Report
    </div>
    <div style='font-size:0.75rem; color:#7a5c62; letter-spacing:0.15em; text-transform:uppercase; margin-bottom:1.5rem;'>
        Consulting-Grade PDF · Auto-Generated
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="section-card">
        <p style='color:#c4848e; font-family:Cormorant Garamond,serif; font-size:1.2rem;'>Report Contents</p>
        <p style='color:#e8d5d8; font-size:0.87rem; line-height:1.8;'>
        ✦ Executive Summary<br>
        ✦ Risk Level Distribution<br>
        ✦ Anomaly Detection Results<br>
        ✦ XGBoost Risk Scoring Summary<br>
        ✦ NIST CSF Alignment Mapping<br>
        ✦ Known Limitations & Recommendations<br>
        ✦ Methodology & Dataset Description
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🌸  Generate & Download PDF Report"):
        with st.spinner("Weaving your report together..."):
            try:
                import sys, importlib.util
                src_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src')
                sys.path.insert(0, src_path)
                from report_generator import generate_report
                pdf_path = generate_report(df)
                with open(pdf_path, 'rb') as f:
                    st.download_button(
                        label="📄  Download Report",
                        data=f,
                        file_name=f"CyberRisk_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf"
                    )
                st.success("Report generated successfully! 🌸")
            except Exception as e:
                st.error(f"Report generation failed: {e}")
                st.info("Make sure report_generator.py is in the src/ folder.")