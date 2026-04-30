"""
report_generator.py
CyberRisk Intelligence Platform
Generates a consulting-grade PDF risk report using fpdf2.
"""

from fpdf import FPDF, XPos, YPos
from datetime import datetime
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import tempfile

#  Colour palette 
BG_DARK      = (26, 21, 24)
BG_MID       = (36, 28, 33)
ROSE         = (196, 132, 142)
ROSE_LIGHT   = (232, 208, 212)
ROSE_DARK    = (122, 63, 72)
TEXT_LIGHT   = (240, 230, 232)
TEXT_MID     = (180, 155, 160)
TEXT_MUTED   = (120, 92, 98)
GREEN        = (142, 207, 168)
YELLOW       = (232, 200, 122)
ORANGE       = (232, 160, 122)
RED          = (232, 122, 132)
WHITE        = (255, 255, 255)

RISK_COLORS  = {
    'Low':      GREEN,
    'Medium':   YELLOW,
    'High':     ORANGE,
    'Critical': RED,
}
LABEL_COLORS = {
    'BENIGN':   (168, 196, 212),
    'DDoS':     RED,
    'PortScan': (196, 160, 212),
    'Bot':      YELLOW,
}

def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

#  Helper: save matplotlib figure to temp file 
def _save_fig(fig, suffix='.png'):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    fig.savefig(tmp.name, dpi=140, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close(fig)
    return tmp.name

#  Chart generators 
def _chart_risk_distribution(df):
    plt.rcParams.update({'text.color': '#e8d5d8'})
    fig, ax = plt.subplots(figsize=(6, 3.2))
    fig.patch.set_facecolor('#1e1a1c')
    ax.set_facecolor('#241e21')
    rl = df['Risk_Level'].value_counts().reindex(['Low','Medium','High','Critical']).fillna(0)
    colors = [tuple(c/255 for c in RISK_COLORS[r]) for r in rl.index]
    bars = ax.bar(rl.index, rl.values, color=colors, edgecolor='#1e1a1c', linewidth=1.5, width=0.5)
    for bar, val in zip(bars, rl.values):
        if val > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(rl.values)*0.02,
                    f'{int(val):,}', ha='center', va='bottom', fontsize=8,
                    color='#e8d5d8', fontweight='bold')
    ax.set_ylabel('Number of Flows', fontsize=8, color='#c4a0a8')
    ax.set_title('Risk Level Distribution', fontsize=10, color='#e8d0d4', pad=10)
    ax.tick_params(colors='#a08088', labelsize=8)
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#3a2d31')
    ax.grid(axis='y', alpha=0.25, color='#2e2428')
    fig.tight_layout()
    return _save_fig(fig)

def _chart_traffic_pie(df):
    fig, ax = plt.subplots(figsize=(5, 4))
    fig.patch.set_facecolor('#1e1a1c')
    ax.set_facecolor('#1e1a1c')
    counts = df['Actual_Label'].value_counts()
    colors = [tuple(c/255 for c in LABEL_COLORS.get(l, (196,132,142))) for l in counts.index]
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=counts.index, autopct='%1.1f%%',
        colors=colors, startangle=90,
        wedgeprops={'edgecolor': '#1e1a1c', 'linewidth': 2},
        textprops={'color': '#e8d5d8', 'fontsize': 8}
    )
    for at in autotexts:
        at.set_color('#1e1a1c')
        at.set_fontweight('bold')
        at.set_fontsize(7)
    ax.set_title('Traffic Type Distribution', fontsize=10, color='#e8d0d4', pad=10)
    fig.tight_layout()
    return _save_fig(fig)

def _chart_risk_score_hist(df):
    fig, ax = plt.subplots(figsize=(6, 3))
    fig.patch.set_facecolor('#1e1a1c')
    ax.set_facecolor('#241e21')
    for label, color in LABEL_COLORS.items():
        subset = df[df['Actual_Label'] == label]['Risk_Score']
        if len(subset) > 0:
            ax.hist(subset, bins=50, alpha=0.65, label=label,
                    color=tuple(c/255 for c in color), edgecolor='none')
    for thresh, color, lbl in [(0.30, GREEN, 'Low'), (0.60, YELLOW, 'Med'), (0.85, ORANGE, 'High')]:
        ax.axvline(thresh, color=tuple(c/255 for c in color),
                   linestyle='--', linewidth=0.8, alpha=0.7)
    ax.set_xlabel('Risk Score', fontsize=8, color='#c4a0a8')
    ax.set_ylabel('Flows', fontsize=8, color='#c4a0a8')
    ax.set_title('Risk Score Distribution by Traffic Type', fontsize=10, color='#e8d0d4', pad=10)
    ax.legend(fontsize=7, framealpha=0.3, facecolor='#2a1e22', labelcolor='#e8d5d8')
    ax.tick_params(colors='#a08088', labelsize=7)
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#3a2d31')
    ax.grid(axis='y', alpha=0.25, color='#2e2428')
    fig.tight_layout()
    return _save_fig(fig)


#  PDF Class 
class CyberRiskReport(FPDF):

    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(18, 18, 18)
        self._temp_files = []

    #  Header 
    def header(self):
        if self.page_no() == 1:
            return
        self.set_fill_color(*BG_DARK)
        self.rect(0, 0, 210, 14, 'F')
        self.set_font('Helvetica', 'I', 7)
        self.set_text_color(*TEXT_MUTED)
        self.set_y(4)
        self.cell(0, 6, 'CyberRisk Intelligence Platform  .  Confidential Risk Report', align='L')
        self.set_y(4)
        self.cell(0, 6, f'Page {self.page_no()}', align='R')
        self.set_draw_color(*ROSE_DARK)
        self.set_line_width(0.3)
        self.line(18, 13, 192, 13)
        self.ln(6)

    #  Footer 
    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_draw_color(*ROSE_DARK)
        self.set_line_width(0.3)
        self.line(18, self.get_y(), 192, self.get_y())
        self.set_font('Helvetica', 'I', 6.5)
        self.set_text_color(*TEXT_MUTED)
        self.ln(1)
        self.cell(0, 5, 'NIST CSF 2.0 Aligned  .  Dataset: CICIDS 2017  .  For Academic & Portfolio Use Only', align='C')

    #  Utility: filled rect section header 
    def section_header(self, title, subtitle=''):
        self.set_fill_color(*BG_MID)
        self.set_draw_color(*ROSE_DARK)
        self.set_line_width(0.4)
        self.set_x(18)
        self.rect(18, self.get_y(), 174, 12, 'F')
        # left accent bar
        self.set_fill_color(*ROSE)
        self.rect(18, self.get_y(), 3, 12, 'F')
        self.set_y(self.get_y() + 2)
        self.set_x(24)
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(*ROSE_LIGHT)
        self.cell(0, 8, title.upper(), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        if subtitle:
            self.set_x(24)
            self.set_font('Helvetica', 'I', 7.5)
            self.set_text_color(*TEXT_MUTED)
            self.cell(0, 5, subtitle, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(3)

    #  Utility: body text 
    def body_text(self, text, size=9, color=TEXT_LIGHT, indent=0):
        self.set_x(18 + indent)
        self.set_font('Helvetica', '', size)
        self.set_text_color(*color)
        self.multi_cell(174 - indent, 5.5, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)

    #  Utility: KPI box row 
    def kpi_row(self, items):
        """items = list of (label, value, color) tuples, max 4"""
        n = len(items)
        box_w = 168 / n
        x_start = 18 + (174 - 168) / 2
        y = self.get_y()
        for i, (label, value, color) in enumerate(items):
            x = x_start + i * box_w + 1
            # box
            self.set_fill_color(*BG_MID)
            self.set_draw_color(*color)
            self.set_line_width(0.5)
            self.rect(x, y, box_w - 2, 20, 'FD')
            # value
            self.set_xy(x, y + 3)
            self.set_font('Helvetica', 'B', 14)
            self.set_text_color(*color)
            self.cell(box_w - 2, 8, str(value), align='C')
            # label
            self.set_xy(x, y + 11)
            self.set_font('Helvetica', '', 6.5)
            self.set_text_color(*TEXT_MUTED)
            self.cell(box_w - 2, 6, label.upper(), align='C')
        self.set_y(y + 24)

    #  Utility: simple table 
    def simple_table(self, headers, rows, col_widths, row_height=7):
        # Header row
        self.set_fill_color(*ROSE_DARK)
        self.set_text_color(*ROSE_LIGHT)
        self.set_font('Helvetica', 'B', 8)
        self.set_x(18)
        for h, w in zip(headers, col_widths):
            self.cell(w, row_height, h, border=0, fill=True, align='C')
        self.ln()
        # Data rows
        for ri, row in enumerate(rows):
            self.set_fill_color(*(BG_MID if ri % 2 == 0 else BG_DARK))
            self.set_text_color(*TEXT_LIGHT)
            self.set_font('Helvetica', '', 8)
            self.set_x(18)
            for cell, w in zip(row, col_widths):
                self.cell(w, row_height, str(cell), border=0, fill=True, align='C')
            self.ln()
        self.ln(3)

    #  Utility: risk badge 
    def risk_badge(self, level, x, y):
        color = RISK_COLORS.get(level, ROSE)
        self.set_fill_color(*color)
        self.set_text_color(*BG_DARK)
        self.set_font('Helvetica', 'B', 7)
        self.set_xy(x, y)
        self.cell(22, 5.5, level.upper(), align='C', fill=True)

    #  Utility: insert chart 
    def insert_chart(self, path, w=174, caption=''):
        self.set_x(18)
        self.image(path, x=18, w=w)
        self._temp_files.append(path)
        if caption:
            self.set_x(18)
            self.set_font('Helvetica', 'I', 7)
            self.set_text_color(*TEXT_MUTED)
            self.cell(0, 5, caption, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(3)

    #  Utility: rose divider 
    def rose_divider(self):
        self.ln(2)
        self.set_draw_color(*ROSE_DARK)
        self.set_line_width(0.25)
        self.set_x(18)
        cx = 105
        y  = self.get_y() + 2
        self.line(18, y, cx - 10, y)
        self.line(cx + 10, y, 192, y)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(*ROSE)
        self.set_xy(cx - 5, y - 3.5)
        self.cell(10, 7, '', align='C')
        self.ln(6)

    #  Cleanup temp files 
    def cleanup(self):
        for f in self._temp_files:
            try: os.unlink(f)
            except: pass


#  Main generator function 
def generate_report(df: pd.DataFrame) -> str:
    pdf = CyberRiskReport()

    #  Computed stats 
    total       = len(df)
    critical    = len(df[df['Risk_Level'] == 'Critical'])
    high        = len(df[df['Risk_Level'] == 'High'])
    medium      = len(df[df['Risk_Level'] == 'Medium'])
    low         = len(df[df['Risk_Level'] == 'Low'])
    avg_risk    = df['Risk_Score'].mean()
    max_risk    = df['Risk_Score'].max()
    attack_pct  = round((total - low) / total * 100, 1)
    gen_time    = datetime.now().strftime('%d %B %Y, %H:%M')

    #  Generate charts 
    chart_risk  = _chart_risk_distribution(df)
    chart_pie   = _chart_traffic_pie(df)
    chart_hist  = _chart_risk_score_hist(df)

    # 
    # COVER PAGE
    # 
    pdf.add_page()
    # Full dark background
    pdf.set_fill_color(*BG_DARK)
    pdf.rect(0, 0, 210, 297, 'F')

    # Top rose bar
    pdf.set_fill_color(*ROSE_DARK)
    pdf.rect(0, 0, 210, 3, 'F')

    # Rose accent strip left
    pdf.set_fill_color(*ROSE)
    pdf.rect(0, 0, 6, 297, 'F')

    # Logo / icon area
    pdf.set_xy(30, 45)
    pdf.set_font('Helvetica', 'B', 36)
    pdf.set_text_color(*ROSE)
    pdf.cell(0, 20, '', align='L')

    # Title
    pdf.set_xy(30, 68)
    pdf.set_font('Helvetica', 'B', 26)
    pdf.set_text_color(*ROSE_LIGHT)
    pdf.cell(0, 12, 'CYBERRISK INTELLIGENCE', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(30)
    pdf.set_font('Helvetica', 'B', 26)
    pdf.cell(0, 12, 'PLATFORM', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # Subtitle
    pdf.set_x(30)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(*TEXT_MUTED)
    pdf.cell(0, 8, 'Network Anomaly Detection  .  Risk Scoring  .  NIST CSF 2.0', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # Horizontal divider
    pdf.set_draw_color(*ROSE_DARK)
    pdf.set_line_width(0.5)
    pdf.line(30, 118, 185, 118)

    # Report type badge
    pdf.set_fill_color(*ROSE_DARK)
    pdf.set_xy(30, 124)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.set_text_color(*ROSE_LIGHT)
    pdf.cell(60, 8, '  AUTOMATED RISK REPORT', fill=True)

    # Meta table
    meta = [
        ('Report Generated', gen_time),
        ('Dataset',          'CICIDS 2017 (Friday - DDoS, PortScan, Bot, Benign)'),
        ('Total Flows',      f'{total:,}'),
        ('Framework',        'NIST Cybersecurity Framework (CSF) 2.0'),
        ('Models',           'Isolation Forest + XGBoost + SHAP'),
        ('Cloud Platform',   'Microsoft Azure (Blob Storage + ACI)'),
        ('Status',           'Confidential - Academic & Portfolio Use'),
    ]
    pdf.set_y(144)
    for label, value in meta:
        pdf.set_x(30)
        pdf.set_font('Helvetica', 'B', 8)
        pdf.set_text_color(*ROSE)
        pdf.cell(52, 7, label.upper(), fill=False)
        pdf.set_font('Helvetica', '', 8)
        pdf.set_text_color(*TEXT_LIGHT)
        pdf.cell(0, 7, value, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # Bottom rose bar
    pdf.set_fill_color(*ROSE_DARK)
    pdf.rect(0, 291, 210, 6, 'F')

    # 
    # PAGE 2 - EXECUTIVE SUMMARY
    # 
    pdf.add_page()
    pdf.set_fill_color(*BG_DARK)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.section_header('Executive Summary', 'Overall risk posture at a glance')

    # Risk posture statement
    posture = 'CRITICAL' if critical / total > 0.3 else 'ELEVATED' if (critical + high) / total > 0.2 else 'MODERATE'
    posture_color = RED if posture == 'CRITICAL' else ORANGE if posture == 'ELEVATED' else YELLOW
    pdf.set_x(18)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_text_color(*TEXT_MUTED)
    pdf.cell(40, 7, 'OVERALL RISK POSTURE:')
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(*posture_color)
    pdf.cell(0, 7, posture, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)

    # KPI row
    pdf.kpi_row([
        ('Total Flows',     f'{total:,}',        ROSE),
        ('Critical Risk',   f'{critical:,}',      RED),
        ('Avg Risk Score',  f'{avg_risk:.3f}',    YELLOW),
        ('Attack Traffic',  f'{attack_pct}%',     ORANGE),
    ])
    pdf.ln(2)

    pdf.body_text(
        f"This report presents the findings of the CyberRisk Intelligence Platform analysis "
        f"conducted on {total:,} network flow records extracted from the CICIDS 2017 dataset "
        f"(Friday captures). The platform deployed two complementary machine learning models: "
        f"an unsupervised Isolation Forest for anomaly detection, and a supervised XGBoost "
        f"classifier for risk scoring. All findings are mapped to the NIST Cybersecurity "
        f"Framework (CSF) 2.0 functions.",
        size=9
    )

    pdf.body_text(
        f"Of the {total:,} flows analysed, {critical:,} ({critical/total*100:.1f}%) were "
        f"classified as Critical risk, with a maximum observed risk score of {max_risk:.4f}. "
        f"The dominant attack types detected were DDoS and PortScan, consistent with the "
        f"Friday capture window of the CICIDS 2017 dataset.",
        size=9
    )

    pdf.rose_divider()

    # Key findings
    pdf.section_header('Key Findings')
    findings = [
        ('F-01', 'Critical', f'{critical:,} flows ({critical/total*100:.1f}%) classified as Critical risk - primarily DDoS and PortScan traffic.'),
        ('F-02', 'High',     f'{high:,} flows flagged as High risk, warranting analyst escalation per NIST CSF Respond function.'),
        ('F-03', 'Medium',   f'{medium:,} Medium-risk flows identified - recommend monitoring and further investigation.'),
        ('F-04', 'Low',      f'{low:,} flows assessed as Low risk - consistent with expected benign baseline traffic.'),
        ('F-05', 'Note',     'Fwd Packet Length Max and Init_Win_bytes_forward are the dominant SHAP features driving risk classification.'),
        ('F-06', 'Note',     'Near-zero variance in DDoS/PortScan packet features indicates synthetic dataset generation artifacts - see Limitations section.'),
    ]
    for fid, level, text in findings:
        color = RISK_COLORS.get(level, ROSE)
        pdf.set_x(18)
        pdf.set_font('Helvetica', 'B', 8)
        pdf.set_text_color(*color)
        pdf.cell(30, 6, f'[{fid}] {level}')
        pdf.set_font('Helvetica', '', 8)
        pdf.set_text_color(*TEXT_LIGHT)
        pdf.multi_cell(144, 6, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(0.5)

    # 
    # PAGE 3 - RISK DISTRIBUTION
    # 
    pdf.add_page()
    pdf.set_fill_color(*BG_DARK)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.section_header('Risk Distribution Analysis', 'Flow-level risk scoring results')

    # Risk level table
    pdf.simple_table(
        headers=['Risk Level', 'Flow Count', 'Percentage', 'NIST Action'],
        rows=[
            ['Low',      f'{low:,}',      f'{low/total*100:.1f}%',      'Monitor'],
            ['Medium',   f'{medium:,}',   f'{medium/total*100:.1f}%',   'Investigate'],
            ['High',     f'{high:,}',     f'{high/total*100:.1f}%',     'Respond'],
            ['Critical', f'{critical:,}', f'{critical/total*100:.1f}%', 'Contain & Recover'],
        ],
        col_widths=[38, 38, 38, 60]
    )

    pdf.insert_chart(chart_risk, w=160,
                     caption='Figure 1: Risk level distribution across all analysed network flows')

    pdf.rose_divider()

    pdf.insert_chart(chart_hist, w=170,
                     caption='Figure 2: Risk score distribution by traffic type - note bimodal distribution separating benign (low) and attack (critical) flows')

    # 
    # PAGE 4 - TRAFFIC ANALYSIS + MODEL PERFORMANCE
    # 
    pdf.add_page()
    pdf.set_fill_color(*BG_DARK)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.section_header('Traffic Type Analysis')
    pdf.insert_chart(chart_pie, w=120,
                     caption='Figure 3: Network flow distribution by traffic type')

    # Traffic breakdown table
    label_counts = df['Actual_Label'].value_counts()
    pdf.simple_table(
        headers=['Traffic Type', 'Flow Count', 'Percentage', 'Risk Profile'],
        rows=[[l, f'{c:,}', f'{c/total*100:.1f}%',
               'Benign Baseline' if l=='BENIGN' else 'High Volume Attack' if l in ['DDoS','PortScan'] else 'Low Volume / Persistent']
              for l, c in label_counts.items()],
        col_widths=[40, 36, 36, 62]
    )

    pdf.rose_divider()
    pdf.section_header('Model Performance Summary')

    pdf.body_text('Model 1 - Isolation Forest (Unsupervised Anomaly Detection)', size=9, color=ROSE_LIGHT)
    pdf.simple_table(
        headers=['Class', 'Precision', 'Recall', 'F1-Score', 'Support'],
        rows=[
            ['Benign', '0.73', '0.95', '0.82', '78,956'],
            ['Attack', '0.80', '0.37', '0.50', '44,131'],
        ],
        col_widths=[35, 34, 34, 34, 37]
    )
    pdf.body_text('Note: Isolation Forest is trained exclusively on benign traffic (unsupervised). '
                  'Lower attack recall is expected - its role is anomaly flagging, not precise classification.',
                  size=7.5, color=TEXT_MUTED, indent=2)

    pdf.ln(3)
    pdf.body_text('Model 2 - XGBoost Risk Scorer (Supervised Classification)', size=9, color=ROSE_LIGHT)
    pdf.simple_table(
        headers=['Class', 'Precision', 'Recall', 'F1-Score', 'Support'],
        rows=[
            ['BENIGN',   '1.00', '1.00', '1.00', '78,956'],
            ['Bot',      '0.82', '0.69', '0.75', '389'],
            ['DDoS',     '1.00', '1.00', '1.00', '25,603'],
            ['PortScan', '1.00', '0.99', '1.00', '18,139'],
        ],
        col_widths=[35, 34, 34, 34, 37]
    )

    # 
    # PAGE 5 - NIST CSF MAPPING
    # 
    pdf.add_page()
    pdf.set_fill_color(*BG_DARK)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.section_header('NIST CSF 2.0 Alignment Mapping',
                       'Platform components mapped to NIST Cybersecurity Framework functions')

    pdf.simple_table(
        headers=['CSF Function', 'Platform Component', 'Implementation'],
        rows=[
            ['Govern',  'SRS + config.yaml',          'Formal documentation, risk thresholds, scope definition'],
            ['Identify', 'EDA + Feature Engineering', 'Network asset characterisation from CICIDS 2017 flows'],
            ['Protect',  'Docker + Azure Security',   'Containerised isolation, env-var credential management'],
            ['Detect',   'Isolation Forest',           'Unsupervised anomaly detection on network flow baseline'],
            ['Respond',  'XGBoost + Dashboard',        'Risk-scored alerts with categorised response actions'],
            ['Recover',  'PDF Report + Azure Blob',    'Durable report + model storage for post-incident review'],
        ],
        col_widths=[28, 48, 98]
    )

    pdf.rose_divider()
    pdf.section_header('Known Limitations & Real-World Considerations')

    limitations = [
        ('L-01 - Synthetic Dataset',
         'CICIDS 2017 is a lab-generated dataset. Attack traffic was produced using tools such as LOIC '
         '(DDoS) and Nmap (PortScan), which generate highly uniform packet streams. DDoS and PortScan '
         'forward packet length features exhibit near-zero standard deviation (~ 0.005), making class '
         'separation trivially easy for the model. Real-world traffic would show far greater variance.'),
        ('L-02 - Perfect Scores',
         'The XGBoost model achieves near-perfect accuracy (AUC > 0.99) due to the synthetic nature '
         'of the dataset, not because the problem is inherently solved. In production, scores would '
         'be expected to degrade on unseen network environments.'),
        ('L-03 - No Real-Time Capture',
         'The current platform operates on pre-processed CSV data. It does not include live pcap '
         'capture, streaming inference, or active response integration.'),
        ('L-04 - Bot Class Imbalance',
         'Only 1,948 Bot samples exist in the dataset (0.3% of total), limiting the model\'s '
         'ability to learn Bot-specific patterns. F1 score for Bot class is 0.75.'),
    ]

    for title, text in limitations:
        pdf.set_x(18)
        pdf.set_font('Helvetica', 'B', 8.5)
        pdf.set_text_color(*ROSE)
        pdf.cell(0, 6, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.body_text(text, size=8.5, color=TEXT_LIGHT, indent=4)
        pdf.ln(1)

    pdf.rose_divider()
    pdf.section_header('Recommendations')
    recs = [
        'Validate models against real-world network pcap captures before any production deployment.',
        'Implement concept drift monitoring to detect performance degradation over time.',
        'Augment the Bot class with synthetic oversampling (SMOTE) or collect additional samples.',
        'Integrate with a live SIEM tool (e.g., Microsoft Sentinel) for real-time alerting.',
        'Conduct periodic model retraining as network traffic patterns evolve.',
    ]
    for i, rec in enumerate(recs, 1):
        pdf.set_x(22)
        pdf.set_font('Helvetica', 'B', 8.5)
        pdf.set_text_color(*ROSE)
        pdf.cell(8, 6, f'{i}.')
        pdf.set_font('Helvetica', '', 8.5)
        pdf.set_text_color(*TEXT_LIGHT)
        pdf.multi_cell(158, 6, rec, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(0.5)

    # 
    # PAGE 6 - METHODOLOGY & APPENDIX
    # 
    pdf.add_page()
    pdf.set_fill_color(*BG_DARK)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.section_header('Methodology', 'End-to-end pipeline description')

    steps = [
        ('1. Data Ingestion',      'Loaded CICIDS 2017 Friday CSV files (DDoS, PortScan, Morning) and concatenated into a unified dataframe of 703,245 rows x 79 columns.'),
        ('2. Data Cleaning',       'Removed 87,351 duplicate rows, replaced infinite values (Flow Bytes/s, Flow Packets/s) with NaN, dropped missing value rows. Final clean dataset: 615,433 rows.'),
        ('3. Feature Engineering', 'Selected top 20 features by absolute correlation with encoded label. Key features: PSH Flag Count, Fwd Packet Length Max, Init_Win_bytes_forward, Packet Length statistics.'),
        ('4. Train/Test Split',    '80/20 stratified split - Training: 492,346 rows, Test: 123,087 rows. Stratification preserves class balance across splits.'),
        ('5. Anomaly Detection',   'Isolation Forest trained exclusively on 315,821 benign flow records (unsupervised). Contamination=0.05, n_estimators=100.'),
        ('6. Risk Scoring',        'XGBoost Classifier (n_estimators=200, max_depth=6, lr=0.1) trained on all 4 classes. Output: probability vector; risk score = 1 - P(BENIGN).'),
        ('7. SHAP Explainability', 'TreeExplainer applied to XGBoost on 3,000 test samples. Global bar plot and per-class summary plots generated.'),
        ('8. Risk Categorisation', 'Risk scores mapped: <=0.30=Low, <=0.60=Medium, <=0.85=High, >0.85=Critical. Aligned to NIST CSF Respond/Recover thresholds.'),
    ]
    for title, text in steps:
        pdf.set_x(18)
        pdf.set_font('Helvetica', 'B', 8.5)
        pdf.set_text_color(*ROSE_LIGHT)
        pdf.cell(0, 6, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.body_text(text, size=8, color=TEXT_LIGHT, indent=4)
        pdf.ln(1)

    pdf.rose_divider()
    pdf.section_header('Technical Appendix')
    pdf.simple_table(
        headers=['Component', 'Technology', 'Version / Detail'],
        rows=[
            ['Language',         'Python',           '3.10+'],
            ['Anomaly Model',    'Isolation Forest',  'scikit-learn, n_estimators=100, contamination=0.05'],
            ['Risk Model',       'XGBoost',           'n_estimators=200, max_depth=6, lr=0.1'],
            ['Explainability',   'SHAP',              'TreeExplainer, 3,000 sample subset'],
            ['Dashboard',        'Streamlit',         'Multi-page, custom CSS theme'],
            ['Report',           'fpdf2',             'Auto-generated PDF'],
            ['Cloud Storage',    'Azure Blob',        'LRS Standard - models/ and reports/ containers'],
            ['Deployment',       'Docker + ACI',      'linux/amd64, port 8501'],
            ['Dataset',          'CICIDS 2017',       'University of New Brunswick - Friday captures'],
        ],
        col_widths=[38, 40, 96]
    )

    #  Final closing 
    pdf.ln(6)
    pdf.set_draw_color(*ROSE_DARK)
    pdf.set_line_width(0.4)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(4)
    pdf.set_x(18)
    pdf.set_font('Helvetica', 'I', 7.5)
    pdf.set_text_color(*TEXT_MUTED)
    pdf.cell(0, 5,
             f'CyberRisk Intelligence Platform  .  Report generated {gen_time}  .  '
             'For academic and portfolio use only  .  NIST CSF 2.0 Aligned',
             align='C')

    #  Save PDF 
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    reports_dir = os.path.join(base, 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    filename = f"CyberRisk_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    out_path = os.path.join(reports_dir, filename)
    pdf.output(out_path)
    pdf.cleanup()
    return out_path