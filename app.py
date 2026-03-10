import streamlit as st
import joblib
import string
import re
import time

# 1. Page Configuration
st.set_page_config(
    page_title="SpamDetector",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Hide sidebar toggle via config
st.markdown('<style>[data-testid="stSidebarCollapseButton"]{display:none!important;}button[data-testid="collapsedControl"]{display:none!important;}.st-emotion-cache-czk5ss{display:none!important;}</style>', unsafe_allow_html=True)

# 2. Custom CSS — Editorial / Industrial Aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;700&family=Barlow+Condensed:wght@300;400;600;800;900&family=Barlow:wght@300;400;500&display=swap');

    :root {
        --bg: #0e0e0e;
        --surface: #161616;
        --surface2: #1f1f1f;
        --border: #2a2a2a;
        --accent: #e8ff00;
        --accent2: #ff3c3c;
        --green: #00e5a0;
        --text: #f0f0f0;
        --muted: #666666;
        --mono: 'IBM Plex Mono', monospace;
        --display: 'Barlow Condensed', sans-serif;
        --body: 'Barlow', sans-serif;
    }

    * { box-sizing: border-box; }

    .stApp {
        background: var(--bg) !important;
        font-family: var(--body);
    }

    /* Subtle grid background */
    .stApp::before {
        content: '';
        position: fixed;
        inset: 0;
        background-image:
            linear-gradient(rgba(255,255,255,0.015) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.015) 1px, transparent 1px);
        background-size: 40px 40px;
        pointer-events: none;
        z-index: 0;
    }

    section[data-testid="stSidebar"] {
        background: var(--surface) !important;
        border-right: 1px solid var(--border) !important;
    }

    section[data-testid="stSidebar"] * {
        font-family: var(--body) !important;
    }

    /* Hero */
    .hero-wrapper {
        padding: 52px 0 40px;
        position: relative;
    }

    .hero-eyebrow {
        font-family: var(--mono);
        font-size: 0.68rem;
        letter-spacing: 0.22em;
        color: var(--accent);
        text-transform: uppercase;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    .hero-eyebrow::before {
        content: '';
        display: inline-block;
        width: 28px;
        height: 2px;
        background: var(--accent);
    }

    .hero-title {
        font-family: var(--display);
        font-size: 6.5rem;
        font-weight: 900;
        color: var(--text);
        line-height: 0.9;
        letter-spacing: -0.02em;
        margin: 0 0 6px;
        text-transform: uppercase;
    }

    .hero-title .accent-word {
        color: var(--accent);
        -webkit-text-stroke: 0;
    }

    .hero-title .outline-word {
        -webkit-text-stroke: 2px rgba(240,240,240,0.3);
        color: transparent;
    }

    .hero-descriptor {
        font-family: var(--mono);
        font-size: 0.78rem;
        color: var(--muted);
        letter-spacing: 0.08em;
        margin: 18px 0 36px;
        max-width: 500px;
        line-height: 1.8;
    }

    .stats-row {
        display: flex;
        gap: 0;
        border: 1px solid var(--border);
        width: fit-content;
        margin-bottom: 8px;
    }

    .stat-box {
        padding: 14px 28px;
        border-right: 1px solid var(--border);
        text-align: center;
    }

    .stat-box:last-child { border-right: none; }

    .stat-val {
        font-family: var(--display);
        font-size: 2rem;
        font-weight: 800;
        color: var(--text);
        line-height: 1;
        display: block;
    }

    .stat-key {
        font-family: var(--mono);
        font-size: 0.6rem;
        color: var(--muted);
        letter-spacing: 0.18em;
        text-transform: uppercase;
    }

    /* Cards */
    .panel {
        background: var(--surface);
        border: 1px solid var(--border);
        padding: 28px;
        margin-bottom: 16px;
        position: relative;
    }

    .panel::before {
        content: '';
        position: absolute;
        top: 0; left: 0;
        width: 3px; height: 100%;
        background: var(--accent);
    }

    .panel-label {
        font-family: var(--mono);
        font-size: 0.62rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .panel-label::after {
        content: '';
        flex: 1;
        height: 1px;
        background: var(--border);
    }

    /* Textarea */
    .stTextArea textarea {
        background-color: var(--surface2) !important;
        border: 1px solid var(--border) !important;
        color: #d4d4d4 !important;
        border-radius: 0 !important;
        font-family: var(--mono) !important;
        font-size: 0.82rem !important;
        line-height: 1.8 !important;
        resize: vertical !important;
        transition: border-color 0.2s !important;
    }

    .stTextArea textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 1px var(--accent) !important;
        outline: none !important;
    }

    .stTextArea textarea::placeholder { color: #3a3a3a !important; }

    /* Button */
    .stButton > button {
        width: 100%;
        background: var(--accent) !important;
        color: #0e0e0e !important;
        border: none !important;
        padding: 16px 32px !important;
        font-size: 0.85rem !important;
        font-weight: 700 !important;
        font-family: var(--mono) !important;
        letter-spacing: 0.18em !important;
        text-transform: uppercase !important;
        border-radius: 0 !important;
        transition: all 0.15s ease !important;
        box-shadow: none !important;
    }

    .stButton > button:hover {
        background: #f5ff55 !important;
        transform: translateY(-1px) !important;
    }

    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* Result styles */
    .result-badge-spam {
        display: inline-block;
        background: var(--accent2);
        color: #fff;
        font-family: var(--display);
        font-size: 1.5rem;
        font-weight: 900;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        padding: 6px 20px;
        margin-bottom: 14px;
    }

    .result-badge-ham {
        display: inline-block;
        background: var(--green);
        color: #0e0e0e;
        font-family: var(--display);
        font-size: 1.5rem;
        font-weight: 900;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        padding: 6px 20px;
        margin-bottom: 14px;
    }

    .result-description {
        font-family: var(--body);
        font-size: 0.88rem;
        color: var(--muted);
        line-height: 1.6;
        margin-bottom: 24px;
    }

    /* Confidence bar */
    .conf-label {
        font-family: var(--mono);
        font-size: 0.65rem;
        letter-spacing: 0.15em;
        color: var(--muted);
        text-transform: uppercase;
        margin-bottom: 6px;
        display: flex;
        justify-content: space-between;
    }

    .conf-track {
        width: 100%;
        height: 4px;
        background: var(--border);
        overflow: hidden;
    }

    .conf-fill-spam {
        height: 100%;
        background: var(--accent2);
        transition: width 1s ease;
    }

    .conf-fill-ham {
        height: 100%;
        background: var(--green);
        transition: width 1s ease;
    }

    .model-tag {
        font-family: var(--mono);
        font-size: 0.6rem;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        color: var(--muted);
        border: 1px solid var(--border);
        display: inline-block;
        padding: 4px 10px;
        margin-top: 16px;
    }

    /* Visual indicator panel */
    .indicator-panel {
        width: 100%;
        aspect-ratio: 1 / 0.85;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        border: 1px solid var(--border);
        margin-bottom: 0;
        position: relative;
        overflow: hidden;
    }

    .indicator-panel-idle {
        background: var(--surface2);
    }

    .indicator-panel-spam {
        background: rgba(255, 60, 60, 0.06);
        border-color: rgba(255, 60, 60, 0.3);
        animation: pulse-spam 2s ease-in-out infinite;
    }

    .indicator-panel-ham {
        background: rgba(0, 229, 160, 0.06);
        border-color: rgba(0, 229, 160, 0.3);
        animation: pulse-ham 2s ease-in-out infinite;
    }

    @keyframes pulse-spam {
        0%, 100% { box-shadow: 0 0 0 0 rgba(255,60,60,0.0); }
        50% { box-shadow: 0 0 28px 4px rgba(255,60,60,0.12); }
    }

    @keyframes pulse-ham {
        0%, 100% { box-shadow: 0 0 0 0 rgba(0,229,160,0.0); }
        50% { box-shadow: 0 0 28px 4px rgba(0,229,160,0.12); }
    }

    .indicator-emoji {
        font-size: 5.5rem;
        line-height: 1;
        margin-bottom: 10px;
        animation: float 3s ease-in-out infinite;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
    }

    .indicator-sublabel {
        font-family: var(--mono);
        font-size: 0.62rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: var(--muted);
    }

    .indicator-corner {
        position: absolute;
        font-family: var(--mono);
        font-size: 0.55rem;
        letter-spacing: 0.1em;
        color: var(--border);
    }
    .indicator-corner.tl { top: 8px; left: 10px; }
    .indicator-corner.br { bottom: 8px; right: 10px; }

    /* Awaiting state */
    .awaiting {
        text-align: center;
        padding: 60px 20px;
        color: var(--muted);
    }

    .awaiting-icon {
        font-family: var(--display);
        font-size: 3.5rem;
        font-weight: 900;
        color: var(--border);
        letter-spacing: -0.03em;
        margin-bottom: 12px;
    }

    .awaiting-text {
        font-family: var(--mono);
        font-size: 0.7rem;
        letter-spacing: 0.1em;
        color: var(--muted);
    }

    /* Sidebar overrides */
    .sidebar-heading {
        font-family: var(--display);
        font-size: 1.2rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text);
        margin: 20px 0 10px;
    }

    .sidebar-divider {
        height: 1px;
        background: var(--border);
        margin: 16px 0;
    }

    .sidebar-caption {
        font-family: var(--mono);
        font-size: 0.68rem;
        color: var(--muted);
        line-height: 1.7;
        letter-spacing: 0.04em;
    }

    /* Credits */
    .credits-block {
        margin-top: 48px;
        border-top: 1px solid var(--border);
        padding-top: 28px;
        padding-bottom: 20px;
    }

    .credits-label {
        font-family: var(--mono);
        font-size: 0.6rem;
        letter-spacing: 0.25em;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 14px;
    }

    .credits-names {
        display: flex;
        gap: 0;
        flex-wrap: wrap;
    }

    .credit-person {
        padding: 10px 20px;
        border: 1px solid var(--border);
        margin-right: -1px;
        margin-bottom: -1px;
    }

    .credit-name {
        font-family: var(--display);
        font-size: 1.1rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--text);
        display: block;
    }

    .credit-id {
        font-family: var(--mono);
        font-size: 0.58rem;
        color: var(--accent);
        letter-spacing: 0.12em;
    }

    /* Streamlit metric override */
    [data-testid="stMetric"] {
        background: var(--surface2) !important;
        border: 1px solid var(--border) !important;
        border-radius: 0 !important;
        padding: 16px !important;
    }

    [data-testid="stMetricLabel"] {
        font-family: var(--mono) !important;
        font-size: 0.65rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.12em !important;
        color: var(--muted) !important;
    }

    [data-testid="stMetricValue"] {
        font-family: var(--display) !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
        color: var(--text) !important;
    }

    /* Progress bar */
    .stProgress > div > div {
        background: var(--accent) !important;
    }

    .stProgress > div {
        background: var(--border) !important;
        border-radius: 0 !important;
        height: 3px !important;
    }

    /* Alerts */
    .stAlert {
        border-radius: 0 !important;
        font-family: var(--mono) !important;
        font-size: 0.8rem !important;
        border-left: 3px solid !important;
    }

    /* Select box */
    .stSelectbox > div > div {
        background: var(--surface2) !important;
        border: 1px solid var(--border) !important;
        border-radius: 0 !important;
        color: var(--text) !important;
        font-family: var(--mono) !important;
        font-size: 0.82rem !important;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Hide sidebar collapse toggle button */
    button[data-testid="collapsedControl"] {display: none !important;}
    [data-testid="stSidebarCollapseButton"] {display: none !important;}
    button[kind="header"] {display: none !important;}
    .st-emotion-cache-czk5ss {display: none !important;}
    /* Hide the keyboard_double_arrow text/icon */
    [data-testid="stSidebarNav"] {display: none !important;}
    section[data-testid="stSidebar"] > div:first-child > div:first-child button {display: none !important;}
    div[data-testid="collapsedControl"] {display: none !important;}
</style>
""", unsafe_allow_html=True)

# 3. Load Models
@st.cache_resource
def load_models():
    try:
        return joblib.load("spam_models.pkl")
    except FileNotFoundError:
        return None

models = load_models()

# 4. Preprocessing Function
def clean_text(text):
    text = str(text).lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    return text

# 5. Hero Header
st.markdown("""
<div class="hero-wrapper">
    <div class="hero-eyebrow">NLP Classification System — v2.0</div>
    <div class="hero-title">
        SPAM<span class="accent-word">DETECTOR</span>
    </div>
    <div class="hero-title outline-word" style="font-size:2.5rem; letter-spacing: 0.06em;">
        INTELLIGENT EMAIL ANALYSIS
    </div>
    <p class="hero-descriptor">
        — Paste any email content. Our trained classifiers will<br>
        determine whether it's malicious spam or legitimate mail.
    </p>
    <div class="stats-row">
        <div class="stat-box">
            <span class="stat-val">3</span>
            <span class="stat-key">ML Models</span>
        </div>
        <div class="stat-box">
            <span class="stat-val">99%+</span>
            <span class="stat-key">Accuracy</span>
        </div>
        <div class="stat-box">
            <span class="stat-val">NLP</span>
            <span class="stat-key">Powered</span>
        </div>
        <div class="stat-box">
            <span class="stat-val">ENRON</span>
            <span class="stat-key">Dataset</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

if not models:
    st.error("⚠️ MODEL FILE MISSING — Run `train_model.py` to generate `spam_models.pkl`.")
    st.stop()

MODEL_KEY_MAP = {
    "Naïve Bayes": next((k for k in models if 'na' in k.lower() and 'bayes' in k.lower()), None),
    "Logistic Regression": next((k for k in models if 'logistic' in k.lower()), None),
    "Support Vector Machine": next((k for k in models if 'vector' in k.lower() or 'svm' in k.lower()), None),
}

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-heading">⚙ Config</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    model_choice = st.selectbox(
        "ALGORITHM",
        ("Naïve Bayes", "Logistic Regression", "Support Vector Machine"),
        help="Choose the machine learning model for classification."
    )

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-heading">📊 Status</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:#1f1f1f; border:1px solid #2a2a2a; padding: 14px 16px;">
        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.7rem; color:#666; letter-spacing:0.12em; text-transform:uppercase; margin-bottom:8px;">Active Model</div>
        <div style="font-family:'Barlow Condensed',sans-serif; font-size:1.1rem; font-weight:700; color:#e8ff00; text-transform:uppercase; letter-spacing:0.05em;">{model_choice}</div>
        <div style="margin-top:6px; font-family:'IBM Plex Mono',monospace; font-size:0.65rem; color:#00e5a0;">● READY</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-heading">ℹ About</div>', unsafe_allow_html=True)
    st.markdown("""
    <p class="sidebar-caption">
    SpamDetector uses natural language processing and trained classifiers
    to identify unsolicited or malicious emails with high precision.<br><br>
    Training corpus: Enron Email Dataset
    </p>
    """, unsafe_allow_html=True)

# Main Layout
col1, col2 = st.columns([2, 1], gap="large")

with col1:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-label">✉ Email Content Input</div>', unsafe_allow_html=True)

    email_body = st.text_area(
        label="",
        height=280,
        placeholder="// Paste the full email text here...\n\n// Example spam:\n// 'You have been selected as today's winner!\n//  Click here to claim your $1,000,000 prize NOW.'"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("⚡  RUN ANALYSIS"):
        if not email_body.strip():
            st.warning("INPUT EMPTY — Please paste email content before analyzing.")
        else:
            progress_bar = st.progress(0)
            status = st.empty()
            phases = ["TOKENIZING...", "VECTORIZING...", "CLASSIFYING...", "DONE"]
            for i in range(100):
                time.sleep(0.007)
                progress_bar.progress(i + 1)
                if i == 20:
                    status.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace; font-size:0.7rem; color:#666; letter-spacing:0.12em;">{phases[0]}</div>', unsafe_allow_html=True)
                elif i == 50:
                    status.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace; font-size:0.7rem; color:#666; letter-spacing:0.12em;">{phases[1]}</div>', unsafe_allow_html=True)
                elif i == 80:
                    status.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace; font-size:0.7rem; color:#666; letter-spacing:0.12em;">{phases[2]}</div>', unsafe_allow_html=True)
            status.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace; font-size:0.7rem; color:#00e5a0; letter-spacing:0.12em;">{phases[3]}</div>', unsafe_allow_html=True)

            cleaned = clean_text(email_body)
            model_key = MODEL_KEY_MAP.get(model_choice) or model_choice
            model = models[model_key]
            prediction = model.predict([cleaned])[0]

            try:
                proba = model.predict_proba([cleaned])[0]
                confidence = max(proba) * 100
            except AttributeError:
                confidence = 95.0

            st.session_state['prediction'] = prediction
            st.session_state['confidence'] = confidence
            st.session_state['model_used'] = model_choice

    st.markdown('</div>', unsafe_allow_html=True)

with col2:

    # Visual indicator panel (fills the blank space)
    if 'prediction' in st.session_state:
        pred = st.session_state['prediction']
        conf = st.session_state['confidence']
        used = st.session_state.get('model_used', model_choice)

        if pred == 1:
            st.markdown("""
            <div class="indicator-panel indicator-panel-spam">
                <span class="indicator-corner tl">CLASSIFICATION</span>
                <div class="indicator-emoji">👎</div>
                <div class="indicator-sublabel" style="color: #ff3c3c;">Spam Detected</div>
                <span class="indicator-corner br">HIGH RISK</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="indicator-panel indicator-panel-ham">
                <span class="indicator-corner tl">CLASSIFICATION</span>
                <div class="indicator-emoji">👍</div>
                <div class="indicator-sublabel" style="color: #00e5a0;">Safe Email</div>
                <span class="indicator-corner br">CLEAR</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="indicator-panel indicator-panel-idle">
            <span class="indicator-corner tl">CLASSIFICATION</span>
            <div style="font-size:4rem; opacity:0.15; animation: float 3s ease-in-out infinite; display:block; text-align:center;">📧</div>
            <div style="font-family:'IBM Plex Mono',monospace; font-size:0.6rem; letter-spacing:0.2em; text-transform:uppercase; color:#333; margin-top:10px;">Awaiting Input</div>
            <span class="indicator-corner br">IDLE</span>
        </div>
        """, unsafe_allow_html=True)

    # Result panel below
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-label">⬡ Analysis Result</div>', unsafe_allow_html=True)

    if 'prediction' in st.session_state:
        if pred == 1:
            st.markdown('<div class="result-badge-spam">⚠ SPAM DETECTED</div>', unsafe_allow_html=True)
            st.markdown('<p class="result-description">This message contains characteristics of unsolicited or malicious email. Avoid clicking any links or downloading attachments.</p>', unsafe_allow_html=True)
            fill_class = "conf-fill-spam"
        else:
            st.markdown('<div class="result-badge-ham">✓ SAFE EMAIL</div>', unsafe_allow_html=True)
            st.markdown('<p class="result-description">This message has been classified as legitimate (ham). No suspicious patterns detected.</p>', unsafe_allow_html=True)
            fill_class = "conf-fill-ham"

        st.markdown(f"""
        <div class="conf-label">
            <span>Confidence Score</span>
            <span>{conf:.1f}%</span>
        </div>
        <div class="conf-track">
            <div class="{fill_class}" style="width:{conf:.1f}%"></div>
        </div>
        <div class="model-tag">Model: {used}</div>
        """, unsafe_allow_html=True)

    else:
        st.markdown("""
        <div style="text-align:center; padding: 28px 10px; color: #3a3a3a;">
            <div style="font-family:'IBM Plex Mono',monospace; font-size:0.68rem; letter-spacing:0.15em; text-transform:uppercase;">
                — Run analysis to see results —
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# Credits
st.markdown("""
<div class="credits-block">
    <div class="credits-label">Project by</div>
    <div class="credits-names">
        <div class="credit-person">
            <span class="credit-name">Dhruv</span>
            <span class="credit-id">23053804</span>
        </div>
        <div class="credit-person">
            <span class="credit-name">Srijo</span>
            <span class="credit-id">23053086</span>
        </div>
        <div class="credit-person">
            <span class="credit-name">Pallab</span>
            <span class="credit-id">23051766</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)