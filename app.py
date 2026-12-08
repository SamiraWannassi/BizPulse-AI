import streamlit as st
from modules.crm_module import render_crm
from modules.data_sql_module import render_data_sql
from modules.ecommerce_module import render_ecommerce

st.set_page_config(
    page_title="BizPulse AI — Enterprise Suite",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0f172a;
}

/* Fond clair, lumineux et moderne */
.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%);
    color: #0f172a;
}

/* Forcer la lisibilité de tous les textes et labels */
h1, h2, h3, h4, p, label, .stMarkdown, .stRadio label, .stCheckbox label {
    color: #0f172a !important;
}

/* Animation d'entrée fluide */
@keyframes fadeSlideUp {
    0% {
        opacity: 0;
        transform: translateY(12px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

.block-container {
    animation: fadeSlideUp 0.5s ease-out;
    padding-top: 2rem !important;
}

/* Hero Banner lumineux et attractif */
.biz-hero {
    background: linear-gradient(125deg, #ffffff 0%, #eef2ff 55%, #e0e7ff 100%);
    border: 1px solid #c7d2fe;
    border-radius: 18px;
    padding: 24px 28px;
    margin-bottom: 24px;
    box-shadow: 0 10px 25px rgba(79, 70, 229, 0.08);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.biz-hero:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 30px rgba(79, 70, 229, 0.14);
}

.biz-badge {
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    background: #4f46e5;
    color: #ffffff !important;
    letter-spacing: 0.4px;
    margin-bottom: 10px;
    animation: softPulse 2.8s infinite;
}

@keyframes softPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(79, 70, 229, 0.35); }
    50% { box-shadow: 0 0 0 8px rgba(79, 70, 229, 0); }
}

.biz-title {
    font-size: 30px;
    font-weight: 800;
    margin: 0;
    color: #1e1b4b !important;
}

.biz-sub {
    color: #475569 !important;
    font-size: 15px;
    margin-top: 6px;
    margin-bottom: 0;
}

/* Formulaires & conteneurs en cartes blanches */
[data-testid="stForm"], [data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 16px !important;
    padding: 18px 20px !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(79, 70, 229, 0.10) !important;
}

/* Inputs clairs et bien délimités */
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #f8fafc !important;
    color: #0f172a !important;
    border: 1.5px solid #cbd5e1 !important;
    border-radius: 10px !important;
    transition: all 0.2s ease !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    background-color: #ffffff !important;
    border-color: #4f46e5 !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15) !important;
}

/* Boutons modernes avec animation au survol */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.25rem !important;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.25) !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 20px rgba(79, 70, 229, 0.35) !important;
}

/* Onglets (Tabs) */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #e2e8f0;
    padding: 5px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    color: #334155 !important;
    font-weight: 600;
    padding: 8px 16px;
}

.stTabs [aria-selected="true"] {
    background-color: #ffffff !important;
    color: #4f46e5 !important;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);
}

/* Sidebar claire et nette */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e2e8f0;
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ⚡ BizPulse AI")
    st.caption("Suite Intelligente • CRM, Data & E-Commerce")
    st.divider()

    menu = st.radio(
        "Modules actifs",
        ["1. Smart CRM & IA", "2. Data Cleaner & SQL", "3. E-Commerce Hub"],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("**Statut système**")
    st.success("● Moteur IA Connecté")

st.markdown("""
<div class="biz-hero">
    <div class="biz-badge">✨ AI BUSINESS OPERATING SYSTEM</div>
    <h1 class="biz-title">BizPulse AI Platform</h1>
    <p class="biz-sub">Automatisez la qualification prospects, le nettoyage de données SQL et le pricing e-commerce en un seul espace.</p>
</div>
""", unsafe_allow_html=True)

if menu == "1. Smart CRM & IA":
    render_crm()
elif menu == "2. Data Cleaner & SQL":
    render_data_sql()
elif menu == "3. E-Commerce Hub":
    render_ecommerce()
