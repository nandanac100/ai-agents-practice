import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
import os
import re

# ----------------------------
# PAGE CONFIG
# ----------------------------

st.set_page_config(
    page_title="Blood Work Analyzer",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="collapsed"
)

load_dotenv()

# ----------------------------
# GEMINI
# ----------------------------

try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        temperature=0.2
    )
except:
    llm = None

# ----------------------------
# CUSTOM CSS
# ----------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

/* ── GLOBAL RESET ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, .stApp {
    background: #0b0f1a !important;
    font-family: 'DM Sans', sans-serif;
}

/* hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding: 2rem 3rem 4rem !important;
    max-width: 1280px !important;
}

/* ── HERO HEADER ── */
.hero {
    display: flex;
    align-items: center;
    gap: 1.5rem;
    margin-bottom: 0.5rem;
}
.hero-icon {
    width: 56px; height: 56px;
    background: linear-gradient(135deg, #e8243c 0%, #a3112a 100%);
    border-radius: 16px;
    display: flex; align-items: center; justify-content: center;
    font-size: 28px;
    flex-shrink: 0;
    box-shadow: 0 0 24px rgba(232,36,60,0.35);
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 600;
    color: #f0f2f5;
    letter-spacing: -0.5px;
    line-height: 1.1;
    margin: 0;
}
.hero-sub {
    font-size: 0.95rem;
    color: #6b7a99;
    margin: 4px 0 0 0;
    font-weight: 400;
    letter-spacing: 0.01em;
}

/* ── DIVIDER ── */
.styled-hr {
    border: none;
    border-top: 1px solid #1e2740;
    margin: 1.5rem 0 2rem 0;
}

/* ── SECTION LABELS ── */
.section-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #e8243c;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #1e2740;
}

/* ── INPUT PANEL ── */
.input-panel {
    background: #111827;
    border: 1px solid #1e2740;
    border-radius: 16px;
    padding: 1.5rem;
}

div[data-testid="stTextArea"] textarea {
    background: #0d1320 !important;
    color: #d8dde8 !important;
    border: 1px solid #2a3550 !important;
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 13px !important;
    line-height: 1.7 !important;
    padding: 14px 16px !important;
    resize: vertical !important;
}
div[data-testid="stTextArea"] textarea:focus {
    border-color: #e8243c !important;
    box-shadow: 0 0 0 3px rgba(232,36,60,0.15) !important;
    outline: none !important;
}
div[data-testid="stTextArea"] textarea::placeholder { color: #3a4a6b !important; }

/* ── ANALYZE BUTTON ── */
.stButton > button {
    background: linear-gradient(135deg, #e8243c 0%, #a3112a 100%) !important;
    color: #fff !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    border: none !important;
    border-radius: 10px !important;
    height: 48px !important;
    width: 100% !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 20px rgba(232,36,60,0.3) !important;
    margin-top: 0.75rem !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 28px rgba(232,36,60,0.45) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── METRIC CARDS ── */
div[data-testid="metric-container"] {
    background: #111827 !important;
    border: 1px solid #1e2740 !important;
    border-radius: 14px !important;
    padding: 1.1rem 1.4rem !important;
}
div[data-testid="metric-container"] [data-testid="stMetricLabel"] {
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    color: #6b7a99 !important;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 2.2rem !important;
    font-weight: 600 !important;
    font-family: 'DM Mono', monospace !important;
    color: #f0f2f5 !important;
}

/* ── RESULT CARDS ── */
.result-card {
    background: #111827;
    border: 1px solid #1e2740;
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    color: #c8d0e0;
    font-size: 0.92rem;
    line-height: 1.8;
    min-height: 260px;
}
.result-card-title {
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #e8243c;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.result-card-title span.icon {
    font-size: 1rem;
}

/* Bullets inside result cards */
.result-card ul {
    margin: 0;
    padding-left: 1.2em;
}
.result-card li { margin-bottom: 0.5rem; }
.result-card strong { color: #f0f2f5; font-weight: 500; }

/* ── EXPANDER ── */
div[data-testid="stExpander"] {
    background: #111827 !important;
    border: 1px solid #1e2740 !important;
    border-radius: 14px !important;
    overflow: hidden !important;
}
div[data-testid="stExpander"] summary {
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    color: #8a9bbf !important;
    padding: 1rem 1.25rem !important;
    letter-spacing: 0.02em !important;
}
div[data-testid="stExpander"] summary:hover { color: #c8d0e0 !important; }

/* ── CODE BLOCK ── */
.stCodeBlock {
    background: #0d1320 !important;
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 12.5px !important;
}

/* ── SPINNER ── */
.stSpinner > div { border-top-color: #e8243c !important; }

/* ── WARNING / INFO ── */
div[data-testid="stAlert"] {
    background: #13192a !important;
    border: 1px solid #2a3550 !important;
    border-left: 3px solid #e8a824 !important;
    border-radius: 10px !important;
    color: #c8d0e0 !important;
    font-size: 0.88rem !important;
}

/* ── BADGE STRIP ── */
.badge-strip {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 1.5rem;
}
.badge {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 20px;
    border: 1px solid;
}
.badge-high   { color: #f87171; border-color: #4a1414; background: #1f0d0d; }
.badge-normal { color: #4ade80; border-color: #0f3a1e; background: #091a10; }
.badge-low    { color: #fbbf24; border-color: #3d2c05; background: #1a1305; }

/* ── SIDEBAR INFO ── */
.tip-box {
    background: #111827;
    border: 1px solid #1e2740;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    font-size: 0.82rem;
    color: #6b7a99;
    line-height: 1.7;
    margin-bottom: 1rem;
}
.tip-box b { color: #c8d0e0; font-weight: 500; }

/* ── STATUS DOT ── */
.status-dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-right: 6px;
    vertical-align: middle;
}
.dot-high   { background: #e8243c; box-shadow: 0 0 6px rgba(232,36,60,0.6); }
.dot-normal { background: #22c55e; box-shadow: 0 0 6px rgba(34,197,94,0.5); }
.dot-low    { background: #f59e0b; box-shadow: 0 0 6px rgba(245,158,11,0.5); }

</style>
""", unsafe_allow_html=True)

# ----------------------------
# HERO HEADER
# ----------------------------

st.markdown("""
<div class="hero">
    <div class="hero-icon">🩸</div>
    <div>
        <p class="hero-title">Blood Work Analyzer</p>
        <p class="hero-sub">AI-powered blood report analysis &amp; personalised Indian diet guidance</p>
    </div>
</div>
<div class="styled-hr"></div>
""", unsafe_allow_html=True)

# ----------------------------
# LAYOUT  —  Input | Guide
# ----------------------------

col_input, col_guide = st.columns([3, 1], gap="large")

with col_guide:
    st.markdown("""
    <div class="tip-box">
        <b>How to use</b><br><br>
        1. Copy your lab report text<br>
        2. Paste into the input panel<br>
        3. Click <b>Analyse</b><br>
        4. Review your AI summary &amp; diet plan
    </div>
    <div class="tip-box">
        <b>Supported markers</b><br><br>
        CBC · Lipid profile · Blood glucose · HbA1c · Liver enzymes · Kidney function · Thyroid · Vitamins &amp; minerals
    </div>
    <div class="tip-box" style="border-left: 3px solid #e8243c;">
        <b style="color:#e8243c;">⚠ Disclaimer</b><br><br>
        This tool is for educational purposes only. Always consult a qualified physician for medical advice.
    </div>
    """, unsafe_allow_html=True)

with col_input:
    st.markdown('<div class="section-label">Blood Report Input</div>', unsafe_allow_html=True)

    st.markdown('<div class="input-panel">', unsafe_allow_html=True)

    blood_report = st.text_area(
        label="",
        height=380,
        placeholder="""Paste your full blood report here...

Example format:

Hemoglobin: 15.1 g/dL
Total Cholesterol: 238 mg/dL
LDL: 162 mg/dL
HDL: 36 mg/dL
Triglycerides: 188 mg/dL
Glucose: 92 mg/dL
HbA1c: 5.3%
ALT: 28 U/L
AST: 25 U/L
Vitamin D: 20 ng/mL
...""",
        label_visibility="collapsed"
    )

    analyze = st.button("🔬  Analyse Blood Report")

    st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------
# STATE PLACEHOLDERS
# ----------------------------

high_count = low_count = normal_count = 0
extracted_values = ""
ai_response = ""

# ----------------------------
# ANALYSIS
# ----------------------------

if analyze:
    if blood_report.strip() == "":
        st.warning("Please paste a blood report before analysing.")
        st.stop()

    if llm is None:
        st.error("Gemini API initialisation failed. Check your API key.")
        st.stop()

    try:
        with st.spinner("AI is reading your blood report…"):

            extraction_prompt = f"""
You are an expert pathology assistant.

Carefully read the blood report below.

Extract EVERY laboratory parameter.

For each parameter provide:

Test Name : Value | Status : HIGH/LOW/NORMAL | Reference : Range

Rules:

1. Compare against the reference ranges.
2. Determine whether HIGH LOW or NORMAL.
3. Never skip any parameter.
4. Keep units.
5. Output only extracted values.

Blood Report:

{blood_report}
"""
            extracted_values = llm.invoke(extraction_prompt).text

            high_count   = len(re.findall(r"\bHIGH\b",   extracted_values))
            low_count    = len(re.findall(r"\bLOW\b",    extracted_values))
            normal_count = len(re.findall(r"\bNORMAL\b", extracted_values))

            diet_prompt = f"""
You are an experienced physician and Indian clinical nutritionist.

Based on the blood analysis below,

FIRST:

Write a health summary.

Rules:

• Maximum 5 bullet points.
• Maximum 100 words.
• Very simple patient-friendly language.
• Mention only significant abnormalities.

SECOND:

Write an Indian diet recommendation.

Include ONLY these headings:

Foods to Avoid

Foods to Eat More

Rules:

• Maximum 6 bullets each.
• Practical Indian foods.
• Mention foods specifically helpful for abnormal values.
• No medicines. No exercise plan. No additional headings.

Blood Analysis:

{extracted_values}
"""
            ai_response = llm.invoke(diet_prompt).text

    except Exception as e:
        st.error(f"Analysis failed: {e}")
        st.stop()

# ----------------------------
# METRICS
# ----------------------------

st.markdown('<div class="styled-hr"></div>', unsafe_allow_html=True)
st.markdown('<div class="section-label">Results Overview</div>', unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)

with m1:
    total = high_count + low_count + normal_count
    st.metric("📋 Total Markers", total)

with m2:
    st.metric("🔴 High", high_count)

with m3:
    st.metric("🟢 Normal", normal_count)

with m4:
    st.metric("🟡 Low", low_count)

# ----------------------------
# BADGE STRIP (only after analysis)
# ----------------------------

if ai_response:
    badges = []
    if high_count:   badges.append(f'<span class="badge badge-high">⬆ {high_count} elevated</span>')
    if normal_count: badges.append(f'<span class="badge badge-normal">✔ {normal_count} normal</span>')
    if low_count:    badges.append(f'<span class="badge badge-low">⬇ {low_count} low</span>')
    if badges:
        st.markdown(f'<div class="badge-strip">{"".join(badges)}</div>', unsafe_allow_html=True)

# ----------------------------
# SPLIT AI RESPONSE
# ----------------------------

summary = ""
diet    = ""
lines   = ai_response.split("\n")
mode    = "summary"

for line in lines:
    if "Foods to Avoid" in line or "Foods to Eat More" in line:
        mode = "diet"
    if mode == "summary":
        summary += line + "\n"
    else:
        diet += line + "\n"

# ----------------------------
# OUTPUT CARDS
# ----------------------------

st.markdown('<div class="styled-hr"></div>', unsafe_allow_html=True)

left_res, right_res = st.columns(2, gap="large")

with left_res:
    st.markdown('<div class="section-label">Health Summary</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="result-card">
        <div class="result-card-title">
            <span class="icon">🩺</span> AI Analysis
        </div>
        {summary.replace(chr(10), "<br>") if summary.strip() else
         '<span style="color:#3a4a6b; font-style:italic;">Your health summary will appear here after analysis.</span>'}
    </div>
    """, unsafe_allow_html=True)

with right_res:
    st.markdown('<div class="section-label">Diet Recommendation</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="result-card">
        <div class="result-card-title">
            <span class="icon">🥗</span> Indian Diet Plan
        </div>
        {diet.replace(chr(10), "<br>") if diet.strip() else
         '<span style="color:#3a4a6b; font-style:italic;">Your personalised diet plan will appear here after analysis.</span>'}
    </div>
    """, unsafe_allow_html=True)

# ----------------------------
# DETAILED REPORT
# ----------------------------

st.write("")
with st.expander("🔬  View detailed parameter breakdown"):
    if extracted_values.strip():
        st.code(extracted_values, language="text")
    else:
        st.markdown('<span style="color:#3a4a6b; font-size:0.88rem;">Run an analysis to see the full breakdown.</span>', unsafe_allow_html=True)