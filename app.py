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

if "active_module" not in st.session_state:
    st.session_state.active_module = "crm"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0f172a;
}

.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 55%, #e2e8f0 100%);
    color: #0f172a;
}

/* Ktiba wadh7a w m-dhahra fi kol blasa */
h1, h2, h3, h4, p, label, span, div, .stMarkdown, .stCheckbox label {
    color: #0f172a;
}

.block-container {
    max-width: 1220px;
    padding-top: 1.2rem !important;
    padding-bottom: 3rem !important;
}

/* Sidebar 3al isar wadh7a w m-nadhma */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #cbd5e1 !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.2rem !important;
}

.sidebar-brand {
    background: linear-gradient(135deg, #eff6ff 0%, #e0e7ff 100%);
    border: 1px solid #c7d2fe;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 16px;
    box-shadow: 0 4px 0 #c7d2fe;
}

.sidebar-brand-title {
    font-size: 20px;
    font-weight: 800;
    color: #1e1b4b !important;
    margin: 0;
}

.sidebar-brand-sub {
    font-size: 12.5px;
    font-weight: 600;
    color: #475569 !important;
    margin: 4px 0 0 0;
}

.sidebar-section-title {
    font-size: 11.5px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #475569 !important;
    margin: 12px 0 10px 2px;
}

/* Barre annonce el fouqaniya */
.top-announce {
    background: #0f172a;
    color: #ffffff !important;
    font-size: 13px;
    font-weight: 500;
    padding: 9px 18px;
    border-radius: 12px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    box-shadow: 0 4px 0 #020617;
}

.top-announce div, .top-announce span, .top-announce strong {
    color: #ffffff !important;
}

.tn-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.25);
    padding: 3px 10px;
    border-radius: 7px;
    font-weight: 700;
    font-size: 12px;
    color: #ffffff !important;
}

/* Boutons 3D Pro (normal + actif) */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(180deg, #3b82f6 0%, #1d4ed8 100%) !important;
    color: #ffffff !important;
    border: 1px solid #1e40af !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 0.6rem 1.2rem !important;
    box-shadow: 0 4px 0 #1e3a8a, 0 8px 16px rgba(29, 78, 216, 0.22) !important;
    transform: translateY(0px) !important;
    transition: all 0.12s ease !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: linear-gradient(180deg, #60a5fa 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 0 #1e3a8a, 0 12px 20px rgba(37, 99, 235, 0.28) !important;
}

.stButton > button:active,
.stDownloadButton > button:active,
[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(3px) !important;
    box-shadow: 0 1px 0 #1e3a8a, 0 3px 6px rgba(29, 78, 216, 0.2) !important;
}

/* Boutons de navigation fel sidebar */
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left !important;
    justify-content: flex-start !important;
    margin-bottom: 8px !important;
}

/* Header principal clair w m-nadhham */
.module-header-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 0 #e2e8f0, 0 10px 24px rgba(15, 23, 42, 0.05);
}

.module-header-card h1 {
    font-size: 26px;
    font-weight: 800;
    color: #0f172a !important;
    margin: 0 0 6px 0;
}

.module-header-card p {
    font-size: 14.5px;
    font-weight: 500;
    color: #334155 !important;
    margin: 0;
}

/* Cartes formulaires, metrics, inputs */
[data-testid="stForm"], [data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 15px !important;
    padding: 16px 18px !important;
    box-shadow: 0 3px 0 #e2e8f0, 0 6px 16px rgba(15, 23, 42, 0.04) !important;
}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #1d4ed8 !important;
    box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.16) !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #e2e8f0;
    padding: 6px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    color: #1e293b !important;
    font-weight: 700;
    padding: 8px 16px;
}

.stTabs [aria-selected="true"] {
    background: #ffffff !important;
    color: #1d4ed8 !important;
    box-shadow: 0 2px 0 #cbd5e1;
}
</style>
""", unsafe_allow_html=True)

TN_FLAG_SVG = (
    '<svg width="20" height="14" viewBox="0 0 30 20" xmlns="http://www.w3.org/2000/svg" style="border-radius:2px;vertical-align:middle;">'
    '<rect width="30" height="20" fill="#E70013"/>'
    '<circle cx="15" cy="10" r="5" fill="#FFFFFF"/>'
    '<circle cx="16.2" cy="10" r="3.8" fill="#E70013"/>'
    '<polygon points="17.2,10 15.1,10.7 15.1,9.3" fill="#FFFFFF"/>'
    '<circle cx="16.8" cy="10" r="1.4" fill="#FFFFFF"/>'
    '</svg>'
)

MODULES = {
    "crm": {
        "nav": "🤝  Smart CRM & IA",
        "title": "Smart CRM & AI Sales Assistant",
        "desc": "Analysez les demandes clients, qualifiez vos leads et générez des devis rapides."
    },
    "data": {
        "nav": "📊  Data Cleaner & SQL",
        "title": "Smart Data Cleaner & SQL Assistant",
        "desc": "Nettoyez vos fichiers CSV/Excel et générez des requêtes SQL en langage naturel."
    },
    "ecom": {
        "nav": "🛒  E-Commerce Hub",
        "title": "E-Commerce Catalog & Pricing Hub",
        "desc": "Calculez vos marges en DT, simulez vos prix et rédigez des fiches produits."
    }
}

with st.sidebar:
    st.markdown(
        '<div class="sidebar-brand">'
        '<p class="sidebar-brand-title">⚡ BizPulse AI</p>'
        '<p class="sidebar-brand-sub">Suite B2B & Data • Tunisie</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="sidebar-section-title">Les Modules</div>', unsafe_allow_html=True)

    for key, info in MODULES.items():
        is_active = st.session_state.active_module == key
        btn_text = f"✦  {info['nav']}" if is_active else info["nav"]
        if st.button(btn_text, key=f"side_nav_{key}", use_container_width=True):
            st.session_state.active_module = key
            st.rerun()

    st.divider()
    st.markdown("**Statut système**")
    st.success("● IA Gemini Connectée")

st.markdown(
    f'<div class="top-announce">'
    f'<div>⚡ <strong>BizPulse AI Suite</strong> — CRM Intelligent, Data &amp; SQL, E-Commerce</div>'
    f'<div style="display:flex;align-items:center;gap:12px;">'
    f'<span class="tn-badge">{TN_FLAG_SVG} TN • FR / AR</span>'
    f'<span style="font-size:12px;">Devise : <strong>TND (DT)</strong></span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

current = MODULES[st.session_state.active_module]

st.markdown(
    f'<div class="module-header-card">'
    f'<h1>{current["title"]}</h1>'
    f'<p>{current["desc"]}</p>'
    f'</div>',
    unsafe_allow_html=True
)

if st.session_state.active_module == "crm":
    render_crm()
elif st.session_state.active_module == "data":
    render_data_sql()
elif st.session_state.active_module == "ecom":
    render_ecommerce()
