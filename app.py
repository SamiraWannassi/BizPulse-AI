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
}

/* Fond subtil et moderne */
.stApp {
    background: radial-gradient(circle at top right, rgba(99, 102, 241, 0.08), transparent 40%),
                radial-gradient(circle at bottom left, rgba(16, 185, 129, 0.07), transparent 40%),
                #0b0f19;
    color: #f1f5f9;
}

/* Animation d'apparition fluide des sections */
@keyframes fadeSlideUp {
    0% {
        opacity: 0;
        transform: translateY(14px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

.block-container {
    animation: fadeSlideUp 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    padding-top: 2rem !important;
}

/* Hero Banner animé */
.biz-hero {
    background: linear-gradient(120deg, rgba(99, 102, 241, 0.18), rgba(139, 92, 246, 0.14), rgba(14, 165, 233, 0.14));
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 18px;
    padding: 20px 24px;
    margin-bottom: 22px;
    backdrop-filter: blur(10px);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
    transition: transform 0.25s ease, border-color 0.25s ease;
}

.biz-hero:hover {
    transform: translateY(-2px);
    border-color: rgba(129, 140, 248, 0.45);
}

.biz-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    background: rgba(99, 102, 241, 0.2);
    color: #a5b4fc;
    border: 1px solid rgba(129, 140, 248, 0.35);
    margin-bottom: 8px;
    animation: pulseGlow 2.6s infinite;
}

@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.35); }
    50% { box-shadow: 0 0 14px 2px rgba(99, 102, 241, 0.2); }
}

.biz-title {
    font-size: 28px;
    font-weight: 800;
    margin: 0;
    background: linear-gradient(90deg, #ffffff, #c7d2fe, #6ee7b7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.biz-sub {
    color: #94a3b8;
    font-size: 14px;
    margin-top: 6px;
    margin-bottom: 0;
}

/* Cartes de métriques modernes */
[data-testid="stMetric"] {
    background: rgba(17, 24, 39, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 14px 16px;
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: rgba(99, 102, 241, 0.45);
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.3);
}

/* Boutons stylés avec effet hover */
.stButton > button, .stDownloadButton > button {
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.15rem !important;
    transition: all 0.22s ease !important;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.35) !important;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px) scale(1.01) !important;
    box-shadow: 0 8px 22px rgba(99, 102, 241, 0.5) !important;
}

/* Inputs & zones de texte */
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
    border-radius: 10px !important;
    border-color: rgba(148, 163, 184, 0.22) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #818cf8 !important;
    box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.2) !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #070b14 !important;
    border-right: 1px solid rgba(148, 163, 184, 0.12);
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
