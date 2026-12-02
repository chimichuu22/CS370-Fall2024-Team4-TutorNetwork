
import streamlit as st


def apply_style():

    st.html("""
    <style>

    /* =========================
       GLOBAL DESIGN
    ========================= */

    :root {
        --navy: #172554;
        --primary: #4F46E5;
        --lavender: #818CF8;
        --background: #F4F7FC;
        --white: #FFFFFF;
        --muted: #64748B;
        --border: #E2E8F0;
        --success: #059669;
        --warning: #D97706;
        --danger: #DC2626;
    }

    .stApp {
        background-color: var(--background);
    }

    .block-container {
        max-width: 1400px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        padding-left: 2.5rem;
        padding-right: 2.5rem;
    }

    h1, h2, h3 {
        color: var(--navy);
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    p {
        line-height: 1.6;
    }


    /* =========================
       SIDEBAR
    ========================= */

    [data-testid="stSidebar"] {
        background-color: var(--navy);
        border-right: none;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] .stButton button {
        background: transparent;
        color: #E0E7FF;
        border: 1px solid transparent;
        border-radius: 8px;
        text-align: left;
        min-height: 44px;
        box-shadow: none;
    }

    [data-testid="stSidebar"] .stButton button:hover {
        background-color: #312E81;
        color: white;
        border-color: #4F46E5;
        transform: none;
    }

    [data-testid="stSidebar"]
    [data-testid="stCaptionContainer"] {
        color: #A5B4FC;
    }

    [data-testid="stSidebar"] svg {
        color: #E0E7FF;
    }


    /* =========================
       SIDEBAR COMPONENTS
    ========================= */

    .th-brand {
        font-size: 28px;
        font-weight: 800;
        color: white;
    }

    .th-brand span {
        color: #818CF8;
    }

    .th-eyebrow {
        font-size: 11px;
        letter-spacing: 1.5px;
        color: #A5B4FC;
        margin: 8px 0 20px;
    }

    .th-profile {
        padding: 15px;
        border: 1px solid #475569;
        border-radius: 12px;
        color: white;
        font-weight: 600;
    }

    .th-profile small {
        display: block;
        color: #A5B4FC;
        font-weight: 400;
    }

    .th-active {
        background: #4F46E5;
        color: white;
        padding: 12px 16px;
        border-radius: 8px;
        font-weight: 600;
    }


    /* =========================
       BUTTONS
    ========================= */

    .stButton button,
    .stFormSubmitButton button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 42px;
        transition: all 0.2s ease;
    }

    button[kind="primary"],
    button[data-testid="stBaseButton-primary"] {
        background-color: var(--primary);
        color: white;
        border: 1px solid var(--primary);
    }

    button[kind="primary"]:hover,
    button[data-testid="stBaseButton-primary"]:hover {
        background-color: #4338CA;
        border-color: #4338CA;
        color: white;
    }


    /* =========================
       FORMS AND INPUTS
    ========================= */

    [data-testid="stForm"] {
        background-color: white;
        padding: 24px;
        border: 1px solid var(--border);
        border-radius: 14px;
    }

    [data-baseweb="input"],
    [data-baseweb="select"],
    [data-baseweb="textarea"] {
        border-radius: 8px;
    }

    .stTextInput label,
    .stSelectbox label,
    .stDateInput label,
    .stTimeInput label,
    .stTextArea label {
        font-weight: 600;
        color: var(--navy);
    }


    /* =========================
       CARDS AND CONTAINERS
    ========================= */

    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: white;
        border-radius: 12px;
        border-color: var(--border);
        box-shadow: 0 2px 8px rgba(23,37,84,0.04);
    }

    .th-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 8px;
    }

    .th-card-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
    }

    .th-card strong {
        font-size: 19px;
        color: #172554;
    }

    .th-card small {
        display: block;
        color: #64748B;
        margin-top: 5px;
    }

    .th-details {
        border-top: 1px solid #E2E8F0;
        margin-top: 14px;
        padding-top: 14px;
        color: #475569;
    }


    /* =========================
       DASHBOARD METRICS
    ========================= */

    [data-testid="stMetric"] {
        background-color: white;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(23,37,84,0.04);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted);
        font-weight: 500;
    }

    [data-testid="stMetricValue"] {
        color: var(--navy);
        font-weight: 700;
    }


    /* =========================
       TABS
    ========================= */

    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
        border-bottom: 1px solid var(--border);
    }

    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        padding: 12px 8px;
    }

    .stTabs [aria-selected="true"] {
        color: var(--primary);
    }


    /* =========================
       HERO BANNER
    ========================= */

    .tutorhub-hero {
        background: linear-gradient(
            120deg, #172554, #4338CA
        );
        border-radius: 16px;
        padding: 32px;
        margin-bottom: 24px;
        color: white;
    }

    .tutorhub-hero h1,
    .tutorhub-hero h2 {
        color: white;
        margin: 0 0 10px 0;
    }

    .tutorhub-hero p {
        color: #E0E7FF;
        margin: 0;
    }


    /* =========================
       SESSION STATUS LABELS
    ========================= */

    .status-accepted {
        background: #D1FAE5;
        color: #065F46;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        display: inline-block;
    }

    .status-pending {
        background: #FEF3C7;
        color: #92400E;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        display: inline-block;
    }

    .status-declined {
        background: #FEE2E2;
        color: #991B1B;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        display: inline-block;
    }

    .status-completed,
    .status-neutral {
        background: #E0E7FF;
        color: #3730A3;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
    }


    /* =========================
       EMPTY STATES
    ========================= */

    .th-empty {
        background: white;
        border: 1px dashed #CBD5E1;
        border-radius: 12px;
        padding: 30px;
        text-align: center;
        color: #64748B;
    }


    /* =========================
       ALERTS AND TABLES
    ========================= */

    [data-testid="stAlert"],
    [data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
    }

    hr {
        border-color: var(--border);
    }


    /* =========================
       STREAMLIT HEADER
    ========================= */

    [data-testid="stHeader"] {
        background-color: transparent;
    }


    /* =========================
       MOBILE RESPONSIVENESS
    ========================= */

    @media (max-width: 768px) {

        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .tutorhub-hero {
            padding: 20px;
        }
    }

    </style>
    """)
