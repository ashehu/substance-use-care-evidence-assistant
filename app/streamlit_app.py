import html
import json
import re
from collections import defaultdict
from pathlib import Path

import pandas as pd
import streamlit as st

try:
    from app.runtime_config import load_runtime_config
except ModuleNotFoundError:
    from runtime_config import load_runtime_config


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

SETTING_OPTIONS = [
    "Primary care",
    "Hospital",
    "Emergency department",
    "Behavioral health or psychiatry",
    "General outpatient care",
]

FEATURED_SCENARIO_IDS = ["SCN_01", "SCN_02", "SCN_03", "SCN_05"]
SECTION_ORDER = ["summary", "action", "language", "harm_reduction", "escalation"]
SECTION_QUOTAS = {
    "summary": 2,
    "action": 4,
    "language": 2,
    "harm_reduction": 3,
    "escalation": 2,
}

APP_STYLES = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&family=Source+Sans+3:wght@400;500;600;700&display=swap');

    :root {
        --paper: #f5eee4;
        --surface: #fffdf9;
        --surface-soft: #f7faf8;
        --surface-tint: #eef5f5;
        --ink: #192833;
        --muted: #52616c;
        --line: #d9d1c5;
        --blue-deep: #16364a;
        --blue-mid: #22526c;
        --teal: #14796f;
        --teal-deep: #0f615a;
        --teal-soft: #dff4ef;
        --amber: #985506;
        --amber-soft: #fff2de;
        --rose: #b42318;
        --rose-soft: #fde8e5;
        --font-display: "Manrope", "Avenir Next", "Segoe UI", sans-serif;
        --font-body: "Source Sans 3", "Helvetica Neue", sans-serif;
        --shadow-soft: 0 18px 36px rgba(24, 36, 45, 0.07);
        --shadow-card: 0 10px 26px rgba(24, 36, 45, 0.055);
    }

    .stApp {
        background:
            radial-gradient(circle at top left, rgba(20, 121, 111, 0.1), transparent 22%),
            radial-gradient(circle at top right, rgba(22, 54, 74, 0.08), transparent 20%),
            linear-gradient(180deg, #fbf8f3 0%, var(--paper) 100%);
        color: var(--ink);
        font-family: var(--font-body);
        font-size: 1.03rem;
        line-height: 1.55;
    }

    header[data-testid="stHeader"],
    div[data-testid="stToolbar"],
    div[data-testid="stDecoration"],
    div[data-testid="stStatusWidget"],
    #MainMenu,
    footer,
    [data-testid="stStatusBar"] {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 0.55rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, #16232c 0%, #22323e 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.06);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 0.8rem;
    }

    [data-testid="stSidebar"] .stSelectbox label {
        line-height: 1.45;
    }

    [data-testid="stSidebar"] .stSelectbox > label {
        color: #e5f1f5 !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.01em;
    }

    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #f6fbfd !important;
        font-family: var(--font-display) !important;
        letter-spacing: -0.02em;
    }

    [data-testid="stSidebar"] h2 {
        font-size: 1.08rem !important;
        margin-top: 0.15rem;
        margin-bottom: 0.55rem;
    }

    .sidebar-section-title {
        color: #f6fbfd;
        font-family: var(--font-display);
        font-size: 1.34rem;
        line-height: 1.08;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0.12rem 0 0.55rem 0;
    }

    .sidebar-body-copy {
        color: rgba(237, 245, 248, 0.9) !important;
        font-size: 1.01rem;
        line-height: 1.5;
        margin: 0 0 1rem 0;
    }

    [data-testid="stSidebar"] p.sidebar-body-copy,
    [data-testid="stSidebar"] .sidebar-body-copy,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p.sidebar-body-copy {
        color: rgba(237, 245, 248, 0.9) !important;
    }

    .sidebar-field-label {
        color: #dcecf1;
        font-family: var(--font-display);
        font-size: 0.98rem;
        line-height: 1.2;
        font-weight: 800;
        margin: 0 0 0.42rem 0;
        letter-spacing: -0.01em;
    }

    .sidebar-divider {
        height: 1px;
        background: rgba(255, 255, 255, 0.12);
        margin: 1rem 0 0.95rem 0;
    }

    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
        background: rgba(255, 253, 250, 0.98) !important;
        border: 1px solid rgba(23, 53, 74, 0.16) !important;
        color: #17354a !important;
        border-radius: 16px !important;
        min-height: 3.15rem;
        box-shadow: 0 8px 18px rgba(24, 36, 45, 0.08);
    }

    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] span,
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] div,
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] input {
        color: #17354a !important;
        -webkit-text-fill-color: #17354a !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] .stSelectbox svg {
        fill: #17354a !important;
    }

    .hero-shell {
        background:
            linear-gradient(135deg, rgba(255, 253, 250, 0.98), rgba(241, 248, 247, 0.95));
        border: 1px solid rgba(24, 36, 45, 0.08);
        border-radius: 28px;
        padding: 1.35rem 1.5rem 1.08rem 1.5rem;
        box-shadow: var(--shadow-soft);
        margin-bottom: 1rem;
    }

    .eyebrow {
        font-family: var(--font-display);
        font-size: 0.78rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--teal);
        font-weight: 800;
        margin-bottom: 0.42rem;
    }

    .hero-title {
        font-family: var(--font-display);
        font-size: 2.28rem;
        line-height: 1.03;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin: 0;
        color: var(--ink);
    }

    .hero-subtitle {
        color: var(--muted);
        max-width: 62rem;
        font-size: 1.02rem;
        margin: 0.72rem 0 0 0;
        line-height: 1.6;
    }

    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin-top: 0.95rem;
    }

    .chip {
        background: rgba(15, 118, 110, 0.1);
        border: 1px solid rgba(15, 118, 110, 0.18);
        border-radius: 999px;
        color: var(--teal-deep);
        font-size: 0.79rem;
        padding: 0.36rem 0.72rem;
        font-weight: 700;
    }

    .summary-banner {
        background: linear-gradient(135deg, rgba(20, 121, 111, 0.12), rgba(223, 244, 239, 0.9));
        border: 1px solid rgba(15, 118, 110, 0.18);
        border-radius: 22px;
        padding: 0.95rem 1.02rem;
        margin: 0.68rem 0 0.92rem 0;
        box-shadow: 0 10px 22px rgba(20, 121, 111, 0.08);
    }

    .summary-banner h3 {
        font-family: var(--font-display);
        margin: 0;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.11em;
        color: var(--teal);
        font-weight: 800;
    }

    .summary-banner p {
        margin: 0.45rem 0 0 0;
        font-size: 1.02rem;
        color: var(--ink);
        line-height: 1.56;
        font-weight: 700;
    }

    .microcopy {
        color: #4c5b66;
        font-size: 0.88rem;
        margin-top: 0.42rem;
        line-height: 1.45;
    }

    .source-card {
        background: rgba(255, 253, 250, 0.92);
        border: 1px solid rgba(24, 36, 45, 0.08);
        border-radius: 20px;
        padding: 1rem 1rem 0.9rem 1rem;
        margin-bottom: 0.9rem;
        box-shadow: var(--shadow-card);
    }

    .meta-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin-top: 0.92rem;
    }

    .meta-chip {
        background: rgba(23, 53, 74, 0.06);
        border: 1px solid rgba(23, 53, 74, 0.1);
        color: var(--blue-deep);
        border-radius: 999px;
        padding: 0.34rem 0.68rem;
        font-size: 0.8rem;
        font-weight: 650;
        line-height: 1.2;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 253, 250, 0.9);
        border: 1px solid rgba(24, 36, 45, 0.08) !important;
        border-radius: 20px !important;
        box-shadow: var(--shadow-card);
    }

    div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p,
    div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] li,
    div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] strong {
        color: var(--ink) !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] p {
        color: var(--muted) !important;
    }

    .callout {
        border-radius: 18px;
        padding: 0.88rem 0.95rem;
        margin: 0.65rem 0 0.95rem 0;
        border: 1px solid transparent;
        box-shadow: var(--shadow-card);
    }

    .callout-title {
        margin: 0 0 0.22rem 0;
        font-family: var(--font-display);
        font-size: 0.79rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        font-weight: 800;
    }

    .callout-body {
        margin: 0;
        font-size: 0.95rem;
        line-height: 1.58;
        font-weight: 600;
    }

    .callout-success {
        background: linear-gradient(135deg, #e0f3e5 0%, #d4edda 100%);
        border-color: rgba(21, 128, 61, 0.18);
        color: #113b25;
    }

    .callout-success .callout-title {
        color: #166534;
    }

    .callout-info {
        background: linear-gradient(135deg, #e7f2fb 0%, #d8ecfa 100%);
        border-color: rgba(23, 53, 74, 0.14);
        color: #163246;
    }

    .callout-info .callout-title {
        color: #1f4a63;
    }

    .callout-warning {
        background: linear-gradient(135deg, #fff2dd 0%, #fde9c6 100%);
        border-color: rgba(154, 83, 0, 0.2);
        color: #5f3300;
    }

    .callout-warning .callout-title {
        color: #9a5300;
    }

    .callout-danger {
        background: linear-gradient(135deg, #fdebe8 0%, #f9ddd8 100%);
        border-color: rgba(180, 35, 24, 0.16);
        color: #6d1b14;
    }

    .callout-danger .callout-title {
        color: #b42318;
    }

    .support-note {
        margin-top: 0.7rem;
        padding: 0.52rem 0.76rem;
        border-radius: 14px;
        background: rgba(15, 118, 110, 0.06);
        border: 1px solid rgba(15, 118, 110, 0.12);
        color: #1d4f47;
        font-size: 0.81rem;
        line-height: 1.4;
        font-weight: 600;
    }

    .source-meta {
        color: var(--muted);
        font-size: 0.86rem;
        margin-bottom: 0.35rem;
    }

    .chunk-pill {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 750;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        border-radius: 999px;
        padding: 0.24rem 0.56rem;
        margin: 0.12rem 0 0.35rem 0;
        background: rgba(23, 53, 74, 0.1);
        color: var(--blue-deep);
        border: 1px solid rgba(23, 53, 74, 0.12);
    }

    .quiet-divider {
        height: 1px;
        background: rgba(24, 36, 45, 0.08);
        margin: 1rem 0;
    }

    .stTextArea label,
    .stSelectbox label,
    .stMarkdown p,
    .stMarkdown li,
    .stMarkdown strong,
    .stMarkdown h1,
    .stMarkdown h2,
    .stMarkdown h3,
    .stMarkdown h4 {
        color: var(--ink);
        font-family: var(--font-body);
    }

    [data-testid="stMarkdownContainer"] h2 {
        font-size: 1.62rem !important;
        line-height: 1.14;
        margin-bottom: 0.7rem;
    }

    [data-testid="stMarkdownContainer"] h3 {
        font-size: 1.28rem !important;
        line-height: 1.18;
        margin-bottom: 0.65rem;
    }

    [data-testid="stMarkdownContainer"] h4 {
        font-size: 1rem !important;
        line-height: 1.2;
        margin-bottom: 0.45rem;
    }

    [data-testid="stCaptionContainer"] p,
    .stCaption {
        color: #65737d !important;
        font-size: 0.86rem !important;
        line-height: 1.45;
    }

    h1, h2, h3, h4, h5, h6,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4 {
        font-family: var(--font-display) !important;
        letter-spacing: -0.02em;
    }

    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] > div {
        background: rgba(255, 253, 250, 0.96) !important;
        color: var(--ink) !important;
        border: 1px solid rgba(24, 36, 45, 0.16) !important;
        border-radius: 16px !important;
        font-family: var(--font-body) !important;
    }

    .stTextArea label p,
    .stSelectbox label p {
        font-size: 0.96rem !important;
        font-weight: 700 !important;
        color: var(--ink) !important;
    }

    .stTextArea textarea::placeholder {
        color: #798792 !important;
    }

    .stTextArea textarea {
        font-size: 1.02rem !important;
        line-height: 1.55 !important;
        padding: 0.95rem 1rem !important;
    }

    .stTextArea textarea:focus,
    .stSelectbox div[data-baseweb="select"] > div:focus-within {
        border-color: rgba(15, 118, 110, 0.45) !important;
        box-shadow: 0 0 0 0.2rem rgba(15, 118, 110, 0.08) !important;
    }

    div.stButton > button {
        width: 100%;
        min-height: 2.9rem;
        border-radius: 14px !important;
        font-family: var(--font-display) !important;
        font-weight: 750 !important;
        font-size: 0.96rem !important;
        letter-spacing: -0.01em;
        transition: transform 120ms ease, box-shadow 120ms ease, background 120ms ease, border-color 120ms ease;
    }

    div.stButton > button,
    div.stButton > button *,
    div.stButton > button p,
    div.stButton > button span,
    div.stButton > button div {
        -webkit-text-fill-color: currentColor !important;
    }

    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"] {
        min-height: 3.12rem;
        border: 1px solid rgba(15, 118, 110, 0.22) !important;
        background: linear-gradient(180deg, #17354a 0%, #112b3a 100%) !important;
        color: #f8fbfc !important;
        box-shadow: 0 12px 20px rgba(17, 43, 58, 0.18);
    }

    div.stButton > button[kind="primary"] *,
    div.stButton > button[data-testid="stBaseButton-primary"] *,
    div.stButton > button[kind="primary"] p,
    div.stButton > button[data-testid="stBaseButton-primary"] p,
    div.stButton > button[kind="primary"] span,
    div.stButton > button[data-testid="stBaseButton-primary"] span,
    div.stButton > button[kind="primary"] div,
    div.stButton > button[data-testid="stBaseButton-primary"] div {
        color: #f8fbfc !important;
        -webkit-text-fill-color: #f8fbfc !important;
    }

    div.stButton > button[kind="secondary"],
    div.stButton > button[data-testid="stBaseButton-secondary"] {
        border: 1px solid rgba(23, 53, 74, 0.16) !important;
        background: linear-gradient(180deg, #f7fbfc 0%, #e9f1f5 100%) !important;
        color: #17354a !important;
        box-shadow: 0 8px 18px rgba(24, 36, 45, 0.08);
    }

    div.stButton > button[kind="secondary"] *,
    div.stButton > button[data-testid="stBaseButton-secondary"] *,
    div.stButton > button[kind="secondary"] p,
    div.stButton > button[data-testid="stBaseButton-secondary"] p,
    div.stButton > button[kind="secondary"] span,
    div.stButton > button[data-testid="stBaseButton-secondary"] span,
    div.stButton > button[kind="secondary"] div,
    div.stButton > button[data-testid="stBaseButton-secondary"] div {
        color: #17354a !important;
        -webkit-text-fill-color: #17354a !important;
    }

    div.stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="stBaseButton-primary"]:hover {
        transform: translateY(-1px);
        background: linear-gradient(180deg, #204963 0%, #17384c 100%) !important;
        border-color: rgba(20, 184, 166, 0.48) !important;
        box-shadow: 0 14px 24px rgba(17, 43, 58, 0.22);
    }

    div.stButton > button[kind="secondary"]:hover,
    div.stButton > button[data-testid="stBaseButton-secondary"]:hover {
        transform: translateY(-1px);
        background: linear-gradient(180deg, #eef5f8 0%, #e0ebf1 100%) !important;
        border-color: rgba(23, 53, 74, 0.24) !important;
        box-shadow: 0 10px 20px rgba(24, 36, 45, 0.1);
    }

    div.stButton > button:focus,
    div.stButton > button:focus-visible {
        outline: none !important;
        box-shadow: 0 0 0 0.22rem rgba(20, 184, 166, 0.18), 0 12px 20px rgba(17, 43, 58, 0.18) !important;
    }

    div.stButton > button:disabled {
        background: #52606b !important;
        border-color: #52606b !important;
        opacity: 1 !important;
    }

    [data-testid="stCaptionContainer"] p {
        color: #65737d !important;
    }

    [data-testid="stExpander"] details {
        background: rgba(255, 253, 250, 0.9);
        border: 1px solid rgba(24, 36, 45, 0.08);
        border-radius: 18px;
    }

    [data-testid="stExpander"] summary {
        color: var(--ink) !important;
        font-family: var(--font-display) !important;
        font-size: 0.93rem;
        font-weight: 700;
    }

    a {
        color: var(--blue-mid) !important;
        font-weight: 700;
        text-decoration-thickness: 0.08em;
        text-underline-offset: 0.18em;
    }

    a:hover {
        color: var(--teal-deep) !important;
    }

    [data-testid="stDataFrame"] {
        background: rgba(255, 253, 250, 0.92);
        border: 1px solid rgba(24, 36, 45, 0.08);
        border-radius: 18px;
        overflow: hidden;
    }

    @media (max-width: 900px) {
        .block-container {
            padding-top: 0.45rem;
            padding-bottom: 2rem;
        }

        .hero-shell {
            padding: 1.15rem 1.05rem 0.95rem 1.05rem;
            border-radius: 22px;
        }

        .hero-title {
            font-size: 1.82rem;
            line-height: 1.04;
        }

        .hero-subtitle {
            font-size: 0.97rem;
        }

        .summary-banner {
            border-radius: 18px;
            padding: 0.88rem 0.92rem;
        }

        .summary-banner p {
            font-size: 0.98rem;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px !important;
        }

        div.stButton > button[kind="primary"],
        div.stButton > button[data-testid="stBaseButton-primary"] {
            min-height: 2.95rem;
        }

        .meta-chip {
            font-size: 0.77rem;
        }
    }
</style>
"""


INTENT_RULES = {
    "Possible OUD or starting treatment": [
        "fentanyl",
        "opioid use disorder",
        "oud",
        "buprenorphine",
        "methadone",
        "naltrexone",
        "suboxone",
        "start treatment",
        "wants help",
        "help today",
    ],
    "Post-overdose response and next steps": [
        "overdose",
        "naloxone",
        "post overdose",
        "post-overdose",
        "revived",
        "unresponsive",
        "after overdose",
    ],
    "Harm reduction when the patient is not ready for abstinence": [
        "not ready",
        "abstinence",
        "harm reduction",
        "reduce risk",
        "safer use",
        "keep engaged",
        "stay safer",
    ],
    "Possible xylazine exposure or wounds": [
        "xylazine",
        "tranq",
        "wound",
        "skin lesion",
        "ulcer",
        "rescue breaths",
    ],
    "Stimulant use with psychiatric or medical complications": [
        "stimulant",
        "methamphetamine",
        "meth",
        "cocaine",
        "psychosis",
        "paranoia",
        "agitation",
    ],
    "Possible OUD in the setting of prescribed opioids": [
        "pain",
        "long-term opioid",
        "prescribed opioids",
        "chronic opioid",
        "opioid therapy",
    ],
    "Co-occurring mental health and substance use": [
        "co-occurring",
        "dual diagnosis",
        "depression",
        "trauma",
        "anxiety",
        "mental health",
        "psychiatric",
    ],
    "Non-stigmatizing language and documentation": [
        "language",
        "stigma",
        "documentation",
        "charting",
        "words matter",
        "clean urine",
        "dirty urine",
        "how do i talk",
        "how should i say",
        "judgmental",
        "nonjudgmental",
        "non-stigmatizing",
        "stigmatizing",
        "phrasing",
        "what should i say",
    ],
}

INTENT_HINTS = {
    "Possible OUD or starting treatment": ["oud", "buprenorphine", "methadone", "naltrexone", "moud"],
    "Post-overdose response and next steps": ["overdose", "naloxone"],
    "Harm reduction when the patient is not ready for abstinence": ["harm reduction", "syringe", "engagement"],
    "Possible xylazine exposure or wounds": ["xylazine", "wound"],
    "Stimulant use with psychiatric or medical complications": ["stimulant", "psychiatric"],
    "Possible OUD in the setting of prescribed opioids": ["oud", "opioid", "communication"],
    "Co-occurring mental health and substance use": ["co-occurring", "mental health", "integrated care"],
    "Non-stigmatizing language and documentation": ["language", "stigma", "documentation"],
    "General substance use care question": [],
}


@st.cache_resource
def initialize_runtime():
    runtime = load_runtime_config()
    database = runtime.database
    if database.configured:
        db_name = database.resolved_database_name or "unknown"
        if database.expected_database and db_name != database.expected_database:
            print(
                "WARNING: Database config loaded, but the resolved database name "
                f"'{db_name}' does not match expected '{database.expected_database}'."
            )
        else:
            print(
                "INFO: Database config loaded from environment"
                f" for database '{db_name}'."
            )
    else:
        print(
            "INFO: Database config not fully set. Continuing in bundled-corpus mode."
        )
    return runtime

INTENT_SOURCE_DEFAULTS = {
    "Possible OUD or starting treatment": [
        "CDC_OUD_TREATING_2024",
        "SAMHSA_TIP63_2021",
        "SAMHSA_BUPE_PRIMARY_CARE_2021",
        "CDC_NALOXONE_TOOLKIT_2024",
    ],
    "Post-overdose response and next steps": [
        "SAMHSA_OVERDOSE_TOOLKIT_2025",
        "CDC_NALOXONE_TOOLKIT_2024",
        "CDC_OUD_TREATING_2024",
    ],
    "Harm reduction when the patient is not ready for abstinence": [
        "SAMHSA_HARM_REDUCTION_FRAMEWORK_2024",
        "CDC_SSP_2024",
        "SAMHSA_OVERDOSE_TOOLKIT_2025",
    ],
    "Possible xylazine exposure or wounds": [
        "CDC_XYLAZINE_OVERVIEW_2024",
        "CDC_XYLAZINE_FACT_SHEET_2024",
        "SAMHSA_HARM_REDUCTION_FRAMEWORK_2024",
    ],
    "Stimulant use with psychiatric or medical complications": [
        "ASAM_AAAP_STUD_2024",
        "SAMHSA_TIP42_2020",
        "SAMHSA_COD_ISSUE_BRIEF_2024",
    ],
    "Possible OUD in the setting of prescribed opioids": [
        "CDC_OUD_TREATING_2024",
        "CDC_ADDICTION_TOOLKIT_2024",
        "NIDA_WORDS_MATTER_2021",
    ],
    "Co-occurring mental health and substance use": [
        "SAMHSA_TIP42_2020",
        "SAMHSA_COD_ISSUE_BRIEF_2024",
        "CDC_ADDICTION_TOOLKIT_2024",
    ],
    "Non-stigmatizing language and documentation": [
        "NIDA_WORDS_MATTER_2021",
        "CDC_ADDICTION_TOOLKIT_2024",
    ],
    "General substance use care question": [
        "CDC_ADDICTION_TOOLKIT_2024",
        "SAMHSA_HARM_REDUCTION_FRAMEWORK_2024",
        "NIDA_WORDS_MATTER_2021",
    ],
}

INTENT_CHUNK_BOOSTS = {
    "Possible OUD or starting treatment": {"action": 4, "summary": 2, "harm_reduction": 2, "language": 1, "escalation": 2},
    "Post-overdose response and next steps": {"action": 4, "harm_reduction": 3, "escalation": 3, "summary": 2, "language": 1},
    "Harm reduction when the patient is not ready for abstinence": {"harm_reduction": 4, "language": 2, "action": 3, "summary": 2, "escalation": 1},
    "Possible xylazine exposure or wounds": {"action": 4, "escalation": 3, "harm_reduction": 3, "summary": 2, "language": 1},
    "Stimulant use with psychiatric or medical complications": {"action": 4, "escalation": 3, "summary": 2, "language": 2, "harm_reduction": 2},
    "Possible OUD in the setting of prescribed opioids": {"language": 3, "action": 3, "summary": 2, "harm_reduction": 1, "escalation": 1},
    "Co-occurring mental health and substance use": {"action": 4, "summary": 2, "language": 2, "escalation": 2, "harm_reduction": 1},
    "Non-stigmatizing language and documentation": {"language": 5, "summary": 2, "action": 1},
    "General substance use care question": {"summary": 2, "action": 2, "harm_reduction": 1, "language": 1, "escalation": 1},
}

CHUNK_LABELS = {
    "summary": "Clinical summary",
    "action": "What to do now",
    "language": "Suggested language",
    "harm_reduction": "Harm reduction and safety",
    "escalation": "Escalate now if",
}

INTENT_SECTION_ORDER = {
    "Possible OUD or starting treatment": ["summary", "action", "language", "harm_reduction", "escalation"],
    "Post-overdose response and next steps": ["summary", "action", "harm_reduction", "escalation", "language"],
    "Harm reduction when the patient is not ready for abstinence": ["summary", "harm_reduction", "action", "language", "escalation"],
    "Possible xylazine exposure or wounds": ["summary", "action", "harm_reduction", "escalation", "language"],
    "Stimulant use with psychiatric or medical complications": ["summary", "action", "language", "escalation", "harm_reduction"],
    "Possible OUD in the setting of prescribed opioids": ["summary", "language", "action", "harm_reduction", "escalation"],
    "Co-occurring mental health and substance use": ["summary", "action", "language", "escalation", "harm_reduction"],
    "Non-stigmatizing language and documentation": ["summary", "language", "action", "harm_reduction", "escalation"],
    "General substance use care question": SECTION_ORDER,
}


@st.cache_data
def load_corpus() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "initial_corpus_manifest.csv")


@st.cache_data
def load_scenarios() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "clinical_scenarios.csv").sort_values("scenario_id")


@st.cache_data
def load_chunks() -> list[dict]:
    with open(DATA_DIR / "evidence_chunks.json", "r", encoding="utf-8") as handle:
        return json.load(handle)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s-]", " ", str(text).lower())).strip()


def unique_preserve_order(items: list[str], limit: int | None = None) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []

    for item in items:
        cleaned = item.strip()
        key = cleaned.lower()
        if cleaned and key not in seen:
            seen.add(key)
            output.append(cleaned)
        if limit is not None and len(output) >= limit:
            break

    return output


def join_readable(items: list[str]) -> str:
    unique_items = unique_preserve_order(items)
    if not unique_items:
        return ""
    if len(unique_items) == 1:
        return unique_items[0]
    if len(unique_items) == 2:
        return f"{unique_items[0]} and {unique_items[1]}"
    return f"{', '.join(unique_items[:-1])}, and {unique_items[-1]}"


def render_callout(kind: str, title: str, body: str) -> None:
    safe_title = html.escape(title)
    safe_body = html.escape(body).replace("\n", "<br>")
    st.markdown(
        f"""
        <div class="callout callout-{kind}">
            <p class="callout-title">{safe_title}</p>
            <p class="callout-body">{safe_body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def first_sentence(text: str) -> str:
    match = re.split(r"(?<=[.!?])\s+", text.strip(), maxsplit=1)
    return match[0] if match and match[0] else text.strip()


def detect_intent(question: str) -> str:
    lowered = normalize(question)
    best_label = "General substance use care question"
    best_score = 0

    for label, phrases in INTENT_RULES.items():
        score = sum(1 for phrase in phrases if phrase in lowered)
        if score > best_score:
            best_label = label
            best_score = score

    return best_label


def score_chunk(question: str, setting: str, intent_label: str, chunk: dict) -> tuple[int, bool]:
    lowered_question = normalize(question)
    lowered_setting = normalize(setting)
    score = 0
    direct_match = False

    for keyword in chunk["question_keywords"]:
        if normalize(keyword) in lowered_question:
            score += 4
            direct_match = True

    for topic in chunk["topics"]:
        topic_words = [word for word in normalize(topic).split() if len(word) > 3]
        if any(word in lowered_question for word in topic_words):
            score += 2
            direct_match = True

    intent_hints = INTENT_HINTS.get(intent_label, [])
    lowered_topics = " ".join(normalize(topic) for topic in chunk["topics"])
    if any(normalize(hint) in lowered_topics for hint in intent_hints):
        score += 3

    score += INTENT_CHUNK_BOOSTS.get(intent_label, {}).get(chunk["chunk_type"], 0)

    if any(normalize(item) in lowered_setting for item in chunk["settings"]):
        score += 2

    if "all settings" in [normalize(item) for item in chunk["settings"]]:
        score += 1

    return score, direct_match


def pick_diverse_chunks(ranked_chunks: list[tuple[int, dict]], top_n: int, section_order: list[str]) -> list[dict]:
    selected: list[dict] = []
    selected_ids: set[str] = set()
    source_counts: dict[str, int] = defaultdict(int)
    type_counts: dict[str, int] = defaultdict(int)

    for chunk_type in section_order:
        quota = SECTION_QUOTAS.get(chunk_type, 2)
        for score, chunk in ranked_chunks:
            if chunk["chunk_type"] != chunk_type:
                continue
            if chunk["chunk_id"] in selected_ids:
                continue
            if type_counts[chunk_type] >= quota:
                break
            if source_counts[chunk["source_id"]] >= 5:
                continue

            selected.append({**chunk, "score": score})
            selected_ids.add(chunk["chunk_id"])
            source_counts[chunk["source_id"]] += 1
            type_counts[chunk_type] += 1

            if len(selected) >= top_n:
                return selected

    for score, chunk in ranked_chunks:
        if len(selected) >= top_n:
            break
        if chunk["chunk_id"] in selected_ids:
            continue
        if source_counts[chunk["source_id"]] >= 5:
            continue

        selected.append({**chunk, "score": score})
        selected_ids.add(chunk["chunk_id"])
        source_counts[chunk["source_id"]] += 1

    return selected


def fallback_chunks(intent_label: str, chunks: list[dict], top_n: int) -> list[dict]:
    chunks_by_source: dict[str, list[dict]] = defaultdict(list)
    for chunk in chunks:
        chunks_by_source[chunk["source_id"]].append(chunk)

    preferred_sources = INTENT_SOURCE_DEFAULTS.get(intent_label, INTENT_SOURCE_DEFAULTS["General substance use care question"])
    fallback: list[dict] = []
    fallback_ids: set[str] = set()

    for source_id in preferred_sources:
        source_chunks = chunks_by_source.get(source_id, [])
        ordered = sorted(
            source_chunks,
            key=lambda item: SECTION_ORDER.index(item["chunk_type"]) if item["chunk_type"] in SECTION_ORDER else 99,
        )
        for chunk in ordered:
            if chunk["chunk_type"] not in {"summary", "action", "language", "harm_reduction", "escalation"}:
                continue
            if chunk["chunk_id"] in fallback_ids:
                continue
            fallback.append({**chunk, "score": 0})
            fallback_ids.add(chunk["chunk_id"])
            break
        if len(fallback) >= top_n:
            break

    return fallback


def select_chunks(question: str, setting: str, chunks: list[dict], top_n: int = 10) -> list[dict]:
    intent_label = detect_intent(question)
    ranked: list[tuple[int, dict]] = []

    for chunk in chunks:
        score, direct_match = score_chunk(question, setting, intent_label, chunk)
        if score >= 4 and (direct_match or score >= 8):
            ranked.append((score, chunk))

    ranked.sort(key=lambda item: item[0], reverse=True)
    selected = pick_diverse_chunks(
        ranked,
        top_n=top_n,
        section_order=INTENT_SECTION_ORDER.get(intent_label, SECTION_ORDER),
    )

    if len(selected) < 4:
        existing_ids = {chunk["chunk_id"] for chunk in selected}
        for chunk in fallback_chunks(intent_label, chunks, top_n=top_n):
            if chunk["chunk_id"] not in existing_ids:
                selected.append(chunk)
                existing_ids.add(chunk["chunk_id"])
            if len(selected) >= top_n:
                break

    return selected


def build_bottom_line(actions: list[str], harm_reduction: list[str], summaries: list[str]) -> str:
    core_points = unique_preserve_order(actions + harm_reduction, 2)
    if core_points:
        return " ".join(first_sentence(point) for point in core_points)
    if summaries:
        return " ".join(first_sentence(point) for point in summaries[:2])
    return "Use the supporting evidence to guide a careful, patient-centered next step."


def build_talk_track(language_points: list[str]) -> str:
    lead = language_points[0] if language_points else (
        "Use person-first, nonjudgmental language and align the conversation with the patient's goals and safety needs."
    )
    if not lead.endswith("."):
        lead = f"{lead}."
    return lead


def choose_talk_track(language_chunks: list[dict], intent_label: str) -> str:
    if not language_chunks:
        return build_talk_track([])

    hints = INTENT_HINTS.get(intent_label, [])

    def chunk_priority(chunk: dict) -> tuple[int, int]:
        lowered_topics = " ".join(normalize(topic) for topic in chunk["topics"])
        hint_score = sum(1 for hint in hints if normalize(hint) in lowered_topics)
        return (hint_score, chunk.get("score", 0))

    best_chunk = sorted(language_chunks, key=chunk_priority, reverse=True)[0]
    return build_talk_track([best_chunk["content"]])


def build_guidance(question: str, setting: str, selected_chunks: list[dict], corpus: pd.DataFrame) -> dict:
    chunks_by_type: dict[str, list[dict]] = defaultdict(list)
    chunks_by_source: dict[str, list[dict]] = defaultdict(list)

    for chunk in selected_chunks:
        chunks_by_type[chunk["chunk_type"]].append(chunk)
        chunks_by_source[chunk["source_id"]].append(chunk)

    summary_texts = unique_preserve_order([chunk["content"] for chunk in chunks_by_type["summary"]], 2)
    action_texts = unique_preserve_order([chunk["content"] for chunk in chunks_by_type["action"]], 4)
    language_texts = unique_preserve_order([chunk["content"] for chunk in chunks_by_type["language"]], 3)
    harm_texts = unique_preserve_order([chunk["content"] for chunk in chunks_by_type["harm_reduction"]], 3)
    escalation_texts = unique_preserve_order([chunk["content"] for chunk in chunks_by_type["escalation"]], 3)
    scope_notes = unique_preserve_order([chunk["scope_note"] for chunk in selected_chunks], 2)
    topics = unique_preserve_order([topic for chunk in selected_chunks for topic in chunk["topics"]], 4)
    source_ids = unique_preserve_order([chunk["source_id"] for chunk in selected_chunks])

    corpus_by_id = corpus.set_index("source_id")
    source_rows = corpus_by_id.loc[source_ids].reset_index()

    return {
        "title": detect_intent(question),
        "question": question,
        "setting": setting,
        "summary": " ".join(summary_texts),
        "actions": action_texts,
        "language": language_texts,
        "talk_track": choose_talk_track(chunks_by_type["language"], detect_intent(question)),
        "harm_reduction": harm_texts,
        "escalation": escalation_texts,
        "coverage_note": " ".join(scope_notes),
        "bottom_line": build_bottom_line(action_texts, harm_texts, summary_texts),
        "matched_topics": topics,
        "source_count": len(source_ids),
        "chunk_count": len(selected_chunks),
        "source_rows": source_rows,
        "chunks_by_source": chunks_by_source,
    }


def render_summary_banner(guidance: dict) -> None:
    st.markdown(
        f"""
        <div class="summary-banner">
            <h3>Bottom line</h3>
            <p>{guidance["bottom_line"]}</p>
            <div class="microcopy">
                Use this as fast point-of-care orientation, then review the source-grounded details below.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_meta_strip(guidance: dict) -> None:
    st.markdown(
        f"""
        <div class="meta-strip">
            <span class="meta-chip">Best match: {html.escape(guidance["title"])}</span>
            <span class="meta-chip">Evidence chunks: {guidance["chunk_count"]}</span>
            <span class="meta-chip">Sources: {guidance["source_count"]}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_support_note(guidance: dict) -> None:
    st.markdown(
        f"""
        <div class="support-note">
            Built from {guidance["chunk_count"]} matched evidence chunks across {guidance["source_count"]} official source(s).
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_list(items: list[str]) -> None:
    if not items:
        st.write("No additional guidance found in the current curated scope.")
        return
    for item in items:
        st.markdown(f"- {item}")


def render_guidance(guidance: dict) -> None:
    st.subheader("Clinical guidance")
    render_summary_banner(guidance)

    left_col, right_col = st.columns([1.7, 1.05])

    with left_col:
        with st.container(border=True):
            st.markdown("#### What to do now")
            render_list(guidance["actions"])

        with st.container(border=True):
            st.markdown("#### Suggested language")
            render_callout("info", "How You Might Say It", guidance["talk_track"])
            render_list(guidance["language"][1:])

        with st.container(border=True):
            st.markdown("#### Harm reduction and practical safety")
            render_list(guidance["harm_reduction"])

    with right_col:
        with st.container(border=True):
            st.markdown("#### Question you asked")
            st.write(guidance["question"])
            st.caption("Built for rapid point-of-care orientation, then evidence review.")

        with st.container(border=True):
            st.markdown("#### Why this answer fits")
            st.write(guidance["summary"] or "This answer was assembled from matched action, language, and safety chunks in the current source set.")
            if guidance["matched_topics"]:
                st.caption(f"Matched topics: {join_readable(guidance['matched_topics'])}")

        with st.container(border=True):
            st.markdown("#### Escalate now if")
            render_list(guidance["escalation"])

        with st.container(border=True):
            st.markdown("#### Coverage note")
            st.write(guidance["coverage_note"])

    with st.expander("Supporting evidence chunks", expanded=False):
        st.caption("Each source card below shows the matched evidence chunks used to build this answer.")
        for _, row in guidance["source_rows"].iterrows():
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-meta">{row['organization']} | {row['published_or_updated']} | {row['source_type']}</div>
                    <strong>{row['title']}</strong>
                    <div class="microcopy">{row['why_include']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            for chunk in guidance["chunks_by_source"][row["source_id"]]:
                st.markdown(
                    f"""
                    <span class="chunk-pill">{CHUNK_LABELS.get(chunk["chunk_type"], chunk["section_label"])}</span>
                    """,
                    unsafe_allow_html=True,
                )
                st.write(chunk["content"])
            st.markdown(f"[Open source]({row['url']})")
            st.markdown('<div class="quiet-divider"></div>', unsafe_allow_html=True)

    render_meta_strip(guidance)
    render_support_note(guidance)


def render_no_match(scenarios: pd.DataFrame) -> None:
    render_callout(
        "warning",
        "Question outside current scope",
        "This question is outside the current curated scope or too broad to match confidently. Rephrase it around one of the covered clinical situations below.",
    )
    render_common_situations(scenarios, show_try_buttons=False)


def load_example_question(question: str) -> None:
    st.session_state.question_input_widget = question
    st.session_state.show_results = True


def render_featured_scenarios(scenarios: pd.DataFrame) -> None:
    st.markdown("#### Try a common clinical question")
    featured = scenarios[scenarios["scenario_id"].isin(FEATURED_SCENARIO_IDS)].copy()
    featured = featured.set_index("scenario_id").loc[FEATURED_SCENARIO_IDS].reset_index()
    columns = st.columns(2)

    for index, (_, row) in enumerate(featured.iterrows()):
        with columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"**{row['title']}**")
                st.write(row["trigger_question"])
                st.caption(f"Best fit: {row['setting']}")
                st.button(
                    "Use this example",
                    key=f"featured_{row['scenario_id']}",
                    type="secondary",
                    use_container_width=True,
                    on_click=load_example_question,
                    args=(row["trigger_question"],),
                )


def render_common_situations(scenarios: pd.DataFrame, show_try_buttons: bool = True) -> None:
    st.subheader("Covered clinical situations")
    for _, row in scenarios.iterrows():
        with st.container(border=True):
            st.markdown(f"**{row['title']}**")
            st.write(row["trigger_question"])
            st.caption(f"Setting: {row['setting']}")
            if show_try_buttons:
                st.button(
                    "Use this question",
                    key=f"use_{row['scenario_id']}",
                    type="secondary",
                    use_container_width=False,
                    on_click=load_example_question,
                    args=(row["trigger_question"],),
                )


def render_library(corpus: pd.DataFrame) -> None:
    st.subheader("Curated evidence library")

    filter_col_1, filter_col_2, filter_col_3 = st.columns(3)
    topics = filter_col_1.multiselect(
        "Topic",
        sorted(corpus["primary_topic"].dropna().unique().tolist()),
        default=sorted(corpus["primary_topic"].dropna().unique().tolist()),
    )
    priorities = filter_col_2.multiselect(
        "Priority",
        sorted(corpus["priority"].dropna().unique().tolist()),
        default=sorted(corpus["priority"].dropna().unique().tolist()),
    )
    orgs = filter_col_3.multiselect(
        "Organization",
        sorted(corpus["organization"].dropna().unique().tolist()),
        default=sorted(corpus["organization"].dropna().unique().tolist()),
    )

    filtered = corpus[
        corpus["primary_topic"].isin(topics)
        & corpus["priority"].isin(priorities)
        & corpus["organization"].isin(orgs)
    ].copy()

    st.dataframe(
        filtered[
            [
                "title",
                "organization",
                "published_or_updated",
                "primary_topic",
                "settings",
                "priority",
            ]
        ],
        hide_index=True,
        use_container_width=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Substance Use Care Evidence Assistant",
        page_icon="S",
        layout="wide",
    )
    st.markdown(APP_STYLES, unsafe_allow_html=True)
    initialize_runtime()

    corpus = load_corpus()
    scenarios = load_scenarios()
    chunks = load_chunks()

    if "question_input_widget" not in st.session_state:
        st.session_state.question_input_widget = ""
    if "show_results" not in st.session_state:
        st.session_state.show_results = False

    with st.sidebar:
        st.markdown('<div class="sidebar-section-title">Clinical scope</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="sidebar-body-copy">This prototype is for practicing clinicians who need fast, source-grounded guidance in substance use care.</p>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="sidebar-field-label">Your setting</div>', unsafe_allow_html=True)
        care_setting = st.selectbox("Your setting", SETTING_OPTIONS, label_visibility="collapsed")
        st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-section-title">Current coverage</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="sidebar-body-copy">OUD treatment, overdose response, harm reduction, xylazine, stimulant-related care, co-occurring mental health, and non-stigmatizing communication.</p>',
            unsafe_allow_html=True,
        )
        render_callout(
            "warning",
            "Clinical safety boundary",
            "Use local protocols, emergency pathways, and specialist support for unstable patients. This tool is not state-law guidance or patient-specific dosing support.",
        )
        if st.button("Clear current question", type="secondary", use_container_width=True):
            st.session_state.question_input_widget = ""
            st.session_state.show_results = False

    st.markdown(
        """
        <div class="hero-shell">
            <div class="eyebrow">Clinician-facing prototype</div>
            <h1 class="hero-title">Substance Use Care Evidence Assistant</h1>
            <p class="hero-subtitle">
                Ask a point-of-care question and get a short, actionable answer built from matched evidence chunks:
                what to do now, how to talk about it, practical safety reminders, and the official sources behind each section.
            </p>
            <div class="chip-row">
                <span class="chip">Chunk-level evidence retrieval</span>
                <span class="chip">Fast summary first</span>
                <span class="chip">Visible source grounding</span>
                <span class="chip">Non-stigmatizing language support</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([1.5, 1.05])

    with left_col:
        st.text_area(
            "Ask a clinical question",
            placeholder="Example: My patient reports daily fentanyl use and wants help today. What are my first evidence-based next steps?",
            height=140,
            key="question_input_widget",
        )
        st.caption("Tip: include setting, immediate concern, and the decision you need to make next.")
        submitted = st.button("Get guidance", type="primary", use_container_width=True)

        if submitted:
            st.session_state.show_results = True

    with right_col:
        with st.container(border=True):
            st.markdown("#### Best for")
            st.write(
                "Short, practical questions that come up during patient care, triage, discharge planning, documentation, or treatment conversations."
            )
            st.markdown("#### Good inputs")
            st.write(
                "Daily fentanyl use, nonfatal overdose, not ready for abstinence, xylazine wounds, stimulant use with psychiatric symptoms, dual diagnosis, and documentation language."
            )

    question = st.session_state.question_input_widget.strip()

    if st.session_state.show_results and question:
        with st.spinner("Searching matched evidence chunks..."):
            selected_chunks = select_chunks(question, care_setting, chunks, top_n=10)
            if selected_chunks:
                guidance = build_guidance(question, care_setting, selected_chunks, corpus)
                render_guidance(guidance)
            else:
                render_no_match(scenarios)
    elif st.session_state.show_results and not question:
        render_callout(
            "warning",
            "Question needed",
            "Enter a clinical question first, or use one of the example prompts below.",
        )
        render_featured_scenarios(scenarios)
    else:
        render_featured_scenarios(scenarios)
        st.markdown('<div class="quiet-divider"></div>', unsafe_allow_html=True)
        render_common_situations(scenarios)

    with st.expander("Browse the curated evidence library"):
        render_library(corpus)


if __name__ == "__main__":
    main()
